"""
Gerador de Cartões de Crédito Fictícios
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Gera números de cartão matematicamente válidos pelo Algoritmo de Luhn,
com bandeira, validade, CVV e titular aleatórios.

ATENÇÃO: Os cartões gerados são 100% fictícios.
Não possuem conta bancária vinculada e não funcionam em nenhum
sistema de pagamento real.
"""

import random
from cartao.luhn import validar, gerar_digito_verificador
from cartao.bandeiras import BANDEIRAS, detectar, obter_info


TITULARES = [
    "CARLOS A SILVA", "ANA P LIMA", "JOAO R COSTA",
    "MARIA S SOUZA", "PEDRO H ALVES", "JULIA M FERREIRA",
    "LUCAS T MENDES", "FERNANDA C ROCHA", "RAFAEL B SANTOS",
    "CAMILA D OLIVEIRA", "BRUNO G PEREIRA", "LETICIA F NUNES",
]


def formatar_numero(numero: str, bandeira: str) -> str:
    """
    Formata o número do cartão com espaços para exibição.

    Amex: XXXX XXXXXX XXXXX (4-6-5)
    Demais: XXXX XXXX XXXX XXXX (4-4-4-4)
    """
    n = numero.replace(" ", "")
    if bandeira == "Amex":
        return f"{n[:4]} {n[4:10]} {n[10:]}"
    return " ".join(n[i:i + 4] for i in range(0, len(n), 4))


class Cartao:
    """
    Representa um cartão de crédito fictício.

    Attributes:
        numero: Número completo do cartão.
        bandeira: Nome da bandeira (Visa, Mastercard, etc.).
        emoji: Emoji representativo da bandeira.
        cor: Cor para exibição no terminal.
        validade: Data de validade (MM/AA).
        cvv: Código de verificação.
        titular: Nome do titular.
        valido: Se passa na validação de Luhn.
    """

    def __init__(self):
        nome_bandeira = random.choice(list(BANDEIRAS.keys()))
        info = BANDEIRAS[nome_bandeira]
        prefixo = random.choice(info["prefixos"])
        tamanho = info["tamanho"]

        # Gera dígitos aleatórios + dígito verificador de Luhn
        meio = "".join(
            str(random.randint(0, 9))
            for _ in range(tamanho - len(prefixo) - 1)
        )
        self.numero = gerar_digito_verificador(prefixo + meio)
        self.bandeira = nome_bandeira
        self.emoji = info["emoji"]
        self.cor = info["cor"]

        mes = str(random.randint(1, 12)).zfill(2)
        ano = str(random.randint(27, 32))
        self.validade = f"{mes}/{ano}"

        cvv_len = info.get("cvv_tamanho", 3)
        self.cvv = "".join(
            str(random.randint(0, 9)) for _ in range(cvv_len)
        )

        self.titular = random.choice(TITULARES)
        self.valido = validar(self.numero)

    def numero_formatado(self) -> str:
        """Retorna o número formatado com espaços."""
        return formatar_numero(self.numero, self.bandeira)

    def numero_mascarado(self) -> str:
        """Retorna o número mascarado (ex: **** **** **** 1234)."""
        return f"**** **** **** {self.numero[-4:]}"

    def para_dict(self) -> dict:
        """Converte para dicionário (usado na criptografia)."""
        return {
            "numero": self.numero,
            "bandeira": self.bandeira,
            "validade": self.validade,
            "cvv": self.cvv,
            "titular": self.titular,
        }

    def __repr__(self) -> str:
        return f"Cartao({self.bandeira} {self.numero_mascarado()})"
