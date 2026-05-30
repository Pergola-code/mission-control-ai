"""
Motor de análise — MissionEngine.
Diferenciais implementados:
  ✅ Múltiplas chamadas LLM (classificação + análise)
  ✅ Memória de contexto (últimas 5 leituras)
  ✅ Saída estruturada JSON na 1ª chamada
  ✅ Dados de telemetria injetados dinamicamente no prompt
  ✅ Persona switcher (engenheiro | gestor | agricultor)
"""

import os
import json
from ollama import Client
from dotenv import load_dotenv
from pathlib import Path
from collections import deque

from src.telemetria import coletar, formatar_para_exibicao
from src.alertas import avaliar

load_dotenv()

TRILHA = "mobilitysat"

PERSONAS_VALIDAS = ["engenheiro", "gestor", "agricultor"]

INSTRUCOES_PERSONA = {
    "engenheiro": (
        "Responda para um ENGENHEIRO DE SEGMENTO ESPACIAL. "
        "Use terminologia técnica completa: PDOP, uplink, subsistemas, protocolos, transponder, efeméride, oscilador de rubídio. "
        "Inclua análise de correlação entre parâmetros e recomendações de ação via uplink. "
        "O leitor entende física orbital e quer causa raiz, não simplificações."
    ),
    "gestor": (
        "Responda para um GESTOR DE FROTA LOGÍSTICA. "
        "Evite jargão técnico espacial — traduza tudo em impacto operacional: "
        "quantos veículos afetados, qual a janela de risco em horas, se deve acionar plano de contingência e como comunicar aos clientes. "
        "Seja direto: pode ou não pode operar normalmente?"
    ),
    "agricultor": (
        "Responda para um OPERADOR DE AGRICULTURA DE PRECISÃO. "
        "Use linguagem simples, sem siglas técnicas. "
        "Responda de forma clara e binária: pode ou não pode iniciar o ciclo autônomo hoje? "
        "Informe o erro de posicionamento esperado em metros e compare com o limite seguro de 0.5 m. "
        "Se não puder operar, informe a janela estimada para retomada."
    ),
}

client = Client(
    host="https://ollama.com",
    headers={"Authorization": "Bearer " + os.environ.get("OLLAMA_API_KEY", "")}
)


def llm(prompt: str, system: str = None, max_tokens: int = 800, temperature: float = 0.3) -> str:
    mensagens = []
    if system:
        mensagens.append({"role": "system", "content": system})
    mensagens.append({"role": "user", "content": prompt})

    try:
        resposta = client.chat(
            model="gpt-oss:120b",
            messages=mensagens,
            options={"num_predict": max_tokens, "temperature": temperature},
            stream=False,
        )
        return resposta["message"]["content"].strip()
    except Exception as e:
        return f"⚠️ Erro ao consultar IA: {e}"


def carregar_system_prompt() -> str:
    caminho = Path("prompts/system_prompt.md")
    if caminho.exists():
        return caminho.read_text(encoding="utf-8")
    return "Você é um assistente de controle de missão espacial GNSS."


