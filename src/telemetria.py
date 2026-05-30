"""
Geração de dados simulados de telemetria do satélite GNSS MobilitySat-1.
Parâmetros inspirados em satélites reais como GPS Block III e Galileo FOC.
"""

import random
from datetime import datetime

# Configuração dos parâmetros: nome → ranges por nível de severidade
PARAMETROS = {
    "drift_oscilador": {
        "unidade":  "ns/dia",
        "descricao": "Desvio do oscilador atômico de rubídio",
        "normal":   (0.0,   50.0),
        "atencao":  (50.0,  100.0),
        "critico":  (100.0, 200.0),
        "inverso":  False,   # Maior = pior
    },
    "sincronizacao_constelacao": {
        "unidade":  "%",
        "descricao": "Sincronização com a constelação GNSS",
        "normal":   (95.0, 100.0),
        "atencao":  (85.0,  95.0),
        "critico":  (60.0,  85.0),
        "inverso":  True,    # Menor = pior
    },
    "integridade_sinal_l1": {
        "unidade":  "%",
        "descricao": "Integridade do sinal na frequência L1 (1575.42 MHz)",
        "normal":   (98.0, 100.0),
        "atencao":  (90.0,  98.0),
        "critico":  (70.0,  90.0),
        "inverso":  True,
    },
    "integridade_sinal_l5": {
        "unidade":  "%",
        "descricao": "Integridade do sinal na frequência L5 (1176.45 MHz)",
        "normal":   (98.0, 100.0),
        "atencao":  (90.0,  98.0),
        "critico":  (70.0,  90.0),
        "inverso":  True,
    },
    "precisao_efemeride": {
        "unidade":  "m",
        "descricao": "Erro de precisão dos dados de efeméride orbital",
        "normal":   (0.05, 0.50),
        "atencao":  (0.50, 1.50),
        "critico":  (1.50, 5.00),
        "inverso":  False,
    },
    "margem_potencia": {
        "unidade":  "%",
        "descricao": "Margem disponível nos painéis solares",
        "normal":   (40.0, 100.0),
        "atencao":  (20.0,  40.0),
        "critico":   (5.0,  20.0),
        "inverso":  True,
    },
}


def coletar(cenario: str = "normal") -> dict:
    """
    Gera uma leitura completa de telemetria simulada.

    Args:
        cenario: "normal" | "atencao" | "critico" | "misto"
                 "misto" sorteia aleatoriamente o nível de cada parâmetro.

    Returns:
        Dicionário com os valores de todos os parâmetros + metadados.
    """
    cenarios_validos = {"normal", "atencao", "critico", "misto"}
    if cenario not in cenarios_validos:
        cenario = "normal"

    leitura = {}

    for nome, cfg in PARAMETROS.items():
        if cenario == "misto":
            # Cada parâmetro escolhe seu nível independentemente
            nivel = random.choice(["normal", "normal", "atencao", "critico"])
        else:
            nivel = cenario

        faixa = cfg[nivel]
        valor = round(random.uniform(faixa[0], faixa[1]), 2)

        leitura[nome] = {
            "valor":    valor,
            "unidade":  cfg["unidade"],
            "descricao": cfg["descricao"],
        }

    # Metadados da leitura
    leitura["_meta"] = {
        "timestamp":      datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC"),
        "ciclo_orbital":  random.randint(8000, 9999),
        "altitude_km":    round(random.uniform(20180, 20220), 1),
        "latitude_grau":  round(random.uniform(-35.0, 5.0), 2),  # Cobertura Brasil
        "cenario":        cenario,
    }

    return leitura


def formatar_para_exibicao(telemetria: dict) -> str:
    """Formata os dados de telemetria em string legível para o terminal."""
    meta = telemetria.get("_meta", {})
    linhas = [
        f"Ciclo orbital: {meta.get('ciclo_orbital', '?')} | "
        f"Altitude: {meta.get('altitude_km', '?')} km | "
        f"{meta.get('timestamp', '')}",
    ]

    for nome, dados in telemetria.items():
        if nome == "_meta":
            continue
        linhas.append(
            f"  {nome}: {dados['valor']} {dados['unidade']}"
        )

    return "\n".join(linhas)
