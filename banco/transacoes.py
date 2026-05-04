"""
Processador de Transações
━━━━━━━━━━━━━━━━━━━━━━━━━

Gerencia o processamento de compras simuladas,
integrando com o motor antifraude.
"""

from datetime import datetime


LOJAS = [
    ("🎬 Netflix",    "R$ 39,90",   39.90),
    ("🍔 iFood",      "R$ 87,50",   87.50),
    ("📦 Amazon",     "R$ 234,00",  234.00),
    ("🚗 Uber",       "R$ 28,40",   28.40),
    ("🎮 Steam",      "R$ 149,90",  149.90),
    ("✈️  Decolar",    "R$ 890,00",  890.00),
    ("🛒 Americanas", "R$ 112,00",  112.00),
    ("📱 Claro",      "R$ 55,99",   55.99),
    ("💻 Kabum",      "R$ 3.499,00", 3499.00),
    ("🏥 Drogasil",   "R$ 67,30",   67.30),
]


class RegistroTransacao:
    """Representa uma transação individual."""

    def __init__(self, loja: str, valor_texto: str, valor: float,
                 status: str, cartao_mascarado: str, bandeira: str,
                 analise_fraude: dict | None = None):
        self.loja = loja
        self.valor_texto = valor_texto
        self.valor = valor
        self.status = status
        self.cartao_mascarado = cartao_mascarado
        self.bandeira = bandeira
        self.analise_fraude = analise_fraude
        self.horario = datetime.now().strftime("%H:%M:%S")


class Historico:
    """Gerencia o histórico de transações."""

    def __init__(self):
        self.transacoes: list[RegistroTransacao] = []

    @property
    def total(self) -> int:
        return len(self.transacoes)

    @property
    def total_aprovadas(self) -> int:
        return sum(1 for t in self.transacoes if "Aprovad" in t.status)

    @property
    def total_recusadas(self) -> int:
        return sum(1 for t in self.transacoes if "Recusad" in t.status or "Bloquead" in t.status)

    def adicionar(self, transacao: RegistroTransacao):
        """Adiciona uma transação ao histórico."""
        self.transacoes.append(transacao)

    def listar(self) -> list[RegistroTransacao]:
        """Retorna todas as transações."""
        return self.transacoes
