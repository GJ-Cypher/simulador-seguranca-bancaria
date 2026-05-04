# 🏦 Simulador de Segurança Bancária

> Projeto educacional em Python que demonstra conceitos reais de segurança usados por bancos e fintechs para proteger dados de cartões de crédito.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![Licença](https://img.shields.io/badge/Licença-MIT-green)
![Status](https://img.shields.io/badge/Status-Em%20Desenvolvimento-yellow)

---

## 📋 Sobre

Este simulador implementa — de forma didática — os mesmos mecanismos de segurança que bancos como **Itaú, Nubank, Bradesco** e fintechs utilizam para proteger dados sensíveis de cartões de crédito.

O objetivo é **aprender na prática** os conceitos de:

| Conceito | O que faz | Referência |
|----------|-----------|------------|
| **Algoritmo de Luhn** | Valida números de cartão matematicamente | ISO/IEC 7812 |
| **Criptografia AES** | Protege dados em repouso (at rest) | PCI DSS v4.0 |
| **Tokenização** | Substitui número real por token seguro | EMVCo Spec |
| **Hashing PBKDF2** | Armazena CVV/senhas de forma irreversível | NIST SP 800-132 |
| **Detecção de Fraude** | Analisa transações em tempo real | ISO 8583 |

---

## 🚀 Como Executar

### Pré-requisitos

- Python 3.11 ou superior

### Instalação

```bash
# Clone o repositório
git clone https://github.com/SEU_USUARIO/simulador-seguranca-bancaria.git
cd simulador-seguranca-bancaria

# Crie o ambiente virtual
python -m venv .venv

# Ative o ambiente virtual
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Instale as dependências
pip install -r requirements.txt
```

### Execução

```bash
python main.py
```

---

## 🏗️ Arquitetura do Projeto

```
simulador-seguranca-bancaria/
│
├── main.py                  # Ponto de entrada
│
├── cartao/                  # Módulo de cartão de crédito
│   ├── luhn.py              # Algoritmo de Luhn (validação)
│   ├── bandeiras.py         # Bandeiras (Visa, Mastercard, etc.)
│   └── gerador.py           # Gerador de cartões fictícios
│
├── seguranca/               # Módulo de segurança bancária
│   ├── criptografia.py      # Criptografia AES (Fernet)
│   ├── tokenizacao.py       # Tokenização (estilo Apple Pay)
│   ├── hashing.py           # Hashing PBKDF2-HMAC-SHA256
│   └── fraude.py            # Motor de detecção de fraude
│
├── banco/                   # Módulo bancário
│   └── transacoes.py        # Processamento de transações
│
├── interface/               # Interface do terminal
│   └── menu.py              # Menu interativo (Rich)
│
├── requirements.txt         # Dependências
├── .gitignore               # Arquivos ignorados pelo Git
└── README.md                # Documentação
```

---

## 🔐 Funcionalidades

### 1. Geração de Cartão (Algoritmo de Luhn)
Gera números fictícios matematicamente válidos para bandeiras reais:
- **Visa** (prefixo 4)
- **Mastercard** (prefixos 51-55)
- **American Express** (prefixos 34, 37)
- **Elo** (prefixos 6362, 6363)
- **Hipercard** (prefixo 606282)

### 2. Criptografia AES (Cofre Digital)
Demonstra como bancos armazenam dados de cartão:
- Criptografia **AES-128-CBC + HMAC-SHA256** (via Fernet)
- Rotação de chaves (exigência PCI-DSS)
- Dados criptografados ficam ilegíveis sem a chave

### 3. Tokenização
Simula o processo usado por Apple Pay e Google Pay:
- Gera tokens únicos que substituem o número real
- Tokens podem ser revogados sem trocar o cartão
- Hash SHA-256 do número original (nunca armazenado em texto)

### 4. Hashing Seguro
Mostra por que bancos NUNCA armazenam CVV em texto puro:
- Comparação: texto puro vs SHA-256 vs PBKDF2
- **100.000 iterações** de PBKDF2-HMAC-SHA256
- Salt aleatório de 128 bits
- Proteção contra timing attacks

### 5. Detecção de Fraude
Motor de regras com 5 verificações em tempo real:
- **Velocidade**: muitas transações em pouco tempo
- **Valor alto**: compras acima do padrão
- **Horário**: transações na madrugada
- **Categoria**: lojas de risco elevado
- **Localidade**: compra em local diferente do habitual

Resultado com pontuação de risco:
- `0-29`: ✓ Aprovado
- `30-59`: ⚠ Revisão Manual
- `60-100`: ✗ Bloqueado

---

## 📚 Conceitos de Segurança Abordados

### PCI DSS (Payment Card Industry Data Security Standard)
Norma obrigatória para qualquer empresa que processa dados de cartão:
- Exige criptografia AES-128 ou superior
- Proíbe armazenar CVV após autorização
- Exige rotação periódica de chaves
- Requer monitoramento contínuo de transações

### LGPD (Lei Geral de Proteção de Dados)
Lei brasileira que protege dados pessoais:
- Dados de cartão são dados sensíveis
- Exige consentimento e transparência
- Multas de até 2% do faturamento

### OWASP Top 10
As vulnerabilidades mais comuns em aplicações web, que este projeto ajuda a entender:
- A02: Falhas criptográficas
- A04: Design inseguro
- A07: Falhas de autenticação

---

## 🛠️ Tecnologias

| Tecnologia | Uso |
|------------|-----|
| **Python 3.11+** | Linguagem principal |
| **Rich** | Interface rica no terminal |
| **Cryptography** | Criptografia AES (Fernet) |
| **hashlib** | Hashing PBKDF2-HMAC-SHA256 |
| **secrets** | Geração segura de tokens e salts |

---

## ⚠️ Aviso Legal

Este projeto é **exclusivamente educacional**. Os cartões gerados são fictícios e não funcionam em nenhum sistema de pagamento real. O uso indevido de informações de cartão de crédito é crime previsto no Código Penal Brasileiro (Art. 171).

---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

Feito com 💛 e Python.
