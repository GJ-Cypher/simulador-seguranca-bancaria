"""
Criptografia AES (Fernet)
━━━━━━━━━━━━━━━━━━━━━━━━

Como bancos protegem dados de cartão em repouso (at rest).

Fernet = AES-128-CBC + HMAC-SHA256
- AES (Advanced Encryption Standard): cifra simétrica padrão mundial
- CBC (Cipher Block Chaining): modo de operação que encadeia blocos
- HMAC-SHA256: garante que o dado não foi alterado (integridade)

Fluxo real em bancos:
  1. Cliente digita dados do cartão
  2. Dados são criptografados ANTES de salvar no banco de dados
  3. Chave de criptografia fica em um HSM (Hardware Security Module)
  4. Quando necessário, descriptografa apenas na memória

PCI-DSS (Payment Card Industry Data Security Standard):
  - Exige criptografia AES-128 ou superior para dados de cartão
  - Proíbe armazenar CVV após autorização
  - Exige rotação periódica de chaves

Referência: PCI DSS v4.0, NIST SP 800-38A
"""

from cryptography.fernet import Fernet
import json
import base64


class CofreAES:
    """
    Cofre digital que criptografa dados de cartão com AES.

    Simula como bancos armazenam dados sensíveis de forma segura,
    seguindo os princípios do PCI-DSS.
    """

    def __init__(self):
        self._chave = Fernet.generate_key()
        self._fernet = Fernet(self._chave)
        self._cofre: dict[str, bytes] = {}

    @property
    def chave_base64(self) -> str:
        """Retorna a chave de criptografia em Base64 (para demonstração)."""
        return self._chave.decode()

    @property
    def total_armazenados(self) -> int:
        """Quantidade de cartões no cofre."""
        return len(self._cofre)

    def criptografar(self, cartao_id: str, dados: dict) -> str:
        """
        Criptografa dados do cartão e armazena no cofre.

        Args:
            cartao_id: Identificador único do cartão.
            dados: Dicionário com dados sensíveis do cartão.

        Returns:
            Texto cifrado em Base64.
        """
        json_bytes = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        cifrado = self._fernet.encrypt(json_bytes)
        self._cofre[cartao_id] = cifrado
        return cifrado.decode()

    def descriptografar(self, cartao_id: str) -> dict | None:
        """
        Descriptografa dados do cartão pelo ID.

        Args:
            cartao_id: Identificador do cartão no cofre.

        Returns:
            Dicionário com dados originais ou None se não encontrado.
        """
        cifrado = self._cofre.get(cartao_id)
        if not cifrado:
            return None
        json_bytes = self._fernet.decrypt(cifrado)
        return json.loads(json_bytes.decode("utf-8"))

    def obter_cifrado(self, cartao_id: str) -> str | None:
        """Retorna o texto cifrado bruto (para demonstração visual)."""
        cifrado = self._cofre.get(cartao_id)
        return cifrado.decode() if cifrado else None

    def listar_ids(self) -> list[str]:
        """Lista todos os IDs de cartões armazenados."""
        return list(self._cofre.keys())

    def rotacionar_chave(self) -> str:
        """
        Rotaciona a chave de criptografia (boa prática PCI-DSS).

        Re-criptografa todos os dados com a nova chave.

        Returns:
            Nova chave em Base64.
        """
        nova_chave = Fernet.generate_key()
        novo_fernet = Fernet(nova_chave)

        novo_cofre: dict[str, bytes] = {}
        for cartao_id, cifrado_antigo in self._cofre.items():
            # Descriptografa com chave antiga
            dados_bytes = self._fernet.decrypt(cifrado_antigo)
            # Re-criptografa com chave nova
            novo_cofre[cartao_id] = novo_fernet.encrypt(dados_bytes)

        self._chave = nova_chave
        self._fernet = novo_fernet
        self._cofre = novo_cofre

        return nova_chave.decode()
