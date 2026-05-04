"""
Hashing Seguro (PBKDF2-HMAC-SHA256)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Por que bancos NUNCA armazenam CVV ou senhas em texto puro?

Se um invasor acessa o banco de dados, ele veria:
  ❌ Texto puro:  "123"         → roubo imediato
  ✓  Hash:        "a1b2c3d4..." → inútil sem a chave

Conceitos importantes:
- HASH: função matemática de mão única (não dá para reverter)
- SALT: valor aleatório adicionado ao dado antes do hash
         (impede ataques de rainbow table)
- PBKDF2: aplica o hash milhares de vezes (100.000+)
          tornando ataques de força bruta inviáveis
- HMAC: garante integridade e autenticidade do hash

Na prática:
  CVV "123" + salt "abc" → 100.000 iterações → hash final

Referência: NIST SP 800-132
"""

import hashlib
import hmac as hmac_lib
import secrets


class HashSeguro:
    """Sistema de hashing para dados sensíveis como CVV e senhas."""

    ALGORITMO = "pbkdf2-hmac-sha256"
    ITERACOES = 100_000

    @staticmethod
    def gerar_hash(dado: str, iteracoes: int = ITERACOES) -> dict:
        """
        Gera um hash seguro com salt aleatório.

        Args:
            dado: Texto a ser hasheado (CVV, senha, etc.).
            iteracoes: Número de iterações do PBKDF2.

        Returns:
            Dicionário com hash, salt, algoritmo e iterações.
        """
        salt = secrets.token_hex(16)
        hash_resultado = hashlib.pbkdf2_hmac(
            "sha256",
            dado.encode("utf-8"),
            salt.encode("utf-8"),
            iterations=iteracoes,
        ).hex()

        return {
            "hash": hash_resultado,
            "salt": salt,
            "algoritmo": HashSeguro.ALGORITMO,
            "iteracoes": iteracoes,
        }

    @staticmethod
    def verificar(dado: str, hash_salvo: str, salt: str,
                  iteracoes: int = ITERACOES) -> bool:
        """
        Verifica se um dado corresponde ao hash salvo.

        Usa hmac.compare_digest para evitar ataques de timing.

        Args:
            dado: Texto original para comparar.
            hash_salvo: Hash armazenado anteriormente.
            salt: Salt usado na geração do hash.
            iteracoes: Número de iterações do PBKDF2.

        Returns:
            True se o dado corresponde ao hash.
        """
        hash_teste = hashlib.pbkdf2_hmac(
            "sha256",
            dado.encode("utf-8"),
            salt.encode("utf-8"),
            iterations=iteracoes,
        ).hex()

        # compare_digest evita ataques de timing side-channel
        return hmac_lib.compare_digest(hash_teste, hash_salvo)

    @staticmethod
    def demonstrar(dado: str) -> dict:
        """
        Demonstra o processo completo de hash para fins educacionais.

        Returns:
            Dicionário com todas as etapas do processo.
        """
        salt = secrets.token_hex(16)

        # SHA-256 simples (inseguro sozinho)
        sha256_simples = hashlib.sha256(dado.encode()).hexdigest()

        # SHA-256 com salt (melhor, mas ainda rápido demais)
        sha256_com_salt = hashlib.sha256(
            (dado + salt).encode()
        ).hexdigest()

        # PBKDF2 completo (seguro — o que bancos usam)
        pbkdf2_final = hashlib.pbkdf2_hmac(
            "sha256",
            dado.encode("utf-8"),
            salt.encode("utf-8"),
            iterations=HashSeguro.ITERACOES,
        ).hex()

        return {
            "dado_original": dado,
            "salt": salt,
            "sha256_simples": sha256_simples,
            "sha256_com_salt": sha256_com_salt,
            "pbkdf2_final": pbkdf2_final,
            "iteracoes": HashSeguro.ITERACOES,
        }
