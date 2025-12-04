#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DIVAP Backtester - Sistema de Backtesting para Estratégia DIVAP
Analisa dados históricos e gera estatísticas completas dos alertas
"""

import sys
import os
import json
import csv
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from collections import defaultdict, Counter
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# Adicionar diretório pai para importar o bot
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import ccxt
import requests

# ===============================
# CONFIGURAÇÕES DE BACKTESTING
# ===============================

# Configurações da Binance (dados públicos apenas)
EXCHANGE_ID = 'binance'
SANDBOX = False

# Período de backtesting
BACKTEST_START_DATE = '2024-01-01'  # Data inicial
BACKTEST_END_DATE = datetime.now().strftime('%Y-%m-%d')  # Até hoje

# Configurações de dados
MAX_CANDLES_PER_REQUEST = 1000  # Máximo que a API permite
DATA_CACHE_DAYS = 30  # Cache de dados em dias

# Configurações de backtest
COMMISSION_PER_TRADE = 0.001  # 0.1% por trade (Binance Futures)
SLIPPAGE = 0.0005  # 0.05% slippage

# ===============================
# IMPORTAR CONFIGURAÇÕES DO BOT PRINCIPAL
# ===============================

# Copiar configurações do bot principal (simulando import)
SYMBOLS = [
    'BTC/USDT', 'ETH/USDT', 'BNB/USDT', 'ADA/USDT', 'SOL/USDT',
    'DOT/USDT', 'AVAX/USDT', 'XRP/USDT', 'LINK/USDT', 'UNI/USDT',
    'LTC/USDT', 'LDO/USDT', 'AAVE/USDT', 'SUI/USDT'
]

TIMEFRAMES = ['5m', '15m', '1h']

LIQUIDITY_ZONES = {
    'BTC/USDT': [45000, 50000, 55000, 60000, 65000],
    'ETH/USDT': [2500, 3000, 3500, 4000, 4500],
    'BNB/USDT': [300, 400, 500, 600],
    'ADA/USDT': [0.5, 1.0, 1.5, 2.0],
    'SOL/USDT': [100, 150, 200, 250],
    'DOT/USDT': [20, 30, 40, 50],
    'AVAX/USDT': [30, 40, 50, 60],
    'XRP/USDT': [0.5, 0.75, 1.0, 1.25, 1.5],
    'LINK/USDT': [15, 20, 25, 30],
    'UNI/USDT': [10, 15, 20, 25],
    'LTC/USDT': [65, 80, 100, 120, 150],
    'LDO/USDT': [2.0, 3.0, 4.0, 5.0, 6.0],
    'AAVE/USDT': [80, 100, 120, 150, 180],
    'SUI/USDT': [0.8, 1.0, 1.2, 1.5, 2.0]
}

# Parâmetros de análise
LIQUIDATION_MULTIPLIER = 3.0
LIQUIDATION_AVERAGE_PERIOD = 21
VOLUME_MULTIPLIER = 2.0
WICK_RATIO_THRESHOLD = 0.6
VOLUME_AVERAGE_PERIOD = 20

class DIVAPBacktester:
    def __init__(self):
        self.exchange = None
        self.alerts_history = []
        self.data_cache = {}

        # Estatísticas
        self.stats = {
            'total_alerts': 0,
            'alerts_by_type': defaultdict(int),
            'alerts_by_symbol': defaultdict(int),
            'alerts_by_timeframe': defaultdict(int),
            'alerts_by_hour': defaultdict(int),
            'alerts_by_day': defaultdict(int),
            'performance_metrics': {}
        }

        self._setup_exchange()
        print("🎯 DIVAP Backtester inicializado!")

    def _setup_exchange(self):
        """Configura a conexão com a exchange"""
        try:
            self.exchange = ccxt.binance({
                'enableRateLimit': True,
                'options': {'defaultType': 'future'}
            })

            if SANDBOX:
                self.exchange.set_sandbox_mode(True)

            print(f"✅ Conectado à {EXCHANGE_ID}")
        except Exception as e:
            print(f"❌ Erro na conexão: {e}")
            sys.exit(1)

    def fetch_historical_data(self, symbol: str, timeframe: str, start_date: str, end_date: str) -> List:
        """
        Busca dados históricos completos para backtesting

        Args:
            symbol: Par de trading
            timeframe: Timeframe
            start_date: Data inicial (YYYY-MM-DD)
            end_date: Data final (YYYY-MM-DD)

        Returns:
            Lista de dados OHLCV
        """
        cache_key = f"{symbol}_{timeframe}_{start_date}_{end_date}"

        if cache_key in self.data_cache:
            return self.data_cache[cache_key]

        try:
            # Converter datas para timestamps
            start_ts = int(pd.Timestamp(start_date).timestamp() * 1000)
            end_ts = int(pd.Timestamp(end_date).timestamp() * 1000)

            all_data = []
            current_ts = start_ts

            print(f"📊 Baixando dados históricos: {symbol} {timeframe} ({start_date} até {end_date})")

            while current_ts < end_ts:
                try:
                    # Buscar dados em lotes
                    data = self.exchange.fetch_ohlcv(
                        symbol, timeframe, current_ts, MAX_CANDLES_PER_REQUEST
                    )

                    if not data:
                        break

                    all_data.extend(data)

                    # Atualizar timestamp para próxima busca
                    last_ts = data[-1][0]
                    current_ts = last_ts + 1  # +1ms para evitar duplicatas

                    print(f"  📈 Baixados {len(data)} candles... Total: {len(all_data)}")

                    # Pequena pausa para respeitar rate limits
                    import time
                    time.sleep(0.1)

                except Exception as e:
                    print(f"  ⚠️  Erro ao buscar lote: {e}")
                    break

            # Filtrar apenas dados dentro do período
            filtered_data = [
                candle for candle in all_data
                if start_ts <= candle[0] <= end_ts
            ]

            # Salvar no cache
            self.data_cache[cache_key] = filtered_data

            print(f"✅ Dados prontos: {len(filtered_data)} candles para {symbol} {timeframe}")

            return filtered_data

        except Exception as e:
            print(f"❌ Erro ao buscar dados históricos para {symbol} {timeframe}: {e}")
            return []

    def calculate_liquidation_average(self, symbol: str, current_liquidation: float) -> float:
        """Calcula média móvel do volume de liquidação (simplificada para backtest)"""
        # Para backtesting, usamos uma simulação baseada no volume de trading
        return current_liquidation * 0.8  # Simulação conservadora

    def calculate_volume_average(self, recent_volumes: List[float]) -> float:
        """Calcula média móvel do volume da vela"""
        if not recent_volumes:
            return 0
        return sum(recent_volumes) / len(recent_volumes)

    def check_rejection_and_volume(self, candle: List, symbol: str, timeframe: str,
                                 volume_history: List[float]) -> Tuple[bool, Dict]:
        """Verifica critérios de rejeição e volume (versão backtest)"""
        try:
            timestamp, open_price, high, low, close, volume = candle

            # Calcula range e pavios
            body_range = abs(close - open_price)
            total_range = high - low

            if total_range == 0:
                return False, {}

            # Pavios
            upper_wick = high - max(open_price, close)
            lower_wick = min(open_price, close) - low
            max_wick = max(upper_wick, lower_wick)
            wick_ratio = max_wick / total_range

            # Volume
            volume_average = self.calculate_volume_average(volume_history[-VOLUME_AVERAGE_PERIOD:])
            volume_ratio = volume / volume_average if volume_average > 0 else 1.0

            # Liquidação (simulada)
            liquidation_volume = volume * 100  # Simulação baseada no volume
            liquidation_average = self.calculate_liquidation_average(symbol, liquidation_volume)
            liquidation_ratio = liquidation_volume / liquidation_average if liquidation_average > 0 else 1.0

            # Critérios
            meets_liquidation = liquidation_ratio >= LIQUIDATION_MULTIPLIER
            meets_volume = volume_ratio >= VOLUME_MULTIPLIER
            meets_wick = wick_ratio >= WICK_RATIO_THRESHOLD

            meets_all_criteria = meets_liquidation and meets_volume and meets_wick

            analysis_data = {
                'wick_ratio': wick_ratio,
                'volume_ratio': volume_ratio,
                'liquidation_volume': liquidation_volume,
                'liquidation_average': liquidation_average,
                'liquidation_ratio': liquidation_ratio,
                'volume_average': volume_average,
                'meets_liquidation': meets_liquidation,
                'meets_volume': meets_volume,
                'meets_wick': meets_wick,
                'direction': 'bullish' if close > open_price else 'bearish'
            }

            return meets_all_criteria, analysis_data

        except Exception as e:
            print(f"Erro na análise: {e}")
            return False, {}

    def is_price_near_liquidity_zone(self, price: float, zones: List[float], tolerance_percent: float = 2.0) -> bool:
        """Verifica se preço está próximo de zona de liquidez"""
        for zone in zones:
            tolerance = zone * (tolerance_percent / 100)
            if abs(price - zone) <= tolerance:
                return True
        return False

    def check_engulfing_pattern(self, current_candle: List, previous_candle: List) -> bool:
        """Verifica padrão de engolfo"""
        try:
            _, _, curr_high, curr_low, curr_close, _ = current_candle
            _, _, prev_high, prev_low, prev_close, _ = previous_candle

            # Engolfo bullish: fecha acima do high da vela anterior
            prev_open = previous_candle[1]
            if prev_close < prev_open:  # Vela anterior bearish
                return curr_close > prev_high
            else:  # Vela anterior bullish
                return curr_close < prev_low

        except Exception as e:
            return False

    def run_backtest_for_symbol_timeframe(self, symbol: str, timeframe: str) -> List[Dict]:
        """Executa backtest para um símbolo e timeframe específico"""
        print(f"🔄 Executando backtest: {symbol} {timeframe}")

        # Buscar dados históricos
        data = self.fetch_historical_data(symbol, timeframe, BACKTEST_START_DATE, BACKTEST_END_DATE)

        if len(data) < 50:  # Mínimo necessário para análise
            print(f"⚠️  Dados insuficientes para {symbol} {timeframe}: {len(data)} candles")
            return []

        alerts = []
        volume_history = []
        last_rejection_state = {}

        # Processar cada vela
        for i, candle in enumerate(data):
            if i < 2:  # Pular primeiras velas
                volume_history.append(candle[5])
                continue

            current_candle = candle
            previous_candle = data[i-1]

            # Manter histórico de volume
            volume_history.append(current_candle[5])
            if len(volume_history) > VOLUME_AVERAGE_PERIOD * 2:
                volume_history.pop(0)

            # Verificar critérios de rejeição
            meets_criteria, analysis_data = self.check_rejection_and_volume(
                current_candle, symbol, timeframe, volume_history
            )

            if meets_criteria:
                timestamp = current_candle[0]
                current_price = current_candle[4]
                zones = LIQUIDITY_ZONES.get(symbol, [])

                # Verificar se está próximo de zona de liquidez
                near_liquidity_zone = self.is_price_near_liquidity_zone(current_price, zones)

                if near_liquidity_zone:
                    # POSSÍVEL DIVAP
                    alert = {
                        'timestamp': timestamp,
                        'datetime': datetime.fromtimestamp(timestamp / 1000),
                        'symbol': symbol,
                        'timeframe': timeframe,
                        'type': 'POSSIVEL_DIVAP',
                        'price': current_price,
                        'direction': analysis_data['direction'],
                        'analysis': analysis_data,
                        'zones': zones
                    }
                    alerts.append(alert)

                    # Salvar estado para possível confirmação
                    state_key = f"{symbol}_{timeframe}"
                    last_rejection_state[state_key] = {
                        'candle': current_candle,
                        'alert': alert
                    }
                else:
                    # MOVIMENTO FORA DA ZONA
                    alert = {
                        'timestamp': timestamp,
                        'datetime': datetime.fromtimestamp(timestamp / 1000),
                        'symbol': symbol,
                        'timeframe': timeframe,
                        'type': 'MOVIMENTO_FORA_ZONA',
                        'price': current_price,
                        'direction': analysis_data['direction'],
                        'analysis': analysis_data
                    }
                    alerts.append(alert)

            # Verificar engolfo para confirmação
            for state_key, state_data in last_rejection_state.items():
                if state_key == f"{symbol}_{timeframe}":
                    if self.check_engulfing_pattern(current_candle, state_data['candle']):
                        # DIVAP CONFIRMADO
                        alert = {
                            'timestamp': current_candle[0],
                            'datetime': datetime.fromtimestamp(current_candle[0] / 1000),
                            'symbol': symbol,
                            'timeframe': timeframe,
                            'type': 'DIVAP_CONFIRMADO',
                            'price': current_candle[4],
                            'direction': state_data['alert']['direction'],
                            'original_alert': state_data['alert']
                        }
                        alerts.append(alert)

                        # Remover estado após confirmação
                        del last_rejection_state[state_key]
                        break

        print(f"✅ Backtest concluído: {len(alerts)} alertas para {symbol} {timeframe}")
        return alerts

    def run_complete_backtest(self):
        """Executa backtest completo para todos os símbolos e timeframes"""
        print("🚀 Iniciando Backtest Completo DIVAP")
        print(f"📅 Período: {BACKTEST_START_DATE} até {BACKTEST_END_DATE}")
        print(f"📊 Símbolos: {len(SYMBOLS)} | Timeframes: {len(TIMEFRAMES)}")
        print(f"🎯 Total de combinações: {len(SYMBOLS) * len(TIMEFRAMES)}")
        print("="*60)

        all_alerts = []

        for symbol in SYMBOLS:
            for timeframe in TIMEFRAMES:
                try:
                    alerts = self.run_backtest_for_symbol_timeframe(symbol, timeframe)
                    all_alerts.extend(alerts)

                    # Atualizar estatísticas
                    for alert in alerts:
                        self.stats['total_alerts'] += 1
                        self.stats['alerts_by_type'][alert['type']] += 1
                        self.stats['alerts_by_symbol'][alert['symbol']] += 1
                        self.stats['alerts_by_timeframe'][alert['timeframe']] += 1
                        self.stats['alerts_by_hour'][alert['datetime'].hour] += 1
                        self.stats['alerts_by_day'][alert['datetime'].weekday()] += 1

                except Exception as e:
                    print(f"❌ Erro no backtest {symbol} {timeframe}: {e}")
                    continue

        self.alerts_history = all_alerts
        print("\n✅ Backtest completo finalizado!")
        print(f"📈 Total de alertas gerados: {len(all_alerts)}")

        return all_alerts

    def generate_statistics(self):
        """Gera estatísticas detalhadas"""
        print("📊 Gerando estatísticas...")

        # Estatísticas básicas
        stats = {
            'periodo_backtest': f"{BACKTEST_START_DATE} até {BACKTEST_END_DATE}",
            'total_alerts': self.stats['total_alerts'],
            'alerts_por_tipo': dict(self.stats['alerts_by_type']),
            'alerts_por_simbolo': dict(self.stats['alerts_by_symbol']),
            'alerts_por_timeframe': dict(self.stats['alerts_by_timeframe']),
            'media_alerts_por_dia': self.stats['total_alerts'] / max(1, (pd.Timestamp(BACKTEST_END_DATE) - pd.Timestamp(BACKTEST_START_DATE)).days),
            'hora_mais_ativa': max(self.stats['alerts_by_hour'].items(), key=lambda x: x[1])[0] if self.stats['alerts_by_hour'] else None,
            'dia_mais_ativo': max(self.stats['alerts_by_day'].items(), key=lambda x: x[1])[0] if self.stats['alerts_by_day'] else None
        }

        # Salvar estatísticas
        with open('backtesting/results/estatisticas_gerais.json', 'w', encoding='utf-8') as f:
            json.dump(stats, f, indent=2, ensure_ascii=False, default=str)

        print("✅ Estatísticas salvas!")

        return stats

    def export_to_csv(self):
        """Exporta dados para CSV"""
        print("📄 Exportando dados para CSV...")

        # Converter alertas para DataFrame
        df_alerts = pd.DataFrame(self.alerts_history)

        # Expandir dados de análise
        if 'analysis' in df_alerts.columns:
            analysis_df = pd.json_normalize(df_alerts['analysis'])
            df_alerts = pd.concat([df_alerts.drop('analysis', axis=1), analysis_df], axis=1)

        # Salvar CSV principal
        df_alerts.to_csv('backtesting/results/alerts_completos.csv', index=False, encoding='utf-8')

        # CSV por tipo de alerta
        for alert_type in df_alerts['type'].unique():
            df_type = df_alerts[df_alerts['type'] == alert_type]
            df_type.to_csv(f'backtesting/results/alerts_{alert_type.lower()}.csv', index=False, encoding='utf-8')

        print("✅ Dados exportados para CSV!")

    def generate_plots(self):
        """Gera gráficos e visualizações"""
        print("📈 Gerando gráficos...")

        if not self.alerts_history:
            print("⚠️  Nenhum alerta para gerar gráficos")
            return

        df = pd.DataFrame(self.alerts_history)

        # 1. Alertas por tipo
        plt.figure(figsize=(10, 6))
        df['type'].value_counts().plot(kind='bar', color='skyblue')
        plt.title('Alertas por Tipo')
        plt.xlabel('Tipo de Alerta')
        plt.ylabel('Quantidade')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('backtesting/plots/alerts_por_tipo.png', dpi=300, bbox_inches='tight')
        plt.close()

        # 2. Alertas por símbolo
        plt.figure(figsize=(12, 6))
        df['symbol'].value_counts().plot(kind='bar', color='lightgreen')
        plt.title('Alertas por Símbolo')
        plt.xlabel('Símbolo')
        plt.ylabel('Quantidade')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('backtesting/plots/alerts_por_simbolo.png', dpi=300, bbox_inches='tight')
        plt.close()

        # 3. Alertas por timeframe
        plt.figure(figsize=(8, 6))
        df['timeframe'].value_counts().plot(kind='pie', autopct='%1.1f%%', colors=['gold', 'lightcoral', 'lightskyblue'])
        plt.title('Distribuição por Timeframe')
        plt.tight_layout()
        plt.savefig('backtesting/plots/distribuicao_timeframe.png', dpi=300, bbox_inches='tight')
        plt.close()

        # 4. Alertas por hora do dia
        plt.figure(figsize=(10, 6))
        hourly_alerts = df.groupby(df['datetime'].dt.hour).size()
        hourly_alerts.plot(kind='line', marker='o', color='orange')
        plt.title('Alertas por Hora do Dia')
        plt.xlabel('Hora')
        plt.ylabel('Quantidade de Alertas')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig('backtesting/plots/alerts_por_hora.png', dpi=300, bbox_inches='tight')
        plt.close()

        # 5. Heatmap símbolo vs timeframe
        pivot_table = pd.crosstab(df['symbol'], df['timeframe'])
        plt.figure(figsize=(10, 8))
        sns.heatmap(pivot_table, annot=True, fmt='d', cmap='YlOrRd')
        plt.title('Heatmap: Alertas por Símbolo e Timeframe')
        plt.tight_layout()
        plt.savefig('backtesting/plots/heatmap_simbolo_timeframe.png', dpi=300, bbox_inches='tight')
        plt.close()

        print("✅ Gráficos gerados!")

    def generate_report(self):
        """Gera relatório completo em markdown"""
        print("📝 Gerando relatório final...")

        stats = self.generate_statistics()

        report = f"""
