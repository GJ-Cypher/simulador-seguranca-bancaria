"""
Motor de Detecção de Fraude
━━━━━━━━━━━━━━━━━━━━━━━━━━

Implementa um motor de regras similar aos sistemas antifraude
de bancos como Itaú, Nubank, Bradesco, etc.

Como funciona na vida real:
  1. Cada transação passa por dezenas de REGRAS em milissegundos
  2. Cada regra atribui uma PONTUAÇÃO DE RISCO
  3. A soma das pontuações determina a DECISÃO:
     - 0-29:  ✓ APROVADO (baixo risco)
     - 30-59: ⚠ REVISÃO MANUAL (risco médio)
     - 60+:   ✗ BLOQUEADO (alto risco)

Regras implementadas neste simulador:
  - Velocidade:  muitas transações em pouco tempo
  - Valor alto:  compras acima do padrão
  - Horário:     madrugada (1h-5h) é mais arriscado
  - Categoria:   lojas de risco elevado
  - Localidade:  compra em local diferente do habitual

Na vida real, bancos usam Machine Learning (Random Forest,
Redes Neurais) treinados com milhões de transações para
detectar padrões que regras simples não capturam.

Referência: ISO 8583 (mensageria financeira), PCI DSS v4.0
"""

from datetime import datetime
import random


class RegraFraude:
    """Representa uma regra individual do motor antifraude."""

    def __init__(self, nome: str, descricao: str, pontos_max: int):
        self.nome = nome
        self.descricao = descricao
        self.pontos_max = pontos_max


# Definição das regras
REGRAS = {
    "velocidade": RegraFraude(
        "velocidade",
        "Muitas transações em pouco tempo (velocity check)",
        30,
    ),
    "valor_alto": RegraFraude(
        "valor_alto",
        "Valor acima do limite habitual do cliente",
        35,
    ),
    "horario": RegraFraude(
        "horario",
        "Transação em horário incomum (madrugada 1h-5h)",
        25,
    ),
    "categoria": RegraFraude(
        "categoria",
        "Categoria do estabelecimento com risco elevado",
        15,
    ),
    "localidade": RegraFraude(
        "localidade",
        "Localidade diferente da habitual (simulado)",
        35,
    ),
}


class MotorAntifraude:
    """
    Motor de regras para detecção de fraude em transações.

    Analisa cada transação em tempo real e atribui uma pontuação
    de risco com base em múltiplas regras de segurança.
    """

    def __init__(self):
        self.historico_analises: list[dict] = []
        self._transacoes_recentes: list[datetime] = []
        self.total_aprovadas = 0
        self.total_bloqueadas = 0
        self.total_revisao = 0

    @property
    def total_analisadas(self) -> int:
        return len(self.historico_analises)

    def analisar(self, valor: float, loja: str,
                 horario: datetime | None = None) -> dict:
        """
        Analisa uma transação e retorna o resultado com pontuação de risco.

        Args:
            valor: Valor da transação em reais.
            loja: Nome do estabelecimento.
            horario: Momento da transação (usa agora se não informado).

        Returns:
            Dicionário com pontuação, decisão, alertas e detalhes.
        """
        if horario is None:
            horario = datetime.now()

        alertas: list[dict] = []
        pontuacao = 0

        # ── Regra 1: Velocidade ──
        self._transacoes_recentes.append(horario)
        # Remove transações com mais de 5 minutos
        recentes = [
            t for t in self._transacoes_recentes
            if (horario - t).total_seconds() < 300
        ]
        self._transacoes_recentes = recentes

        if len(recentes) > 3:
            pts = min(len(recentes) * 8, 30)
            alertas.append({
                "regra": "velocidade",
                "pontos": pts,
                "detalhe": f"{len(recentes)} transações nos últimos 5 min",
            })
            pontuacao += pts

        # ── Regra 2: Valor alto ──
        if valor > 500:
            pts = 20
            if valor > 1000:
                pts = 35
            elif valor > 800:
                pts = 28
            alertas.append({
                "regra": "valor_alto",
                "pontos": pts,
                "detalhe": f"R$ {valor:,.2f} acima do limite usual",
            })
            pontuacao += pts

        # ── Regra 3: Horário suspeito ──
        if 1 <= horario.hour <= 5:
            pts = 25
            alertas.append({
                "regra": "horario",
                "pontos": pts,
                "detalhe": f"Transação às {horario.strftime('%H:%M')} (madrugada)",
            })
            pontuacao += pts

        # ── Regra 4: Categoria de risco ──
        categorias_risco = {
            "Decolar": 15,
            "Steam": 10,
            "Internacional": 20,
        }
        for categoria, pts in categorias_risco.items():
            if categoria.lower() in loja.lower():
                alertas.append({
                    "regra": "categoria",
                    "pontos": pts,
                    "detalhe": f"Loja '{loja}' em categoria de risco",
                })
                pontuacao += pts
                break

        # ── Regra 5: Localidade anômala (simulado) ──
        if random.random() < 0.08:
            pts = 35
            alertas.append({
                "regra": "localidade",
                "pontos": pts,
                "detalhe": "Localização diferente do padrão do cliente",
            })
            pontuacao += pts

        # ── Decisão final ──
        pontuacao = min(pontuacao, 100)

        if pontuacao >= 60:
            decisao = "BLOQUEADO"
            cor = "red"
            icone = "✗"
            self.total_bloqueadas += 1
        elif pontuacao >= 30:
            decisao = "REVISÃO MANUAL"
            cor = "yellow"
            icone = "⚠"
            self.total_revisao += 1
        else:
            decisao = "APROVADO"
            cor = "green"
            icone = "✓"
            self.total_aprovadas += 1

        resultado = {
            "pontuacao": pontuacao,
            "decisao": decisao,
            "cor": cor,
            "icone": icone,
            "alertas": alertas,
            "horario": horario.strftime("%H:%M:%S"),
            "loja": loja,
            "valor": valor,
            "total_regras_ativadas": len(alertas),
        }

        self.historico_analises.append(resultado)
        return resultado
