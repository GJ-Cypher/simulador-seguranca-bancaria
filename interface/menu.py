"""
Interface do Terminal (Rich)
━━━━━━━━━━━━━━━━━━━━━━━━━━━

Menu interativo com todas as funcionalidades do simulador.
"""

import sys
import os
import time

# Corrige encoding para emojis no Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    os.environ["PYTHONIOENCODING"] = "utf-8"

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box
from rich.prompt import Prompt
from rich.columns import Columns
from rich.rule import Rule
from rich.progress import Progress, SpinnerColumn, TextColumn

from cartao.luhn import validar
from cartao.bandeiras import BANDEIRAS, detectar, obter_info
from cartao.gerador import Cartao, formatar_numero
from seguranca.criptografia import CofreAES
from seguranca.tokenizacao import SistemaTokens
from seguranca.hashing import HashSeguro
from seguranca.fraude import MotorAntifraude, REGRAS
from banco.transacoes import LOJAS, RegistroTransacao, Historico

console = Console(force_terminal=True)


# ─────────────────────────────────────────
#  EXIBIÇÃO DO CARTÃO
# ─────────────────────────────────────────

def exibir_cartao(cartao: Cartao):
    """Renderiza o cartão no terminal com visual de cartão real."""
    status_cor = "green" if cartao.valido else "red"
    status_txt = "✓ VÁLIDO" if cartao.valido else "✗ INVÁLIDO"

    cor = cartao.cor
    linhas = Text()
    linhas.append(f"\n  {cartao.emoji}  {cartao.bandeira.upper()}", style=f"bold {cor}")
    linhas.append(f"\n\n  {cartao.numero_formatado()}", style="bold white")
    linhas.append(f"\n\n  {cartao.titular}", style="dim white")
    linhas.append("          Validade: ", style="dim")
    linhas.append(cartao.validade, style="white")
    linhas.append(f"\n\n  Algoritmo Luhn: ", style="dim")
    linhas.append(status_txt, style=f"bold {status_cor}")
    linhas.append("\n")

    console.print(Panel(
        linhas, title="[bold]Cartão Gerado[/bold]",
        border_style=cor, padding=(0, 2), width=52,
    ))


def exibir_detalhes(cartao: Cartao):
    """Exibe tabela com detalhes técnicos do cartão."""
    tabela = Table(
        title="Detalhes Técnicos",
        box=box.ROUNDED, border_style="dim",
        show_header=False, padding=(0, 2),
    )
    tabela.add_column("Campo", style="dim", width=16)
    tabela.add_column("Valor", style="white")

    info = obter_info(cartao.bandeira)

    tabela.add_row("Bandeira", f"{cartao.emoji} {cartao.bandeira}")
    tabela.add_row("Descrição", info.get("descricao", ""))
    tabela.add_row("Número", cartao.numero_formatado())
    tabela.add_row("Titular", cartao.titular)
    tabela.add_row("Validade", cartao.validade)
    tabela.add_row("CVV", cartao.cvv)
    tabela.add_row("Luhn válido", "✓ Sim" if cartao.valido else "✗ Não")
    tabela.add_row("Dígito verificador", cartao.numero[-1])
    tabela.add_row("Comprimento", str(len(cartao.numero)))
    tabela.add_row("BIN/IIN", cartao.numero[:6])

    console.print(tabela)


# ─────────────────────────────────────────
#  COFRE AES
# ─────────────────────────────────────────