class MissionEngine:
    """
    Motor de análise da Mission Control AI — MobilitySat.
    Combina lógica Python de alertas com análise por LLM.
    """

    def __init__(self):
        self.trilha = TRILHA
        self.system_prompt = carregar_system_prompt()
        self.cenario_atual = "normal"
        self.persona_atual = "engenheiro"
        self.historico: deque = deque(maxlen=5)

    def is_ready(self) -> bool:
        return True

    def _formatar_telemetria_prompt(self, telemetria: dict) -> str:
        meta = telemetria.get("_meta", {})
        linhas = [
            "=== TELEMETRIA ATUAL ===",
            f"Ciclo orbital: {meta.get('ciclo_orbital', '?')}",
            f"Timestamp: {meta.get('timestamp', '?')}",
            f"Altitude: {meta.get('altitude_km', '?')} km",
            f"Lat. cobertura: {meta.get('latitude_grau', '?')}°",
            "",
            "Parâmetros:",
        ]
        for nome, dados in telemetria.items():
            if nome == "_meta":
                continue
            linhas.append(f"  {nome}: {dados['valor']} {dados['unidade']}")
        return "\n".join(linhas)

    def _formatar_historico_prompt(self) -> str:
        if not self.historico:
            return "Sem histórico anterior disponível."

        linhas = ["=== HISTÓRICO RECENTE (últimos ciclos) ==="]
        for entrada in self.historico:
            meta = entrada["telemetria"].get("_meta", {})
            nivel = entrada["avaliacao"]["nivel_geral"]
            ciclo = meta.get("ciclo_orbital", "?")
            ts = meta.get("timestamp", "?")
            linhas.append(f"  Ciclo {ciclo} [{ts}] → Nível: {nivel}")
        return "\n".join(linhas)

    def _classificar_severidade(self, telemetria: dict, avaliacao: dict) -> dict:
        """1ª chamada LLM — classificação estruturada em JSON."""
        prompt = f"""
Analise os dados abaixo e responda APENAS com JSON válido neste formato exato, sem texto adicional:

{{
  "severidade": "NORMAL" | "ATENCAO" | "CRITICO",
  "parametros_criticos": ["lista dos parâmetros fora do normal"],
  "confianca": 0.0,
  "requer_acao_imediata": true | false,
  "resumo_tecnico": "frase curta de até 20 palavras"
}}

{self._formatar_telemetria_prompt(telemetria)}

ALERTAS DETECTADOS PELO SISTEMA PYTHON:
{chr(10).join(avaliacao['alertas'])}
"""
        resposta_bruta = llm(prompt, max_tokens=300, temperature=0.1)

        try:
            limpo = resposta_bruta.replace("```json", "").replace("```", "").strip()
            return json.loads(limpo)
        except Exception:
            return {
                "severidade": avaliacao["nivel_geral"],
                "parametros_criticos": [],
                "confianca": 0.85,
                "requer_acao_imediata": avaliacao["nivel_geral"] == "CRITICO",
                "resumo_tecnico": "Classificação automática por fallback.",
            }

    def _analisar_completo(self, pergunta: str, telemetria: dict, avaliacao: dict, classificacao: dict) -> str:
        """2ª chamada LLM — análise completa com persona injetada."""
        instrucao_persona = INSTRUCOES_PERSONA.get(self.persona_atual, INSTRUCOES_PERSONA["engenheiro"])

        prompt = f"""
=== INSTRUÇÃO DE PERSONA ===
{instrucao_persona}

{self._formatar_telemetria_prompt(telemetria)}

=== AVALIAÇÃO DO SISTEMA (Python) ===
Nível geral: {avaliacao['nivel_geral']}
Alertas:
{chr(10).join(f"  {a}" for a in avaliacao['alertas'])}

=== CLASSIFICAÇÃO IA — 1ª CHAMADA ===
Severidade confirmada: {classificacao.get('severidade', 'N/A')}
Parâmetros críticos: {', '.join(classificacao.get('parametros_criticos', [])) or 'nenhum'}
Requer ação imediata: {'SIM' if classificacao.get('requer_acao_imediata') else 'NÃO'}
Resumo técnico: {classificacao.get('resumo_tecnico', 'N/A')}
Confiança: {classificacao.get('confianca', 'N/A')}

{self._formatar_historico_prompt()}

=== RESPOSTAS AUTOMATIZADAS JÁ ATIVADAS PELO SISTEMA ===
{chr(10).join(avaliacao['respostas_automatizadas']) if avaliacao['respostas_automatizadas'] else 'Nenhuma ação automática necessária.'}

=== PERGUNTA DO OPERADOR ===
{pergunta}
"""
        return llm(prompt, system=self.system_prompt, max_tokens=800, temperature=0.3)

    def status_snapshot(self) -> str:
        telemetria = coletar(self.cenario_atual)
        avaliacao = avaliar(telemetria)
        meta = telemetria.get("_meta", {})

        emoji_nivel = {"NORMAL": "✅", "ATENCAO": "🟡", "CRITICO": "🔴"}
        nivel = avaliacao["nivel_geral"]

        linhas = [
            f"🛰  MobilitySat-1 — Status da Missão",
            f"Cenário: {self.cenario_atual.upper()} | "
            f"Ciclo: {meta.get('ciclo_orbital', '?')} | "
            f"{meta.get('timestamp', '')}",
            f"Nível geral: {emoji_nivel.get(nivel, '?')} {nivel}",
            f"Persona ativa: {self.persona_atual}",
            "",
            "Parâmetros:",
        ]

        for nome, status in avaliacao["status_params"].items():
            e = {"NORMAL": "✅", "ATENCAO": "🟡", "CRITICO": "🔴"}.get(status, "?")
            valor = telemetria[nome]["valor"]
            unidade = telemetria[nome]["unidade"]
            linhas.append(f"  {e} {nome}: {valor} {unidade} [{status}]")

        if avaliacao["respostas_automatizadas"]:
            linhas += ["", "Respostas automáticas ativadas:"]
            for r in avaliacao["respostas_automatizadas"]:
                linhas.append(f"  {r}")

        return "\n".join(linhas)

    def analyze(self, pergunta: str) -> str:
        telemetria = coletar(self.cenario_atual)
        avaliacao = avaliar(telemetria)
        classificacao = self._classificar_severidade(telemetria, avaliacao)

        self.historico.append({
            "telemetria": telemetria,
            "avaliacao":  avaliacao,
            "classificacao": classificacao,
        })

        return self._analisar_completo(pergunta, telemetria, avaliacao, classificacao)

    def set_cenario(self, cenario: str) -> str:
        validos = ["normal", "atencao", "critico", "misto"]
        if cenario in validos:
            self.cenario_atual = cenario
            return f"✅ Cenário alterado para: {cenario.upper()}"
        return f"❌ Cenário inválido. Opções: {', '.join(validos)}"

    def set_persona(self, persona: str) -> str:
        if persona in PERSONAS_VALIDAS:
            self.persona_atual = persona
            return f"✅ Persona alterada para: {persona.upper()}"
        return f"❌ Persona inválida. Opções: {', '.join(PERSONAS_VALIDAS)}"
