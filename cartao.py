import random
import time
import sys
import os

# Corrige encoding para emojis no Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    os.environ["PYTHONIOENCODING"] = "utf-8"

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.columns import Columns
from rich import box
from rich.prompt import Prompt
from datetime import datetime

console = Console(force_terminal=True)

# ─────────────────────────────────────────
#  ALGORITMO DE LUHN
# ─────────────────────────────────────────

def validar_luhn(numero: str) -> bool:
    """Valida um número de cartão usando o algoritmo de Luhn."""
    digitos = [int(d) for d in numero if d.isdigit()]
    soma = 0
    inverter = False
    for d in reversed(digitos):
        if inverter:
            d *= 2
            if d > 9:
                d -= 9
        soma += d
        inverter = not inverter
    return soma % 10 == 0


def gerar_digito_luhn(parcial: str) -> str:
    """Gera o dígito verificador de Luhn para completar o número."""
    soma = 0
    inverter = True
    for d in reversed([int(c) for c in parcial if c.isdigit()]):
        if inverter:
            d *= 2
            if d > 9:
                d -= 9
        soma += d
        inverter = not inverter
    check = (10 - (soma % 10)) % 10
    return parcial + str(check)


# ─────────────────────────────────────────
#  BANDEIRAS
# ─────────────────────────────────────────

BANDEIRAS = {
    "Visa":       {"prefixos": ["4"],             "tamanho": 16, "emoji": "💳", "cor": "blue"},
    "Mastercard": {"prefixos": ["51","52","53","54","55"], "tamanho": 16, "emoji": "🔴", "cor": "red"},
    "Amex":       {"prefixos": ["34","37"],        "tamanho": 15, "emoji": "💠", "cor": "cyan"},
    "Elo":        {"prefixos": ["6362","6363"],    "tamanho": 16, "emoji": "🟡", "cor": "yellow"},
    "Hipercard":  {"prefixos": ["606282"],         "tamanho": 16, "emoji": "🟣", "cor": "magenta"},
}


def detectar_bandeira(numero: str) -> str:
    """Detecta a bandeira com base no prefixo do número."""
    n = numero.replace(" ", "")
    for nome, info in BANDEIRAS.items():
        for prefixo in info["prefixos"]:
            if n.startswith(prefixo):
                return nome
    return "Desconhecida"


# ─────────────────────────────────────────
#  GERAÇÃO DE CARTÃO
# ─────────────────────────────────────────

TITULARES = [
    "CARLOS A SILVA", "ANA P LIMA", "JOAO R COSTA",
    "MARIA S SOUZA", "PEDRO H ALVES", "JULIA M FERREIRA",
    "LUCAS T MENDES", "FERNANDA C ROCHA",
]

def formatar_numero(numero: str, bandeira: str) -> str:
    """Formata o número do cartão com espaços."""
    n = numero.replace(" ", "")
    if bandeira == "Amex":
        return f"{n[:4]} {n[4:10]} {n[10:]}"
    return " ".join(n[i:i+4] for i in range(0, len(n), 4))


class Cartao:
    def __init__(self):
        nome_bandeira = random.choice(list(BANDEIRAS.keys()))
        info = BANDEIRAS[nome_bandeira]
        prefixo = random.choice(info["prefixos"])
        tamanho = info["tamanho"]

        # Gera dígitos aleatórios até o dígito verificador
        meio = "".join(str(random.randint(0, 9)) for _ in range(tamanho - len(prefixo) - 1))
        self.numero = gerar_digito_luhn(prefixo + meio)
        self.bandeira = nome_bandeira
        self.emoji = info["emoji"]
        self.cor = info["cor"]

        mes = str(random.randint(1, 12)).zfill(2)
        ano = str(random.randint(27, 32))
        self.validade = f"{mes}/{ano}"

        cvv_len = 4 if nome_bandeira == "Amex" else 3
        self.cvv = "".join(str(random.randint(0, 9)) for _ in range(cvv_len))

        self.titular = random.choice(TITULARES)
        self.valido = validar_luhn(self.numero)

    def numero_formatado(self) -> str:
        return formatar_numero(self.numero, self.bandeira)

    def numero_mascarado(self) -> str:
        return f"**** **** **** {self.numero[-4:]}"