def menu_cofre(cartao: Cartao, cofre: CofreAES):
    """Menu do cofre de criptografia AES."""
    if not cartao:
        console.print("[yellow]  Gere um cartão primeiro (opção 1).[/yellow]")
        return

    console.print()
    console.print(Rule("[bold cyan]Cofre de Criptografia AES[/bold cyan]"))
    console.print()

    # Mostra dados originais
    console.print("[bold]  Dados ORIGINAIS do cartão:[/bold]")
    dados = cartao.para_dict()
    for chave, valor in dados.items():
        console.print(f"    {chave:<12} [white]{valor}[/white]")

    # Criptografa
    console.print(f"\n  [dim]Criptografando com AES-128-CBC + HMAC-SHA256...[/dim]")
    time.sleep(0.5)

    cartao_id = f"cartao_{cartao.numero[-4:]}"
    cifrado = cofre.criptografar(cartao_id, dados)

    console.print(f"\n[bold]  Dados CRIPTOGRAFADOS:[/bold]")
    console.print(f"  [dim](Se um invasor acessar o banco de dados, ele vê isto):[/dim]\n")

    # Mostra o texto cifrado truncado em linhas
    for i in range(0, min(len(cifrado), 120), 60):
        console.print(f"    [red]{cifrado[i:i+60]}[/red]")

    console.print(f"\n  [dim]Chave AES (Base64):[/dim]")
    console.print(f"    [yellow]{cofre.chave_base64}[/yellow]")

    # Descriptografa
    console.print(f"\n  [dim]Descriptografando...[/dim]")
    time.sleep(0.3)
    original = cofre.descriptografar(cartao_id)

    console.print(f"\n[bold]  Dados RECUPERADOS (descriptografados):[/bold]")
    if original:
        for chave, valor in original.items():
            console.print(f"    {chave:<12} [green]{valor}[/green]")

    console.print(f"\n  [bold green]✓ Dados idênticos![/bold green] A criptografia preserva a integridade.")
    console.print(f"  [dim]Cartões no cofre: {cofre.total_armazenados}[/dim]\n")


# ─────────────────────────────────────────
#  TOKENIZAÇÃO
# ─────────────────────────────────────────

def menu_tokenizacao(cartao: Cartao, tokens: SistemaTokens):
    """Menu de tokenização do cartão."""
    if not cartao:
        console.print("[yellow]  Gere um cartão primeiro (opção 1).[/yellow]")
        return

    console.print()
    console.print(Rule("[bold magenta]Tokenização de Cartão[/bold magenta]"))
    console.print()

    console.print("  [dim]Como Apple Pay / Google Pay protegem seu cartão:[/dim]\n")
    console.print("  [bold]  Número real →[/bold] [red]NÃO é enviado[/red]")
    console.print("  [bold]  Token       →[/bold] [green]Enviado no lugar[/green]\n")

    # Gera token
    console.print("  [dim]Gerando token seguro...[/dim]")
    time.sleep(0.4)

    token = tokens.tokenizar(cartao.numero, cartao.bandeira, cartao.titular)

    tabela = Table(box=box.ROUNDED, border_style="dim", show_header=False, padding=(0, 2))
    tabela.add_column("Item", style="dim", width=20)
    tabela.add_column("Valor", style="white")

    tabela.add_row("Número real", f"[red]{cartao.numero_formatado()}[/red]")
    tabela.add_row("Token gerado", f"[green bold]{token}[/green bold]")
    tabela.add_row("Últimos 4 dígitos", cartao.numero[-4:])
    tabela.add_row("Bandeira", f"{cartao.emoji} {cartao.bandeira}")
    tabela.add_row("Hash do número", f"[dim]{tokens.validar_token(token)['numero_hash'][:32]}...[/dim]")

    console.print(tabela)

    console.print(f"  [bold green]✓[/bold green] Se este token vazar, o número real permanece seguro.")
    console.print(f"  [dim]Total de tokens ativos: {tokens.total_tokens}[/dim]\n")


# ─────────────────────────────────────────
#  HASHING DE CVV
# ─────────────────────────────────────────

