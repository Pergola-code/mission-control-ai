# 🚀 Mission Control AI — MobilitySat

Sistema de monitoramento operacional de satélite GNSS com análise por IA generativa via Ollama Cloud.

## Integrantes

| Nome | RM | Turma |
|---|---|---|
| Felipe Perdigão Macedo | 570990 | 1CCPJ |

**Modalidade:** Individual

---

## O que o projeto faz

Sistema CLI de monitoramento do satélite GNSS **MobilitySat-1**, que simula dados de telemetria orbital em tempo real, detecta anomalias via lógica Python e usa o modelo `gpt-oss:120b` (Ollama Cloud) para análise contextualizada em linguagem natural — sempre conectando o problema técnico orbital ao impacto terrestre concreto em frotas, agricultura de precisão e veículos autônomos.

---

## Trilha

🚗 **MobilitySat** — Satélite GNSS de Navegação

**Setor de impacto:** Mobilidade e Logística — frotas otimizadas, agricultura de precisão, base para veículos autônomos.

**Parâmetros monitorados:**
- `drift_oscilador` — desvio do oscilador atômico de rubídio (ns/dia)
- `sincronizacao_constelacao` — sincronização com a constelação GNSS (%)
- `integridade_sinal_l1` — integridade do sinal L1 1575.42 MHz (%)
- `integridade_sinal_l5` — integridade do sinal L5 1176.45 MHz (%)
- `precisao_efemeride` — erro de precisão da efeméride orbital (m)
- `margem_potencia` — margem dos painéis solares (%)

---

## Persona atendida

O sistema atende **3 perfis de operador** via comando `/persona`:

| Persona | Perfil | Foco da resposta |
|---|---|---|
| `engenheiro` | Engenheiro de Segmento Espacial | Causa raiz técnica, subsistemas, uplink |
| `gestor` | Gestor de Frota Logística | Impacto operacional, janela de risco, contingência |
| `agricultor` | Operador de Agricultura de Precisão | Pode operar? Erro em metros, janela segura |

---

## 💼 Proposta de valor / modelo de negócio

**1. Problema terrestre que esta missão resolve:**
Frotas logísticas brasileiras perdem em média 12–18% de eficiência de rota quando o sinal GNSS degrada acima de 2 m de erro. Agricultores com plantadeiras autônomas precisam de erro <0.5 m para operar com segurança. Hoje, quando o satélite falha, os operadores só descobrem quando os clientes reclamam. O Mission Control AI antecipa falhas com análise preditiva de tendências antes do threshold crítico ser atingido.

**2. Quem paga pela solução:**
Modelo híbrido — operadoras privadas de serviços GNSS (Vivo Empresas, TIM Fleet, startups New Space brasileiras como Visiona e Akaer) assinam como SaaS de monitoramento operacional. Parte da infraestrutura pode ser custeada pelo setor público (AEB, MAPA) para garantir cobertura do agronegócio nacional.

**3. Métrica de impacto (satélite 100% saudável por 1 ano):**
- 400.000 veículos com rastreamento ininterrupto → redução de 12% no custo logístico por rota
- 85.000 hectares de agricultura autônoma com erro <0.5 m → redução de 15% no desperdício de insumos
- Disponibilidade de sinal: 99.95% uptime vs. 96.2% sem monitoramento inteligente
- Previsão de falhas com até 3 ciclos de antecedência → eliminação de 80% dos apagões não planejados

**4. Modelo de negócio:**
SaaS com assinatura mensal por satélite monitorado. Camada básica (alertas threshold em Python) open-source gratuita. Camada premium (análise IA + relatórios + múltiplas personas + histórico) paga. Upsell para integração com sistemas de gestão de frota (Samsara, Omnilink, Cobli) via API.

---

## Tecnologias utilizadas

