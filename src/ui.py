"""
Interface CLI estilo Claude Code — usa Rich + prompt-toolkit.
Banner ASCII colorido, painéis renderizados e prompt editável.
"""

import pyfiglet
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.spinner import Spinner
from rich.live import Live
from prompt_toolkit import PromptSession
from prompt_toolkit.styles import Style
from datetime import datetime

console = Console()

ESTILO_PROMPT = Style.from_dict({"prompt": "#A855F7 bold"})
session = PromptSession(style=ESTILO_PROMPT)

PERSONAS_VALIDAS = ["engenheiro", "gestor", "agricultor"]

COMANDOS = {
    "/help":    "Exibe esta tabela de comandos",
    "/status":  "Mostra snapshot atual da telemetria",
    "/cenario": "Altera cenário: /cenario [normal|atencao|critico|misto]",
    "/persona": "Altera persona: /persona [engenheiro|gestor|agricultor]",
    "/about":   "Informações sobre o projeto",
    "/clear":   "Limpa a tela",
    "/exit":    "Encerra o sistema",
}

DESCRICAO_PERSONAS = {
    "engenheiro": "🔧 Engenheiro de Segmento Espacial — respostas técnicas com protocolos e subsistemas",
    "gestor":     "📦 Gestor de Frota Logística — foco em impacto operacional e janelas de decisão",
    "agricultor": "🌱 Operador de Agricultura de Precisão — respostas diretas em metros e sim/não",
}


def mostrar_banner():
    """Exibe o banner ASCII colorido e o painel de boas-vindas."""
    linha1 = pyfiglet.figlet_format("MobilitySat", font="ansi_shadow")
    linha2 = pyfiglet.figlet_format("Mission Control", font="ansi_shadow")

    from rich.align import Align
    console.print(Align.center(Text(linha1, style="bold #A855F7")))
    console.print(Align.center(Text(linha2, style="bold #06B6D4")))
    console.print(Align.center(
        Text("── 2026.1 · Prompt Engineering and AI · FIAP ──\n",
             style="italic #8484A0")
    ))

    console.print(Panel.fit(
        "[bold]Sistema de monitoramento operacional de satélite GNSS[/bold]\n"
        "Trilha: 🚗 MobilitySat — Mobilidade e Logística\n"
        "Modelo: gpt-oss:120b via Ollama Cloud\n\n"
        "Digite sua pergunta ou use [bold cyan]/help[/bold cyan] para ver os comandos.",
        title="◆ MISSION CONTROL AI",
        border_style="#06B6D4",
        subtitle="MobilitySat-1 | MEO 20.200 km",
    ))


def mostrar_resposta(texto: str, persona: str = "engenheiro"):
    """Renderiza a resposta da IA em um painel formatado com timestamp e persona ativa."""
    agora = datetime.now().strftime("%H:%M:%S")
    emoji_persona = {"engenheiro": "🔧", "gestor": "📦", "agricultor": "🌱"}
    subtitulo = f"{agora} · persona: {emoji_persona.get(persona, '')} {persona}"
    console.print(Panel(
        texto,
        title="◆ Mission Control AI",
        subtitle=subtitulo,
        border_style="#A855F7",
        padding=(1, 2),
    ))


def mostrar_status(texto: str):
    """Renderiza um painel de status da missão."""
    agora = datetime.now().strftime("%H:%M:%S")
    console.print(Panel(
        texto,
        title="📡 Status da Missão",
        subtitle=agora,
        border_style="#06B6D4",
        padding=(0, 1),
    ))


def mostrar_ajuda():
    """Exibe a tabela de comandos disponíveis."""
    tabela = Table(title="Comandos disponíveis", border_style="#06B6D4", show_lines=True)
    tabela.add_column("Comando", style="bold cyan", no_wrap=True)
    tabela.add_column("Descrição", style="white")

    for cmd, desc in COMANDOS.items():
        tabela.add_row(cmd, desc)

    console.print(tabela)


def mostrar_about():
    """Exibe informações sobre o projeto."""
    console.print(Panel(
        "[bold]Mission Control AI — MobilitySat[/bold]\n\n"
        "Disciplina: Prompt Engineering and Artificial Intelligence\n"
        "Trilha: 🚗 MobilitySat — Satélite GNSS de Navegação\n"
        "Autor: Felipe Perdigão Macedo | RM 570990 | 1CCPJ\n"
        "FIAP — Ciência da Computação | 2026\n\n"
        "[bold]Parâmetros monitorados:[/bold]\n"
        "  • Drift do oscilador atômico de rubídio\n"
        "  • Sincronização com a constelação GNSS\n"
        "  • Integridade do sinal L1 (1575.42 MHz) e L5 (1176.45 MHz)\n"
        "  • Precisão da efeméride orbital\n"
        "  • Margem de potência dos painéis solares\n\n"
        "[bold]Personas disponíveis:[/bold]\n"
        "  🔧 engenheiro — análise técnica de subsistemas\n"
        "  📦 gestor     — impacto em frotas e logística\n"
        "  🌱 agricultor — autorização de ciclos autônomos\n\n"
        "[bold]Impacto terrestre:[/bold]\n"
        "  Frotas logísticas | Agricultura de precisão | Veículos autônomos",
        title="ℹ About",
        border_style="#8484A0",
        padding=(1, 2),
    ))


def run_cli(engine):
    """Loop principal da interface CLI."""
    mostrar_banner()

    if not engine.is_ready():
        console.print(
            "\n⚠ Engine status: AGUARDANDO IMPLEMENTAÇÃO ✗\n",
            style="yellow"
        )

    while True:
        try:
            entrada = session.prompt("❯ ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Encerrando Mission Control AI...[/dim]")
            break

        if not entrada:
            continue

        if entrada == "/exit":
            console.print("[dim]Encerrando Mission Control AI. Até logo.[/dim]")
            break

        if entrada == "/help":
            mostrar_ajuda()
            continue

        if entrada == "/about":
            mostrar_about()
            continue

        if entrada == "/clear":
            console.clear()
            mostrar_banner()
            continue

        if entrada == "/status":
            with Live(Spinner("dots", text="Coletando telemetria..."), console=console, transient=True):
                snapshot = engine.status_snapshot()
            mostrar_status(snapshot)
            continue

        if entrada.startswith("/cenario"):
            partes = entrada.split()
            if len(partes) < 2:
                console.print("[yellow]Uso: /cenario [normal|atencao|critico|misto][/yellow]")
            else:
                resultado = engine.set_cenario(partes[1].lower())
                console.print(resultado)
            continue

        if entrada.startswith("/persona"):
            partes = entrada.split()
            if len(partes) < 2:
                console.print(
                    f"[yellow]Uso: /persona [{' | '.join(PERSONAS_VALIDAS)}][/yellow]\n"
                    f"Persona atual: [bold]{engine.persona_atual}[/bold]"
                )
            else:
                resultado = engine.set_persona(partes[1].lower())
                console.print(resultado)
                if partes[1].lower() in DESCRICAO_PERSONAS:
                    console.print(f"[dim]{DESCRICAO_PERSONAS[partes[1].lower()]}[/dim]")
            continue

        if entrada.startswith("/"):
            console.print(
                f"[red]Comando desconhecido: '{entrada}'. "
                f"Use /help para ver os comandos disponíveis.[/red]"
            )
            continue

        # Análise com IA
        with Live(
            Spinner("dots", text="[cyan]Analisando telemetria...[/cyan]"),
            console=console,
            transient=True,
        ):
            resposta = engine.analyze(entrada)

        mostrar_resposta(resposta, persona=engine.persona_atual)