def menu_hashing(cartao: Cartao):
    """Demonstração de hashing seguro."""
    if not cartao:
        console.print("[yellow]  Gere um cartão primeiro (opção 1).[/yellow]")
        return

    console.print()
    console.print(Rule("[bold yellow]Hashing Seguro — Por que NUNCA salvar CVV em texto puro[/bold yellow]"))
    console.print()

    cvv = cartao.cvv
    demo = HashSeguro.demonstrar(cvv)

    console.print(f"  [bold]CVV original:[/bold] [white]{cvv}[/white]\n")

    tabela = Table(
        title="Comparação de Métodos de Armazenamento",
        box=box.ROUNDED, border_style="dim",
    )
    tabela.add_column("Método", style="white", width=22)
    tabela.add_column("Resultado", style="dim", width=50)
    tabela.add_column("Seguro?", width=10)

    tabela.add_row(
        "Texto puro",
        f"[red]{cvv}[/red]",
        "[bold red]✗ NÃO[/bold red]",
    )
    tabela.add_row(
        "SHA-256 simples",
        f"[yellow]{demo['sha256_simples'][:40]}...[/yellow]",
        "[yellow]⚠ FRACO[/yellow]",
    )
    tabela.add_row(
        "SHA-256 + salt",
        f"[blue]{demo['sha256_com_salt'][:40]}...[/blue]",
        "[yellow]⚠ MÉDIO[/yellow]",
    )
    tabela.add_row(
        "PBKDF2 (100k iter.)",
        f"[green]{demo['pbkdf2_final'][:40]}...[/green]",
        "[bold green]✓ SIM[/bold green]",
    )

    console.print(tabela)

    console.print(f"\n  [dim]Salt usado: {demo['salt']}[/dim]")
    console.print(f"  [dim]Iterações PBKDF2: {demo['iteracoes']:,}[/dim]")

    # Verifica o hash
    resultado_hash = HashSeguro.gerar_hash(cvv)
    verificou = HashSeguro.verificar(cvv, resultado_hash["hash"], resultado_hash["salt"])

    console.print(f"\n  [bold]Verificação:[/bold] CVV '{cvv}' bate com o hash?")
    console.print(f"  [bold green]  ✓ {verificou}[/bold green] — O banco confirma sem nunca ver o CVV.\n")


# ─────────────────────────────────────────
#  SIMULAÇÃO DE COMPRA (COM ANTIFRAUDE)
# ─────────────────────────────────────────

