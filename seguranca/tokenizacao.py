"""
Tokenização de Cartão
━━━━━━━━━━━━━━━━━━━━━

Como Apple Pay, Google Pay e Nubank protegem seu cartão.

O que é tokenização?
  Substitui o número REAL do cartão por um TOKEN aleatório.
  O token pode ser usado para pagamento, mas é inútil se roubado
  porque só funciona no contexto autorizado.

Fluxo real:
  1. Você cadastra o cartão no Apple Pay
  2. Apple envia o número ao banco via canal seguro
  3. Banco gera um TOKEN (DPAN - Device Primary Account Number)
  4. Token é armazenado no celular (Secure Element)
  5. Nas compras, o token é enviado — NUNCA o número real

Vantagens:
  ✓ Se o token vazar, não compromete o cartão real
  ✓ Tokens podem ser revogados sem trocar o cartão
  ✓ Cada dispositivo tem seu próprio token
  ✓ Reduz escopo de conformidade PCI-DSS

Referência: EMVCo Payment Tokenisation Specification
"""

import secrets
import hashlib
from datetime import datetime


class SistemaTokens:
    """
    Sistema de tokenização que substitui números reais por tokens seguros.

    Simula o processo usado por wallets digitais (Apple Pay, Google Pay)
    e gateways de pagamento (Stripe, PagSeguro).
    """

    def __init__(self):
        self._token_para_dados: dict[str, dict] = {}
        self._numero_para_token: dict[str, str] = {}

    @property
    def total_tokens(self) -> int:
        """Quantidade de tokens ativos."""
        return len(self._token_para_dados)

    def tokenizar(self, numero_cartao: str, bandeira: str,
                  titular: str = "") -> str:
        """
        Gera um token seguro para substituir o número do cartão.

        Args:
            numero_cartao: Número real do cartão.
            bandeira: Nome da bandeira.
            titular: Nome do titular.

        Returns:
            Token no formato TOK-XXXX-XXXX-XXXX.
        """
        # Se já existe token para este cartão, retorna o mesmo
        if numero_cartao in self._numero_para_token:
            return self._numero_para_token[numero_cartao]

        # Gera token aleatório no formato visual
        partes = [secrets.token_hex(2).upper() for _ in range(3)]
        token = f"TOK-{partes[0]}-{partes[1]}-{partes[2]}"

        # Armazena mapeamento seguro (hash do número, nunca o número real)
        self._token_para_dados[token] = {
            "numero_hash": hashlib.sha256(numero_cartao.encode()).hexdigest(),
            "ultimos_4": numero_cartao[-4:],
            "bandeira": bandeira,
            "titular": titular,
            "criado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "ativo": True,
        }
        self._numero_para_token[numero_cartao] = token

        return token

    def validar_token(self, token: str) -> dict | None:
        """
        Verifica se um token existe e está ativo.

        Returns:
            Dados do token ou None.
        """
        dados = self._token_para_dados.get(token)
        if dados and dados["ativo"]:
            return dados
        return None

    def revogar_token(self, token: str) -> bool:
        """
        Revoga um token (ex: celular perdido).

        Returns:
            True se o token foi revogado com sucesso.
        """
        if token in self._token_para_dados:
            self._token_para_dados[token]["ativo"] = False
            return True
        return False

    def listar_tokens(self) -> list[tuple[str, dict]]:
        """Lista todos os tokens e seus dados."""
        return list(self._token_para_dados.items())