# ─────────────────────────────────────────
#  EXIBIÇÃO
# ─────────────────────────────────────────

def exibir_cartao(cartao: Cartao):
    """Renderiza o cartão no terminal."""
    status_cor = "green" if cartao.valido else "red"
    status_txt = "✓ VÁLIDO" if cartao.valido else "✗ INVÁLIDO"

    cor = cartao.cor
    linhas = Text()
    linhas.append(f"\n  {cartao.emoji}  {cartao.bandeira.upper()}", style=f"bold {cor}")
    linhas.append(f"\n\n  {cartao.numero_formatado()}", style="bold white")
    linhas.append(f"\n\n  {cartao.titular}", style="dim white")
    linhas.append(f"          Validade: ", style="dim")
    linhas.append(cartao.validade, style="white")
    linhas.append(f"\n\n  Algoritmo Luhn: ", style="dim")
    linhas.append(status_txt, style=f"bold {status_cor}")
    linhas.append("\n")

    console.print(Panel(linhas, title="[bold]Cartão Gerado[/bold]",
                        border_style=cor, padding=(0, 2), width=52))


def exibir_detalhes(cartao: Cartao):
    """Exibe tabela com detalhes técnicos do cartão."""
    tabela = Table(box=box.ROUNDED, border_style="dim", show_header=False, padding=(0, 2))
    tabela.add_column("Campo", style="dim", width=16)
    tabela.add_column("Valor", style="white")

    tabela.add_row("Bandeira",       f"{cartao.emoji} {cartao.bandeira}")
    tabela.add_row("Número",         cartao.numero_formatado())
    tabela.add_row("Titular",        cartao.titular)
    tabela.add_row("Validade",       cartao.validade)
    tabela.add_row("CVV",            cartao.cvv)
    tabela.add_row("Luhn válido",    "✓ Sim" if cartao.valido else "✗ Não")
    tabela.add_row("Dígito final",   cartao.numero[-1])
    tabela.add_row("Comprimento",    str(len(cartao.numero)))

    console.print(tabela)


# ─────────────────────────────────────────
#  SIMULAÇÃO DE COMPRAS
# ─────────────────────────────────────────

LOJAS = [
    ("🎬 Netflix",   "R$ 39,90"),
    ("🍔 iFood",     "R$ 87,50"),
    ("📦 Amazon",    "R$ 234,00"),
    ("🚗 Uber",      "R$ 28,40"),
    ("🎮 Steam",     "R$ 149,90"),
    ("✈️  Decolar",   "R$ 890,00"),
    ("🛒 Americanas","R$ 112,00"),
    ("📱 Claro",     "R$ 55,99"),
]

historico: list[dict] = []


def simular_compra(cartao: Cartao):
    """Exibe lojas e processa uma compra simulada."""
    if not cartao.valido:
        console.print("\n[bold red]  ✗ Cartão inválido. Compras não permitidas.[/bold red]\n")
        return

    console.print("\n[bold]  Escolha uma loja:[/bold]\n")
    for i, (loja, valor) in enumerate(LOJAS, 1):
        console.print(f"  [{i:2}] {loja:<22} [green]{valor}[/green]")

    console.print()
    escolha = Prompt.ask("  Número da loja (ou 0 para cancelar)", default="0")

    if not escolha.isdigit() or int(escolha) == 0:
        console.print("[dim]  Cancelado.[/dim]\n")
        return

    idx = int(escolha) - 1
    if idx < 0 or idx >= len(LOJAS):
        console.print("[red]  Opção inválida.[/red]\n")
        return

    loja, valor = LOJAS[idx]
    console.print(f"\n  [dim]Processando pagamento em[/dim] [bold]{loja}[/bold] [dim]...[/dim]")

    for _ in range(3):
        time.sleep(0.4)
        console.print("  [dim]·[/dim]", end="")
    console.print()

    aprovado = random.random() > 0.15  # 85% de aprovação

    if aprovado:
        console.print(f"\n  [bold green]✓ APROVADO![/bold green]  {loja} — {valor}")
        console.print(f"  [dim]Cartão: {cartao.numero_mascarado()} | {cartao.bandeira}[/dim]\n")
    else:
        console.print(f"\n  [bold red]✗ RECUSADO.[/bold red] Tente outro cartão ou contate o banco.\n")

    historico.append({
        "loja":     loja,
        "valor":    valor,
        "status":   "✓ Aprovado" if aprovado else "✗ Recusado",
        "cartao":   cartao.numero_mascarado(),
        "bandeira": cartao.bandeira,
        "hora":     datetime.now().strftime("%H:%M:%S"),
    })