# 📊 Relatório de Backtesting DIVAP

**Período:** {stats['periodo_backtest']}
**Data de Geração:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 📈 Estatísticas Gerais

- **Total de Alertas:** {stats['total_alerts']:,}
- **Média de Alertas por Dia:** {stats['media_alerts_por_dia']:.1f}
- **Hora Mais Ativa:** {stats.get('hora_mais_ativa', 'N/A')}h
- **Dia Mais Ativo:** {['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom'][stats.get('dia_mais_ativo', 0)] if stats.get('dia_mais_ativo') is not None else 'N/A'}

## 🎯 Alertas por Tipo

{chr(10).join([f"- **{tipo}:** {quantidade:,} alertas" for tipo, quantidade in stats['alerts_por_tipo'].items()])}

## 📊 Alertas por Símbolo

{chr(10).join([f"- **{simbolo}:** {quantidade:,} alertas" for simbolo, quantidade in sorted(stats['alerts_por_simbolo'].items(), key=lambda x: x[1], reverse=True)])}

## ⏱️ Alertas por Timeframe

{chr(10).join([f"- **{timeframe}:** {quantidade:,} alertas" for timeframe, quantidade in stats['alerts_por_timeframe'].items()])}

## 📁 Arquivos Gerados

### Dados
- `results/alerts_completos.csv` - Todos os alertas
- `results/estatisticas_gerais.json` - Estatísticas completas

