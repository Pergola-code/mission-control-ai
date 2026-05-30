"""Gerador de banner ASCII — MobilitySat Mission Control AI."""

import argparse
import pyfiglet
from rich.console import Console
from rich.align import Align
from rich.text import Text

console = Console()


def mostrar_banner_padrao():
    """Exibe o banner padrão do projeto."""
    linha1 = pyfiglet.figlet_format("MobilitySat", font="ansi_shadow")
    linha2 = pyfiglet.figlet_format("Mission Control", font="ansi_shadow")

    console.print(Align.center(Text(linha1, style="bold #A855F7")))
    console.print(Align.center(Text(linha2, style="bold #06B6D4")))
    console.print(Align.center(
        Text("── 2026.1 · Prompt Engineering and AI · FIAP ──",
             style="italic #8484A0")
    ))


def listar_fontes():
    """Lista todas as fontes disponíveis no PyFiglet."""
    fontes = pyfiglet.FigletFont.getFonts()
    console.print(f"[bold cyan]{len(fontes)} fontes disponíveis:[/bold cyan]")
    for f in sorted(fontes):
        console.print(f"  {f}")


def testar_fonte(fonte: str, texto: str):
    """Testa uma fonte específica com o texto fornecido."""
    try:
        resultado = pyfiglet.figlet_format(texto, font=fonte)
        console.print(Text(resultado, style="bold #06B6D4"))
    except pyfiglet.FontNotFound:
        console.print(f"[red]Fonte '{fonte}' não encontrada.[/red]")


def demo():
    """Demonstra 8 fontes diferentes lado a lado."""
    fontes_demo = ["ansi_shadow", "slant", "block", "banner3-D", "doom", "larry3d", "standard", "big"]
    texto = "MobilitySat"
    for fonte in fontes_demo:
        console.print(f"\n[bold yellow]Fonte: {fonte}[/bold yellow]")
        try:
            resultado = pyfiglet.figlet_format(texto, font=fonte)
            console.print(Text(resultado, style="bold #06B6D4"))
        except Exception:
            console.print(f"[dim]  (fonte indisponível)[/dim]")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gerador de banner ASCII — Mission Control AI")
    parser.add_argument("-fonts", action="store_true", help="Lista todas as fontes disponíveis")
    parser.add_argument("-font", type=str, help="Testa uma fonte específica")
    parser.add_argument("-text", type=str, default="Mission Control AI", help="Texto para o banner")
    parser.add_argument("-demo", action="store_true", help="Demonstra 8 fontes diferentes")
    args = parser.parse_args()

    if args.fonts:
        listar_fontes()
    elif args.font:
        testar_fonte(args.font, args.text)
    elif args.demo:
        demo()
    else:
        mostrar_banner_padrao()
