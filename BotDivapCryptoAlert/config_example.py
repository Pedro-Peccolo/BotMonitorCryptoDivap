"""
Arquivo de exemplo de configuração para o Bot DIVAP
Copie este arquivo para config.py e preencha com suas credenciais
"""

# ===============================
# CONFIGURAÇÕES - PREENCHA COM SUAS INFORMAÇÕES
# ===============================

# Configurações da Binance Futures
# Obtenha suas chaves em: https://www.binance.com/en/futures
BINANCE_API_KEY = "SUBSTITUA_PELA_SUA_API_KEY"
BINANCE_API_SECRET = "SUBSTITUA_PELA_SUA_API_SECRET"

# Configurações do Telegram Bot
# Crie seu bot com: @BotFather no Telegram
TELEGRAM_TOKEN = "SUBSTITUA_PELA_SUA_TOKEN"
# Para obter o CHAT_ID:
# 1. Adicione o bot ao seu grupo/canal
# 2. Envie uma mensagem
# 3. Acesse: https://api.telegram.org/bot<SEU_TOKEN>/getUpdates
TELEGRAM_CHAT_ID = "SUBSTITUA_PELO_SEU_CHAT_ID"

# Lista de ativos para monitorar (Binance Futures)
SYMBOLS = [
    'BTC/USDT',    # Bitcoin
    'ETH/USDT',    # Ethereum
    'BNB/USDT',    # Binance Coin
    'ADA/USDT',    # Cardano
    'SOL/USDT',    # Solana
    'DOT/USDT',    # Polkadot
    'AVAX/USDT',   # Avalanche
    'MATIC/USDT',  # Polygon
    'LINK/USDT',   # Chainlink
    'UNI/USDT',    # Uniswap
    'ALGO/USDT',   # Algorand
    'VET/USDT',    # VeChain
    'ICP/USDT',    # Internet Computer
    'FIL/USDT'     # Filecoin
]

# Timeframes para monitorar
TIMEFRAMES = ['5m', '15m', '1h']

# ===============================
# PARÂMETROS DE ANÁLISE TÉCNICA
# ===============================

# Volume mínimo de liquidação forçada (em USD)
MIN_LIQUIDATION_VOLUME_USD = 5_000_000

# Multiplicador do volume médio (ex: 2.0 = volume deve ser 2x maior que a média)
VOLUME_MULTIPLIER = 2.0

# Ratio mínimo do pavio (0.6 = 60% do range total da vela)
WICK_RATIO_THRESHOLD = 0.6

# Período para calcular média móvel do volume
VOLUME_AVERAGE_PERIOD = 20

# ===============================
# ZONAS DE LIQUIDEZ (ATUALIZE REGULARMENTE)
# ===============================
# Estas são as zonas de liquidez importantes para cada ativo
# Baseie-se em análise técnica, suportes/resistências, máximas/mínimas históricas
# Tolerância: ±2% do nível configurado

LIQUIDITY_ZONES = {
    'BTC/USDT': [
        45000,  # Suporte importante
        50000,  # Meta psicológica
        55000,  # Resistência intermediária
        60000,  # Alto histórico recente
        65000   # Próxima resistência maior
    ],
    'ETH/USDT': [
        2500,   # Suporte
        3000,   # Meta psicológica
        3500,   # Resistência
        4000,   # Alto histórico
        4500    # Próxima meta
    ],
    'BNB/USDT': [
        300,    # Suporte
        400,    # Meta psicológica
        500,    # Resistência
        600     # Próxima meta
    ],
    'ADA/USDT': [
        0.5,    # Suporte
        1.0,    # Meta psicológica
        1.5,    # Resistência
        2.0     # Próxima meta
    ],
    'SOL/USDT': [
        100,    # Suporte
        150,    # Meta psicológica
        200,    # Resistência
        250     # Próxima meta
    ],
    'DOT/USDT': [
        20,     # Suporte
        30,     # Meta psicológica
        40,     # Resistência
        50      # Próxima meta
    ],
    'AVAX/USDT': [
        30,     # Suporte
        40,     # Meta psicológica
        50,     # Resistência
        60      # Próxima meta
    ],
    'MATIC/USDT': [
        1.0,    # Suporte
        1.5,    # Meta psicológica
        2.0,    # Resistência
        2.5     # Próxima meta
    ],
    'LINK/USDT': [
        15,     # Suporte
        20,     # Meta psicológica
        25,     # Resistência
        30      # Próxima meta
    ],
    'UNI/USDT': [
        10,     # Suporte
        15,     # Meta psicológica
        20,     # Resistência
        25      # Próxima meta
    ],
    'ALGO/USDT': [
        1.0,    # Suporte
        1.5,    # Meta psicológica
        2.0     # Resistência
    ],
    'VET/USDT': [
        0.05,   # Suporte
        0.10,   # Meta psicológica
        0.15    # Resistência
    ],
    'ICP/USDT': [
        10,     # Suporte
        15,     # Meta psicológica
        20,     # Resistência
        25      # Próxima meta
    ],
    'FIL/USDT': [
        5,      # Suporte
        10,     # Meta psicológica
        15,     # Resistência
        20      # Próxima meta
    ]
}

# ===============================
# CONFIGURAÇÕES DE MONITORAMENTO
# ===============================

# Intervalo entre ciclos de monitoramento (segundos)
MONITORING_INTERVAL_SECONDS = 30

# Máximo de tentativas para requisições com erro
MAX_RETRIES = 3

# ===============================
# FIM DA CONFIGURAÇÃO
# ===============================
print("✅ Configuração carregada com sucesso!")
print(f"📊 Monitorando {len(SYMBOLS)} ativos em {len(TIMEFRAMES)} timeframes")
print(f"🎯 Zonas de liquidez configuradas para {len(LIQUIDITY_ZONES)} ativos")
print(f"⚙️ Volume mínimo: ${MIN_LIQUIDATION_VOLUME_USD:,.0f}")
print(f"⚙️ Multiplicador volume: {VOLUME_MULTIPLIER}x")
print(f"⚙️ Threshold pavio: {WICK_RATIO_THRESHOLD*100}%")