- Python 3.10+
- Ollama Cloud API (`gpt-oss:120b`)
- `ollama==0.6.2` — cliente oficial Python
- `python-dotenv==1.2.2` — gerenciamento de variáveis de ambiente
- `rich==15.0.0` — interface CLI com painéis e formatação
- `prompt-toolkit==3.0.52` — input editável com histórico
- `pyfiglet==1.0.4` — banner ASCII art

---

## Diferenciais implementados

- ✅ **Múltiplas chamadas LLM:** 1ª chamada classifica severidade em JSON estruturado; 2ª realiza análise completa com todos os contextos
- ✅ **Memória de contexto:** sistema mantém histórico das últimas 5 leituras e passa para a IA, simulando consciência temporal
- ✅ **Saída estruturada:** 1ª chamada LLM retorna JSON parseado e usado no prompt da 2ª chamada
- ✅ **Few-shot prompting:** system prompt contém 3 exemplos completos guiando o modelo (normal, atenção com tendência, crítico múltiplo)
- ✅ **Respostas automatizadas em Python:** lógica de decisão implementada em código, não só no prompt
- ✅ **Persona switcher:** comando `/persona` altera o perfil do operador em tempo real, mudando o tom e vocabulário da IA

---

## Como executar

```bash
# 1. Clone o repositório
git clone https://github.com/Pergola-code/mission-control-ai.git
cd mission-control-ai

# 2. Crie e ative o ambiente virtual
python -m venv .venv
source .venv/bin/activate        # Linux/Mac
.venv\Scripts\activate           # Windows

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Configure as credenciais
cp .env.example .env
# Edite .env e coloque sua chave Ollama Cloud

# 5. Execute
python main.py
```

---

## Comandos disponíveis na CLI

| Comando | Descrição |
|---|---|
| `/help` | Exibe a tabela de comandos |
| `/status` | Snapshot atual da telemetria com status por parâmetro |
| `/cenario [tipo]` | Altera cenário: `normal`, `atencao`, `critico`, `misto` |
| `/persona [tipo]` | Altera persona: `engenheiro`, `gestor`, `agricultor` |
| `/about` | Informações sobre o projeto |
| `/clear` | Limpa a tela |
| `/exit` | Encerra o sistema |

---

## Cenários de teste demonstrados

1. **Operação normal** — `/cenario normal` → "Como está a missão agora?"
2. **Drift crítico do oscilador** — `/cenario critico` → "O drift está afetando as frotas?"
3. **Autorização de plantio autônomo** — `/cenario misto` + `/persona agricultor` → "Posso autorizar o ciclo autônomo hoje?"
4. **Mudança de persona** — `/persona gestor` → mesma pergunta, resposta completamente diferente
5. **Risco de apagão** — `/cenario critico` → "Qual o risco de perdermos cobertura no sudeste?"

---

## System Prompt

O system prompt completo está em [`prompts/system_prompt.md`](prompts/system_prompt.md).

Destaques:
- Identidade clara: MobilitySat Mission Control AI
- Tabela de thresholds por parâmetro
- 3 personas atendidas com instrução de tom e vocabulário distintos
- Formato de resposta obrigatório (3 blocos)
- **3 exemplos few-shot completos** (normal + atenção com tendência + crítico múltiplo)

---

## Demonstração

🎬 **[Assistir demonstração no YouTube](https://www.youtube.com/watch?v=COLE_O_ID_AQUI)**
> Vídeo configurado como "Não listado". Substitua o link acima após gravar.

---

## Limitações conhecidas

- A geração de telemetria é aleatória dentro das faixas de cada cenário — não simula degradação progressiva temporal real baseada em física orbital
- A 1ª chamada LLM pode retornar JSON malformado em casos raros; o sistema possui fallback automático
- Histórico é reiniciado a cada execução (sem persistência entre sessões)
- Latência variável dependendo do uso do Ollama Cloud (~3–8s por resposta típica)

---

## Global Solution 2026.1

**Disciplina:** Prompt Engineering and Artificial Intelligence  
**Curso:** Ciência da Computação | FIAP  
**Professor:** Prof. Jorge Luiz Gomes
