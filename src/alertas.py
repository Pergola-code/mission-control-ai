"""
Lógica de alertas e decisão em Python — thresholds e respostas automatizadas.
A lógica de classificação fica AQUI, não no prompt da IA.
"""

# Thresholds de alerta por parâmetro
THRESHOLDS = {
    "drift_oscilador": {
        "atencao": 50.0,
        "critico": 100.0,
        "inverso": False,   # Maior = mais grave
    },
    "sincronizacao_constelacao": {
        "atencao": 95.0,
        "critico": 85.0,
        "inverso": True,    # Menor = mais grave
    },
    "integridade_sinal_l1": {
        "atencao": 98.0,
        "critico": 90.0,
        "inverso": True,
    },
    "integridade_sinal_l5": {
        "atencao": 98.0,
        "critico": 90.0,
        "inverso": True,
    },
    "precisao_efemeride": {
        "atencao": 0.50,
        "critico": 1.50,
        "inverso": False,
    },
    "margem_potencia": {
        "atencao": 40.0,
        "critico": 20.0,
        "inverso": True,
    },
}

# Respostas automatizadas para condições críticas (ativadas em código Python)
RESPOSTAS_AUTOMATIZADAS = {
    "margem_potencia": (
        "⚡ PROTOCOLO ENERGIA EMERGÊNCIA: Payload secundário desligado. "
        "Modo de economia de energia ativado automaticamente."
    ),
    "drift_oscilador": (
        "🕐 PROTOCOLO OSCILADOR: Sequência de correção via uplink de manutenção iniciada. "
        "Aguardando confirmação do centro de controle."
    ),
    "sincronizacao_constelacao": (
        "📡 PROTOCOLO CONSTELAÇÃO: Reposicionamento de antenas iniciado. "
        "Handoff para satélite reserva solicitado."
    ),
    "integridade_sinal_l1": (
        "📶 PROTOCOLO SINAL L1: Filtro de interferência ativado. "
        "Potência de transmissão ajustada ao nível máximo."
    ),
    "integridade_sinal_l5": (
        "📶 PROTOCOLO SINAL L5: Filtro de interferência ativado. "
        "Potência de transmissão ajustada ao nível máximo."
    ),
    "precisao_efemeride": (
        "🗺 PROTOCOLO EFEMÉRIDE: Uplink de dados de efeméride solicitado ao centro de controle. "
        "Clientes notificados sobre degradação de precisão."
    ),
}

# Impacto terrestre por parâmetro crítico
IMPACTO_TERRESTRE = {
    "drift_oscilador":           "Erro de posicionamento crescente. Frotas e agricultura de precisão afetadas.",
    "sincronizacao_constelacao": "Geometria PDOP degradada. Cobertura sul-americana comprometida.",
    "integridade_sinal_l1":      "Sinal L1 instável. Receptores GPS convencionais com falhas.",
    "integridade_sinal_l5":      "Sinal L5 instável. Receptores de alta precisão comprometidos.",
    "precisao_efemeride":        "Precisão de posicionamento degradada. Agricultura autônoma suspensa.",
    "margem_potencia":           "Risco de apagão do satélite. Perda total de cobertura na região.",
}


def classificar_param(nome: str, valor: float) -> str:
    """
    Classifica um parâmetro em 'NORMAL', 'ATENCAO' ou 'CRITICO'.

    Args:
        nome:  Nome do parâmetro (conforme THRESHOLDS).
        valor: Valor atual do parâmetro.

    Returns:
        String com o nível de criticidade.
    """
    t = THRESHOLDS.get(nome)
    if not t:
        return "NORMAL"

    inverso = t.get("inverso", False)

    if inverso:
        # Menor valor = pior (ex: % de sincronização)
        if valor < t["critico"]:
            return "CRITICO"
        elif valor < t["atencao"]:
            return "ATENCAO"
        return "NORMAL"
    else:
        # Maior valor = pior (ex: drift do oscilador)
        if valor > t["critico"]:
            return "CRITICO"
        elif valor > t["atencao"]:
            return "ATENCAO"
        return "NORMAL"


def avaliar(telemetria: dict) -> dict:
    """
    Avalia todos os parâmetros da telemetria e retorna um relatório completo.

    Args:
        telemetria: Dicionário retornado por telemetria.coletar().

    Returns:
        Dicionário com:
        - nivel_geral: nível de criticidade global da missão
        - status_params: status de cada parâmetro
        - alertas: lista de mensagens de alerta
        - respostas_automatizadas: ações já ativadas pelo sistema
        - impactos_terrestres: impactos terrestres identificados
    """
    alertas = []
    respostas = []
    impactos = []
    status_params = {}
    nivel_geral = "NORMAL"

    for nome, t in THRESHOLDS.items():
        if nome not in telemetria:
            continue

        valor = telemetria[nome]["valor"]
        unidade = telemetria[nome]["unidade"]
        status = classificar_param(nome, valor)
        status_params[nome] = status

        if status == "CRITICO":
            nivel_geral = "CRITICO"
            alertas.append(f"🔴 CRÍTICO — {nome}: {valor} {unidade}")

            # Ativa resposta automatizada em código Python
            if nome in RESPOSTAS_AUTOMATIZADAS:
                respostas.append(RESPOSTAS_AUTOMATIZADAS[nome])

            if nome in IMPACTO_TERRESTRE:
                impactos.append(IMPACTO_TERRESTRE[nome])

        elif status == "ATENCAO":
            if nivel_geral != "CRITICO":
                nivel_geral = "ATENCAO"
            alertas.append(f"🟡 ATENÇÃO — {nome}: {valor} {unidade}")

    if not alertas:
        alertas.append("✅ Todos os parâmetros dentro dos limites operacionais.")

    return {
        "nivel_geral":             nivel_geral,
        "status_params":           status_params,
        "alertas":                 alertas,
        "respostas_automatizadas": respostas,
        "impactos_terrestres":     impactos,
    }