def exibir_historico():
    """Mostra tabela de compras realizadas."""
    if not historico:
        console.print("\n[dim]  Nenhuma transação registrada ainda.[/dim]\n")
        return

    tabela = Table(title="Histórico de Transações", box=box.ROUNDED,
                   border_style="dim", header_style="bold dim")
    tabela.add_column("Hora",    style="dim",   width=10)
    tabela.add_column("Loja",    style="white", width=20)
    tabela.add_column("Valor",   style="green", width=12)
    tabela.add_column("Cartão",  style="dim",   width=22)
    tabela.add_column("Status",  width=14)

    for t in historico:
        cor = "green" if "Aprovado" in t["status"] else "red"
        tabela.add_row(
            t["hora"], t["loja"], t["valor"],
            f"{t['cartao']} ({t['bandeira']})",
            f"[{cor}]{t['status']}[/{cor}]"
        )
    console.print(tabela)


# ─────────────────────────────────────────
#  VALIDAÇÃO MANUAL
# ─────────────────────────────────────────

def validar_manual():
    """Permite ao usuário digitar um número para validar."""
    console.print()
    numero = Prompt.ask("  Digite o número do cartão (sem espaços)")
    numero = numero.replace(" ", "").replace("-", "")

    if not numero.isdigit():
        console.print("[red]  Número inválido. Use apenas dígitos.[/red]\n")
        return

    valido = validar_luhn(numero)
    bandeira = detectar_bandeira(numero)
    info_b = BANDEIRAS.get(bandeira, {})
    emoji = info_b.get("emoji", "💳")
    cor = info_b.get("cor", "white")

    console.print()
    console.print(f"  Número:   [bold]{formatar_numero(numero, bandeira)}[/bold]")
    console.print(f"  Bandeira: {emoji} [{cor}]{bandeira}[/{cor}]")
    console.print(f"  Luhn:     {'[bold green]✓ VÁLIDO[/bold green]' if valido else '[bold red]✗ INVÁLIDO[/bold red]'}")
    console.print()


# ─────────────────────────────────────────
#  MENU PRINCIPAL
# ─────────────────────────────────────────

def menu():
    cartao: Cartao | None = None

    console.print(Panel(
        "[bold]Sistema de Validação de Cartão de Crédito[/bold]\n[dim]Algoritmo de Luhn · Geração Aleatória · Simulação de Compras[/dim]",
        border_style="yellow", padding=(1, 4)
    ))

    while True:
        console.print("\n[bold]  Menu:[/bold]")
        console.print("  [1] Gerar novo cartão")
        console.print("  [2] Ver detalhes técnicos")
        console.print("  [3] Simular compra")
        console.print("  [4] Validar número manualmente")
        console.print("  [5] Ver histórico de transações")
        console.print("  [0] Sair\n")

        opcao = Prompt.ask("  Escolha", choices=["0","1","2","3","4","5"], default="1")

        if opcao == "0":
            console.print("\n[dim]  Encerrando...[/dim]\n")
            break

        elif opcao == "1":
            cartao = Cartao()
            exibir_cartao(cartao)

        elif opcao == "2":
            if not cartao:
                console.print("[yellow]  Gere um cartão primeiro (opção 1).[/yellow]")
            else:
                exibir_detalhes(cartao)

        elif opcao == "3":
            if not cartao:
                console.print("[yellow]  Gere um cartão primeiro (opção 1).[/yellow]")
            else:
                simular_compra(cartao)

        elif opcao == "4":
            validar_manual()

        elif opcao == "5":
            exibir_historico()


if __name__ == "__main__":
    menu()
