"""
Bandeiras de Cartão de Crédito
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Cada bandeira possui prefixos (BIN/IIN) padronizados pelo ISO/IEC 7812.
O BIN (Bank Identification Number) são os primeiros 6-8 dígitos
que identificam o banco emissor e a bandeira.

Exemplos reais de prefixos:
- Visa:       começa com 4
- Mastercard: começa com 51-55 ou 2221-2720
- Amex:       começa com 34 ou 37
- Elo:        começa com 6362, 6363 (entre outros)
- Hipercard:  começa com 606282
"""


BANDEIRAS: dict[str, dict] = {
    "Visa": {
        "prefixos": ["4"],
        "tamanho": 16,
        "emoji": "💳",
        "cor": "blue",
        "cvv_tamanho": 3,
        "descricao": "Maior bandeira do mundo — aceita em 200+ países.",
    },
    "Mastercard": {
        "prefixos": ["51", "52", "53", "54", "55"],
        "tamanho": 16,
        "emoji": "🔴",
        "cor": "red",
        "cvv_tamanho": 3,
        "descricao": "Segunda maior bandeira — forte na Europa e América Latina.",
    },
    "Amex": {
        "prefixos": ["34", "37"],
        "tamanho": 15,
        "emoji": "💠",
        "cor": "cyan",
        "cvv_tamanho": 4,  # Amex usa 4 dígitos (CID)
        "descricao": "American Express — cartões premium com CVV de 4 dígitos.",
    },
    "Elo": {
        "prefixos": ["6362", "6363"],
        "tamanho": 16,
        "emoji": "🟡",
        "cor": "yellow",
        "cvv_tamanho": 3,
        "descricao": "Bandeira brasileira — criada por Bradesco, BB e Caixa.",
    },
    "Hipercard": {
        "prefixos": ["606282"],
        "tamanho": 16,
        "emoji": "🟣",
        "cor": "magenta",
        "cvv_tamanho": 3,
        "descricao": "Bandeira brasileira do grupo Itaú Unibanco.",
    },
}


def detectar(numero: str) -> str:
    """
    Detecta a bandeira com base no prefixo (BIN) do número.

    Args:
        numero: Número do cartão (com ou sem espaços).

    Returns:
        Nome da bandeira ou 'Desconhecida'.
    """
    n = numero.replace(" ", "")
    # Verifica prefixos mais longos primeiro para evitar falso positivo
    for nome, info in sorted(
        BANDEIRAS.items(),
        key=lambda x: max(len(p) for p in x[1]["prefixos"]),
        reverse=True,
    ):
        for prefixo in info["prefixos"]:
            if n.startswith(prefixo):
                return nome
    return "Desconhecida"


def obter_info(nome: str) -> dict:
    """Retorna informações da bandeira pelo nome."""
    return BANDEIRAS.get(nome, {
        "emoji": "💳",
        "cor": "white",
        "cvv_tamanho": 3,
        "descricao": "Bandeira não reconhecida.",
    })