### Gráficos
- `plots/alerts_por_tipo.png`
- `plots/alerts_por_simbolo.png`
- `plots/distribuicao_timeframe.png`
- `plots/alerts_por_hora.png`
- `plots/heatmap_simbolo_timeframe.png`

## 🎲 Observações

- Dados históricos limitados à disponibilidade da API
- Liquidação simulada baseada no volume de trading
- Resultados passados não garantem performance futura

---
*Relatório gerado automaticamente pelo DIVAP Backtester*
"""

        with open('backtesting/results/relatorio_backtest.md', 'w', encoding='utf-8') as f:
            f.write(report)

        print("✅ Relatório gerado!")

    def run_full_backtest(self):
        """Executa backtest completo com todas as etapas"""
        start_time = datetime.now()
        print("🚀 Iniciando Backtest Completo DIVAP")
        print(f"⏰ Início: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)

        # Executar backtest
        alerts = self.run_complete_backtest()

        # Gerar análises
        if alerts:
            self.export_to_csv()
            self.generate_plots()
            self.generate_report()
        else:
            print("⚠️  Nenhum alerta gerado - verifique configurações")

        end_time = datetime.now()
        duration = end_time - start_time

        print("="*60)
        print("✅ BACKTEST FINALIZADO!")
        print(f"⏰ Fim: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"⏱️  Duração: {duration}")
        print(f"📊 Alertas gerados: {len(alerts)}")
        print("="*60)


def main():
    """Função principal"""
    backtester = DIVAPBacktester()
    backtester.run_full_backtest()


if __name__ == "__main__":
    main()
