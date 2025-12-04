# 🤖 Bot de Alerta DIVAP (Divergence/Liquidation Area Price Action)

Este bot monitora ativos de criptomoedas em tempo real e identifica possíveis áreas de liquidez baseadas em volume de liquidação forçada e padrões de rejeição de preço.

## 📋 Funcionalidades

- **Multi-Ativo**: Monitora 14+ ativos simultaneamente
- **Multi-Timeframe**: Análise em 5m, 15m e 1h
- **Alertas Telegram**: Notificações em tempo real
- **3 Tipos de Alerta**:
  - 🟡 **Possível DIVAP**: Quando todos os critérios são atendidos + zona de liquidez
  - 🟢 **DIVAP Confirmado**: Quando há engolfo da vela de rejeição (sinal de entrada)
  - 🔵 **Movimento**: Critérios atendidos mas fora da zona de liquidez

## 🚀 Instalação e Configuração

### 1. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar APIs

#### Binance Futures API
**NÃO É NECESSÁRIA** - O bot usa apenas dados públicos da API da Binance (OHLCV e liquidações forçadas).

#### Telegram Bot (Opcional)
1. Encontre [@BotFather](https://t.me/botfather) no Telegram
2. Envie `/newbot` e siga as instruções
3. Copie o token do bot
4. Crie um grupo/canal e adicione o bot como administrador
5. Envie uma mensagem no grupo e acesse:
   ```
   https://api.telegram.org/bot<SEU_TOKEN>/getUpdates
   ```
6. Copie o `chat_id` do grupo

### 3. Configurar o Script

**Para monitoramento básico (console), nenhuma configuração adicional é necessária!**

O bot usa apenas dados públicos da Binance. Se quiser ativar notificações Telegram no futuro:

```python
# Configurações do Telegram (descomente quando quiser usar)
TELEGRAM_TOKEN = "seu_telegram_token_aqui"
TELEGRAM_CHAT_ID = "seu_chat_id_aqui"
```

### 4. Configurar Zonas de Liquidez

Atualize o dicionário `LIQUIDITY_ZONES` com os níveis importantes para cada ativo baseado na sua análise técnica:

```python
LIQUIDITY_ZONES = {
    'BTC/USDT': [45000, 50000, 55000, 60000, 65000],
    'ETH/USDT': [2500, 3000, 3500, 4000, 4500],
    # ... outros ativos
}
```

## 🎯 Critérios de Alerta

Para que um alerta seja disparado, a vela deve atender **todos** os critérios:

1. **Volume de Liquidação**: 3x maior que a média dos últimos 21 períodos (configurável) ✅ *Dados reais via WebSocket*
2. **Volume da Vela**: 2x maior que a média das últimas 20 velas (configurável)
3. **Pavio Significativo**: >60% do range total da vela (configurável)

### 📊 **Sobre os Dados de Liquidação**

**Atualmente**: O bot usa dados simulados de liquidação baseados no volume de trading e preço atual.

**Para dados reais**: Os dados de liquidação forçada da Binance estão disponíveis via:
- **WebSocket**: `wss://fstream.binance.com/ws/forceOrder@arr`
- **API REST**: Requer implementação específica (não disponível no ccxt básico)

Para implementação completa com dados reais, considere usar a biblioteca `binance-futures-connector` ou implementar WebSocket diretamente.

## ⚙️ Parâmetros Configuráveis

```python
LIQUIDATION_MULTIPLIER = 3.0           # Volume de liquidação X vezes a média histórica
LIQUIDATION_AVERAGE_PERIOD = 21        # Período para média de liquidação
VOLUME_MULTIPLIER = 2.0                # Multiplicador do volume médio da vela
WICK_RATIO_THRESHOLD = 0.6             # Threshold pavio (60%)
VOLUME_AVERAGE_PERIOD = 20             # Período para média de volume da vela
MONITORING_INTERVAL_SECONDS = 30       # Intervalo entre verificações
```

## ▶️ Como Executar

```bash
python divap_alert_bot.py
```

O bot irá:
1. ✅ **Conectar na Binance Futures** (dados públicos - sem chaves API!)
2. ✅ **Iniciar monitoramento contínuo** de 14 ativos
3. ✅ **Analisar padrões de rejeição** em 3 timeframes
4. ✅ **Exibir alertas no TERMINAL** quando critérios forem atendidos

**🎉 Nenhuma configuração adicional necessária!**

## 🧊 Sistema de Liquidações em Tempo Real

O bot agora usa **dados reais de liquidação forçada** coletados via WebSocket da Binance:

### ✅ **Como Funciona:**
- **WebSocket**: `wss://fstream.binance.com/ws/forceOrder@arr`
- **Tempo Real**: Liquidações detectadas instantaneamente
- **Histórico**: Mantém cache das últimas liquidações por ativo
- **Média Móvel**: Calcula médias históricas precisas

### 📊 **Dados Coletados:**
- Volume liquidado em USD
- Direção (BUY/SELL)
- Timestamp exato
- Preço de execução
- Quantidade liquidada

### 🎯 **Vantagens:**
- **Precisão**: Dados reais vs. simulação anterior
- **Atualização**: Médias recalculadas em tempo real
- **Confiabilidade**: Baseado em eventos reais de mercado

### 🧪 **Demo Interativo:**
```bash
python3 demo_liquidations.py
```
Veja liquidações acontecendo em tempo real!

## 📊 Exemplo de Alertas

### 🟡 Possível DIVAP
```
🟡 ALERTA DE POSSÍVEL DIVAP

Ativo: BTC/USDT
Timeframe: 5m
Direção: 📉 BEARISH
Preço: $45123.50

Métricas:
• Liquidação: $8,450,000 (3.2x média)
• Volume Ratio: 2.34x
• Pavio Ratio: 0.72

Zonas Próximas: $45000, $50000

⏳ Aguardando confirmação de engolfo na próxima vela...
```

### 🟢 DIVAP Confirmado
```
🟢 DIVAP CONFIRMADO - SINAL DE ENTRADA

Ativo: BTC/USDT
Timeframe: 5m
Direção: 📉 BEARISH
Preço: $44950.00

Confirmação: Engolfo da vela de rejeição anterior
Liquidação Anterior: $8,450,000

🚀 SINAL DE ENTRADA ATIVADO
```

## 🔍 Logs e Monitoramento

Os logs são salvos em `divap_alert_bot.log` e incluem:
- Conexões e erros da API
- Alertas enviados
- Estatísticas de monitoramento

## ⚠️ Avisos Importantes

1. **Backtesting**: Teste a estratégia em dados históricos antes de usar em produção
2. **Risk Management**: Sempre use stop-loss e gerencie seu risco
3. **Zonas de Liquidez**: Atualize regularmente as zonas baseado na análise técnica
4. **Rate Limits**: O bot respeita os limites da API da Binance
5. **Monitoramento**: Monitore os logs regularmente

## 🛠️ Estrutura do Código

- `DIVAPAlertBot`: Classe principal do bot
- `run_monitoring_cycle()`: Lógica principal de análise
- `check_rejection_and_volume()`: Verificação dos critérios
- `send_telegram_message()`: Envio de notificações
- Estado global para tracking de velas de rejeição

## 📈 Melhorias Futuras

- [ ] Interface web para configuração
- [ ] Backtesting histórico
- [ ] Análise de sentimento
- [ ] Integração com TradingView
- [ ] Alertas por email/SMS

---

**Disclaimer**: Este bot é para fins educacionais. Trading de criptomoedas envolve risco financeiro significativo. Use por sua conta e risco.
