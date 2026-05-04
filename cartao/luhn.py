"""
Algoritmo de Luhn (Módulo 10)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Criado em 1954 por Hans Peter Luhn, engenheiro da IBM.
É o algoritmo padrão usado por TODAS as bandeiras de cartão
(Visa, Mastercard, Amex, etc.) para validar números.

Como funciona:
1. Percorre os dígitos da direita para a esquerda.
2. Dobra cada segundo dígito.
3. Se o resultado > 9, subtrai 9.
4. Soma todos os dígitos.
5. Se a soma % 10 == 0, o número é válido.

Referência: ISO/IEC 7812-1
"""


def validar(numero: str) -> bool:
    """
    Valida um número de cartão usando o algoritmo de Luhn.

    Args:
        numero: String contendo apenas dígitos do cartão.

    Returns:
        True se o número passa na validação de Luhn.
    """
    digitos = [int(d) for d in numero if d.isdigit()]
    if len(digitos) < 2:
        return False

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


def gerar_digito_verificador(parcial: str) -> str:
    """
    Gera o dígito verificador de Luhn para completar o número.

    Args:
        parcial: Número do cartão sem o último dígito.

    Returns:
        Número completo com dígito verificador.
    """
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