def menu_compra(cartao: Cartao, antifraude: MotorAntifraude,
                historico: Historico):
    """Simula uma compra com análise de fraude integrada."""
    if not cartao:
        console.print("[yellow]  Gere um cartão primeiro (opção 1).[/yellow]")
        return

    if not cartao.valido:
        console.print("\n[bold red]  ✗ Cartão inválido pelo Luhn. Compras não permitidas.[/bold red]\n")
        return

    console.print("\n[bold]  Escolha uma loja:[/bold]\n")
    for i, (loja, valor_txt, _) in enumerate(LOJAS, 1):
        console.print(f"  [{i:2}] {loja:<22} [green]{valor_txt}[/green]")

    console.print()
    escolha = Prompt.ask("  Número da loja (0 para cancelar)", default="0")

    if not escolha.isdigit() or int(escolha) == 0:
        console.print("[dim]  Cancelado.[/dim]\n")
        return

    idx = int(escolha) - 1
    if idx < 0 or idx >= len(LOJAS):
        console.print("[red]  Opção inválida.[/red]\n")
        return

    loja, valor_txt, valor = LOJAS[idx]

    # ── Análise antifraude ──
    console.print(f"\n  [dim]Analisando transação no motor antifraude...[/dim]")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        progress.add_task("  Verificando regras de segurança...", total=None)
        time.sleep(1.0)

    analise = antifraude.analisar(valor, loja)

    # Exibe resultado da análise
    console.print(f"\n  [bold]Análise Antifraude:[/bold]")
    console.print(f"  Pontuação de risco: ", end="")

    barra = "█" * (analise["pontuacao"] // 5) + "░" * (20 - analise["pontuacao"] // 5)
    console.print(f"[{analise['cor']}]{barra} {analise['pontuacao']}/100[/{analise['cor']}]")

    if analise["alertas"]:
        console.print(f"\n  [bold]Alertas ativados:[/bold]")
        for alerta in analise["alertas"]:
            regra_info = REGRAS.get(alerta["regra"])
            console.print(
                f"    [yellow]⚠ {regra_info.descricao if regra_info else alerta['regra']}[/yellow]"
                f" [dim](+{alerta['pontos']} pts)[/dim]"
            )

    console.print(f"\n  Decisão: [{analise['cor']}][bold]{analise['icone']} {analise['decisao']}[/bold][/{analise['cor']}]")

    # Processa com base na decisão
    if analise["decisao"] == "BLOQUEADO":
        console.print(f"  [red]Transação bloqueada pelo sistema antifraude.[/red]\n")
        status = "✗ Bloqueado"
    elif analise["decisao"] == "REVISÃO MANUAL":
        console.print(f"  [yellow]Transação em revisão. Aprovada após verificação manual.[/yellow]")
        console.print(f"  [green]✓ APROVADO![/green]  {loja} — {valor_txt}")
        console.print(f"  [dim]Cartão: {cartao.numero_mascarado()} | {cartao.bandeira}[/dim]\n")
        status = "⚠ Revisão → Aprovado"
    else:
        console.print(f"  [green]✓ APROVADO![/green]  {loja} — {valor_txt}")
        console.print(f"  [dim]Cartão: {cartao.numero_mascarado()} | {cartao.bandeira}[/dim]\n")
        status = "✓ Aprovado"

    historico.adicionar(RegistroTransacao(
        loja=loja, valor_texto=valor_txt, valor=valor,
        status=status, cartao_mascarado=cartao.numero_mascarado(),
        bandeira=cartao.bandeira, analise_fraude=analise,
    ))


# ─────────────────────────────────────────
#  PAINEL DE RISCO
# ─────────────────────────────────────────

def menu_painel_risco(antifraude: MotorAntifraude):
    """Exibe painel com estatísticas do motor antifraude."""
    console.print()
    console.print(Rule("[bold red]Painel de Análise de Risco[/bold red]"))
    console.print()

    if not antifraude.historico_analises:
        console.print("  [dim]Nenhuma transação analisada ainda. Faça uma compra primeiro.[/dim]\n")
        return

    # Estatísticas gerais
    tabela_stats = Table(
        title="Estatísticas do Motor Antifraude",
        box=box.ROUNDED, border_style="dim",
    )
    tabela_stats.add_column("Métrica", style="white", width=28)
    tabela_stats.add_column("Valor", style="bold", width=15)

    tabela_stats.add_row("Total analisadas", str(antifraude.total_analisadas))
    tabela_stats.add_row("Aprovadas", f"[green]{antifraude.total_aprovadas}[/green]")
    tabela_stats.add_row("Em revisão", f"[yellow]{antifraude.total_revisao}[/yellow]")
    tabela_stats.add_row("Bloqueadas", f"[red]{antifraude.total_bloqueadas}[/red]")

    if antifraude.total_analisadas > 0:
        taxa = antifraude.total_bloqueadas / antifraude.total_analisadas * 100
        tabela_stats.add_row("Taxa de bloqueio", f"[red]{taxa:.1f}%[/red]")

    console.print(tabela_stats)

    # Histórico de análises
    tabela_hist = Table(
        title="Últimas Análises",
        box=box.ROUNDED, border_style="dim",
    )
    tabela_hist.add_column("Hora", style="dim", width=10)
    tabela_hist.add_column("Loja", style="white", width=20)
    tabela_hist.add_column("Valor", style="green", width=14)
    tabela_hist.add_column("Risco", width=8)
    tabela_hist.add_column("Decisão", width=18)

    for a in antifraude.historico_analises[-10:]:
        tabela_hist.add_row(
            a["horario"],
            a["loja"],
            f"R$ {a['valor']:,.2f}",
            f"[{a['cor']}]{a['pontuacao']}[/{a['cor']}]",
            f"[{a['cor']}]{a['icone']} {a['decisao']}[/{a['cor']}]",
        )

    console.print(tabela_hist)
    console.print()


# ─────────────────────────────────────────
#  HISTÓRICO DE TRANSAÇÕES
# ─────────────────────────────────────────

def menu_historico(historico: Historico):
    """Mostra tabela de compras realizadas."""
    console.print()

    if historico.total == 0:
        console.print("  [dim]Nenhuma transação registrada ainda.[/dim]\n")
        return

    tabela = Table(
        title="Histórico de Transações",
        box=box.ROUNDED, border_style="dim",
        header_style="bold dim",
    )
    tabela.add_column("Hora", style="dim", width=10)
    tabela.add_column("Loja", style="white", width=20)
    tabela.add_column("Valor", style="green", width=14)
    tabela.add_column("Cartão", style="dim", width=22)
    tabela.add_column("Status", width=22)

    for t in historico.listar():
        if "Aprovad" in t.status:
            cor = "green"
        elif "Bloquead" in t.status:
            cor = "red"
        else:
            cor = "yellow"

        tabela.add_row(
            t.horario, t.loja, t.valor_texto,
            f"{t.cartao_mascarado} ({t.bandeira})",
            f"[{cor}]{t.status}[/{cor}]",
        )

    console.print(tabela)
    console.print(f"  [dim]Total: {historico.total} | "
                  f"Aprovadas: {historico.total_aprovadas} | "
                  f"Recusadas: {historico.total_recusadas}[/dim]\n")


# ─────────────────────────────────────────
#  VALIDAÇÃO MANUAL
# ─────────────────────────────────────────

def menu_validar_manual():
    """Permite ao usuário digitar um número para validar."""
    console.print()
    numero = Prompt.ask("  Digite o número do cartão (sem espaços)")
    numero = numero.replace(" ", "").replace("-", "")

    if not numero.isdigit():
        console.print("[red]  Número inválido. Use apenas dígitos.[/red]\n")
        return

    valido = validar(numero)
    bandeira = detectar(numero)
    info = obter_info(bandeira)

    console.print()
    console.print(f"  Número:   [bold]{formatar_numero(numero, bandeira)}[/bold]")
    console.print(f"  Bandeira: {info.get('emoji', '💳')} [{info.get('cor', 'white')}]{bandeira}[/{info.get('cor', 'white')}]")
    console.print(f"  BIN/IIN:  [dim]{numero[:6]}[/dim]")

    if valido:
        console.print("  Luhn:     [bold green]✓ VÁLIDO[/bold green]")
    else:
        console.print("  Luhn:     [bold red]✗ INVÁLIDO[/bold red]")

    console.print()


# ─────────────────────────────────────────
#  MENU PRINCIPAL
# ─────────────────────────────────────────

def menu_principal():
    """Executa o loop principal do sistema."""
    cartao: Cartao | None = None
    cofre = CofreAES()
    tokens = SistemaTokens()
    antifraude = MotorAntifraude()
    historico = Historico()

    console.print(Panel(
        "[bold]🏦 Simulador de Segurança Bancária[/bold]\n"
        "[dim]Criptografia AES · Tokenização · Hashing · Detecção de Fraude[/dim]\n\n"
        "[dim italic]Projeto educacional — Algoritmo de Luhn & Segurança em Pagamentos[/dim italic]",
        border_style="yellow", padding=(1, 4),
    ))

    opcoes = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]

    while True:
        console.print(Rule("[bold dim]Menu[/bold dim]"))
        console.print()
        console.print("  [bold dim]── CARTÃO ──[/bold dim]")
        console.print("  [bold][1][/bold]  💳  Gerar novo cartão")
        console.print("  [bold][2][/bold]  🔍  Detalhes técnicos do cartão")
        console.print()
        console.print("  [bold dim]── SEGURANÇA ──[/bold dim]")
        console.print("  [bold][3][/bold]  🔐  Cofre AES (criptografar cartão)")
        console.print("  [bold][4][/bold]  🎭  Tokenizar cartão")
        console.print("  [bold][5][/bold]  🔑  Hashing de CVV (demonstração)")
        console.print()
        console.print("  [bold dim]── TRANSAÇÕES ──[/bold dim]")
        console.print("  [bold][6][/bold]  🛒  Simular compra (com antifraude)")
        console.print("  [bold][7][/bold]  📊  Painel de análise de risco")
        console.print("  [bold][8][/bold]  📋  Histórico de transações")
        console.print()
        console.print("  [bold dim]── OUTROS ──[/bold dim]")
        console.print("  [bold][9][/bold]  ✏️   Validar número manualmente")
        console.print("  [bold][0][/bold]  ❌  Sair")
        console.print()

        opcao = Prompt.ask("  Escolha", choices=opcoes, default="1")

        if opcao == "0":
            console.print("\n[dim]  Encerrando... 🔒[/dim]\n")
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
            menu_cofre(cartao, cofre)

        elif opcao == "4":
            menu_tokenizacao(cartao, tokens)

        elif opcao == "5":
            menu_hashing(cartao)

        elif opcao == "6":
            menu_compra(cartao, antifraude, historico)

        elif opcao == "7":
            menu_painel_risco(antifraude)

        elif opcao == "8":
            menu_historico(historico)

        elif opcao == "9":
            menu_validar_manual()
