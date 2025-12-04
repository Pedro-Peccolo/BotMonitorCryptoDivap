# 📊 DIVAP Backtester

Sistema completo de backtesting para a estratégia DIVAP. Analisa dados históricos e gera estatísticas detalhadas dos alertas que seriam disparados.

## 🎯 Funcionalidades

- **📈 Análise Histórica Completa**: Dados desde janeiro de 2024
- **📊 Estatísticas Detalhadas**: Alertas por ativo, timeframe, tipo, hora, dia
- **📉 Gráficos Interativos**: Visualizações em matplotlib e plotly
- **📄 Relatórios Completos**: Markdown com todas as métricas
- **💾 Dados Estruturados**: CSV e JSON para análise posterior

## 🚀 Como Usar

### Opção 1: Executar Tudo Automaticamente
```bash
cd backtesting/
python3 run_backtest.py
```

### Opção 2: Executar Passo a Passo
```bash
cd backtesting/

# 1. Instalar dependências
pip install -r requirements_backtesting.txt

# 2. Executar backtest
python3 divap_backtester.py
```

## 📁 Estrutura de Arquivos

```
backtesting/
├── data/              # Cache de dados históricos
├── results/           # Resultados do backtesting
│   ├── alerts_completos.csv
│   ├── alerts_possivel_divap.csv
│   ├── alerts_divap_confirmado.csv
│   ├── alerts_movimento_fora_zona.csv
│   ├── estatisticas_gerais.json
│   └── relatorio_backtest.md
├── plots/             # Gráficos gerados
│   ├── alerts_por_tipo.png
│   ├── alerts_por_simbolo.png
│   ├── distribuicao_timeframe.png
│   ├── alerts_por_hora.png
│   └── heatmap_simbolo_timeframe.png
├── divap_backtester.py    # Script principal
├── run_backtest.py        # Runner automático
├── requirements_backtesting.txt
└── README.md
```

## ⚙️ Configurações

### Período de Análise
```python
BACKTEST_START_DATE = '2024-01-01'  # Data inicial
BACKTEST_END_DATE = datetime.now().strftime('%Y-%m-%d')  # Até hoje
```

### Parâmetros da Estratégia
Os mesmos parâmetros do bot principal são usados:
- `LIQUIDATION_MULTIPLIER = 3.0`
- `VOLUME_MULTIPLIER = 2.0`
- `WICK_RATIO_THRESHOLD = 0.6`

## 📊 Métricas Geradas

### Estatísticas Gerais
- Total de alertas
- Média de alertas por dia
- Hora mais ativa
- Dia mais ativo da semana

### Distribuições
- **Por Tipo**: POSSIVEL_DIVAP, DIVAP_CONFIRMADO, MOVIMENTO_FORA_ZONA
- **Por Símbolo**: Quantidade de alertas por ativo
- **Por Timeframe**: 5m, 15m, 1h
- **Por Hora**: Distribuição horária
- **Por Dia**: Distribuição semanal

## 📈 Gráficos Disponíveis

1. **Barras por Tipo**: Quantidade de cada tipo de alerta
2. **Barras por Símbolo**: Alertas por ativo (top ativos)
3. **Pizza por Timeframe**: Distribuição percentual
4. **Linha por Hora**: Padrões horários de atividade
5. **Heatmap**: Símbolo vs Timeframe (intensidade)

## 💾 Formatos de Saída

### CSV
- `alerts_completos.csv`: Todos os alertas com dados completos
- Arquivos separados por tipo de alerta

### JSON
- `estatisticas_gerais.json`: Estatísticas agregadas

### Markdown
- `relatorio_backtest.md`: Relatório executivo completo

## 🎲 Limitações

- **Dados Históricos**: Limitados à disponibilidade da API Binance
- **Liquidação**: Dados simulados (não reais da API)
- **Performance**: Análise passada não garante resultados futuros
- **Rate Limits**: Respeita limites da API para evitar bans

## 🔧 Personalização

### Modificar Período
```python
BACKTEST_START_DATE = '2023-01-01'  # Análise mais longa
BACKTEST_END_DATE = '2024-06-30'    # Período específico
```

### Adicionar Símbolos
```python
SYMBOLS = [
    'BTC/USDT', 'ETH/USDT',  # Existentes
    'DOGE/USDT', 'SHIB/USDT'  # Novos
]
```

### Modificar Critérios
```python
LIQUIDATION_MULTIPLIER = 2.5  # Menos rigoroso
WICK_RATIO_THRESHOLD = 0.5    # Pavio menor
```

## 📋 Pré-requisitos

- Python 3.7+
- Conexão com internet estável
- Espaço em disco (~500MB para dados + gráficos)

## ⚡ Performance

- **14 símbolos × 3 timeframes = 42 combinações**
- **Dados de 2024**: ~150.000 candles por combinação
- **Tempo estimado**: 30-60 minutos (dependendo da conexão)
- **CPU/Memória**: Uso moderado

## 🐛 Troubleshooting

### Erro de Rate Limit
- Aumente intervalos entre requests
- Reduza período de análise

### Dados Insuficientes
- Verifique se o símbolo existe na Binance Futures
- Confirme período disponível

### Erro de Memória
- Reduza período de análise
- Processe menos símbolos simultaneamente

## 📞 Suporte

Para dúvidas sobre o backtesting:
1. Verifique os logs em `divap_backtester.py`
2. Consulte `relatorio_backtest.md` gerado
3. Analise dados em `results/` e gráficos em `plots/`

---

**🎯 Backtesting é fundamental para validar estratégias antes do uso em produção!**
