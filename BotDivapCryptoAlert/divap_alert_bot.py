#!/usr/bin/env python3
"""
Bot de Alerta DIVAP (Divergence/Liquidation Area Price Action)
Monitora ativos de criptomoedas em múltiplos timeframes e identifica
possíveis áreas de liquidez baseadas em volume de liquidação e rejeição de preço.
"""

import ccxt
import requests
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json
import os
from liquidation_tracker import get_global_tracker, start_liquidation_tracking

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('divap_alert_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ===============================
# CONFIGURAÇÕES - PERSONALIZE AQUI
# ===============================

# Configurações da Binance
# BINANCE_API_KEY = "SUA_API_KEY_AQUI"  # Não necessário para dados públicos
# BINANCE_API_SECRET = "SUA_API_SECRET_AQUI"  # Não necessário para dados públicos

# Configurações do Telegram (comentadas por enquanto)
# TELEGRAM_TOKEN = "SEU_TELEGRAM_TOKEN_AQUI"
# TELEGRAM_CHAT_ID = "SEU_CHAT_ID_AQUI"

# Lista de ativos para monitorar (Binance Futures)
SYMBOLS = [
    'BTC/USDT', 'ETH/USDT', 'BNB/USDT', 'ADA/USDT', 'SOL/USDT',
    'DOT/USDT', 'AVAX/USDT', 'XRP/USDT', 'LINK/USDT', 'UNI/USDT',
    'LTC/USDT', 'LDO/USDT', 'AAVE/USDT', 'SUI/USDT'
]

# Timeframes para monitorar
TIMEFRAMES = ['5m', '15m', '1h']

# Parâmetros de alerta
LIQUIDATION_MULTIPLIER = 3.0  # Volume de liquidação deve ser X vezes a média histórica
LIQUIDATION_AVERAGE_PERIOD = 21  # Período para calcular média de liquidação
VOLUME_MULTIPLIER = 2.0  # Multiplicador do volume médio da vela
WICK_RATIO_THRESHOLD = 0.6  # Ratio mínimo do pavio (60% do range)
VOLUME_AVERAGE_PERIOD = 20  # Período para calcular média de volume da vela

# Modo de teste - desativado
TEST_MODE = False  # Modo teste desativado
TEST_ENGULFING_ONLY = False  # Apenas engolfo desativado

# Parâmetros do alerta de LIQUIDAÇÃO
LIQUIDATION_ALERT_MULTIPLIER = 5.0  # Volume deve ser 5x maior que a média
LIQUIDATION_ALERT_PERIODS = 7  # Média dos últimos 7 períodos
LIQUIDATION_ALERT_ENABLED = True  # Ativar alerta de liquidação

# Zonas de liquidez por ativo (níveis de preço importantes)
# Essas zonas devem ser atualizadas manualmente baseado na análise técnica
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

# Configurações de monitoramento
MONITORING_INTERVAL_SECONDS = 30  # Intervalo entre ciclos de monitoramento
MAX_RETRIES = 3  # Máximo de tentativas para requisições

# ===============================
# FIM DAS CONFIGURAÇÕES
# ===============================

class DIVAPAlertBot:
    def __init__(self):
        # Inicializar exchange (apenas para dados públicos - sem autenticação)
        self.exchange = ccxt.binance({
            'enableRateLimit': True,
            'options': {
                'defaultType': 'future',
                'adjustForTimeDifference': True
            }
        })

        # Estado global para armazenar última vela de rejeição
        # Estrutura: {symbol: {timeframe: {'candle': data, 'timestamp': ts}}}
        self.last_rejection_state = {}

        # Cache para médias de volume da vela
        self.volume_cache = {}

        # Inicializar tracker de liquidações em tempo real
        self.liquidation_tracker = get_global_tracker()
        self.liquidation_tracker.symbols = [s.lower().replace('/', '').replace('usdt', 'usdt') for s in SYMBOLS]

        logger.info("Bot DIVAP inicializado com tracker de liquidações em tempo real")

    def calculate_next_5m_candle_close(self) -> datetime:
        """
        Calcula quando fecha o próximo candle de 5 minutos

        Returns:
            datetime: Momento do fechamento do próximo candle de 5m
        """
        now = datetime.now()

        # Calcula próximo múltiplo de 5 minutos
        current_minute = now.minute
        current_second = now.second
        current_microsecond = now.microsecond

        # Próximo candle fecha no múltiplo de 5 minutos
        next_candle_minute = ((current_minute // 5) + 1) * 5

        # Se passar de 60 minutos, vai para próxima hora
        if next_candle_minute >= 60:
            next_candle = now.replace(
                hour=now.hour + 1,
                minute=0,
                second=0,
                microsecond=0
            )
        else:
            next_candle = now.replace(
                minute=next_candle_minute,
                second=0,
                microsecond=0
            )

        return next_candle

    def send_telegram_message(self, message: str) -> bool:
        """
        Exibe mensagem no console (Telegram desabilitado temporariamente)

        Args:
            message: Mensagem a ser exibida

        Returns:
            bool: Sempre True para compatibilidade
        """
        try:
            # Remove tags HTML para exibição no console
            clean_message = message.replace('<b>', '').replace('</b>', '').replace('<i>', '').replace('</i>', '')
            print("\n" + "="*80)
            print(clean_message)
            print("="*80 + "\n")

            logger.info(f"Alerta exibido no console: {message[:50]}...")
            return True

        except Exception as e:
            logger.error(f"Erro ao exibir mensagem: {str(e)}")
            return False

    def fetch_liquidation_volume(self, symbol: str, start_time_ms: int) -> float:
        """
        Busca volume de liquidação forçada para um período específico

        Usa dados reais do WebSocket tracker quando disponível,
        caso contrário retorna valor mínimo para não quebrar a lógica.

        Args:
            symbol: Par de trading (ex: 'BTC/USDT')
            start_time_ms: Timestamp inicial em milissegundos

        Returns:
            float: Volume total de liquidação em USD
        """
        try:
            # Usar dados reais do tracker de liquidações
            if self.liquidation_tracker and self.liquidation_tracker.is_running:
                # Buscar volume das últimas 5 minutos (janela da vela atual)
                volume = self.liquidation_tracker.get_liquidation_volume(symbol, time_window_minutes=5)

                if volume > 0:
                    logger.debug(f"💰 Liquidação real: {symbol} = ${volume:,.0f}")
                    return volume

            # Fallback: se não há dados reais, usar simulação mínima
            logger.debug(f"📊 Usando simulação mínima para {symbol} (tracker não conectado)")
            return 10000.0  # Valor mínimo para não afetar a lógica

        except Exception as e:
            logger.error(f"Erro ao buscar liquidação para {symbol}: {str(e)}")
            return 10000.0  # Valor seguro mínimo

    def fetch_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> Optional[List]:
        """
        Busca dados históricos OHLCV

        Args:
            symbol: Par de trading
            timeframe: Timeframe (ex: '5m', '1h')
            limit: Número de velas para buscar

        Returns:
            List: Lista de velas OHLCV ou None se erro
        """
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
            return ohlcv
        except Exception as e:
            logger.error(f"Erro ao buscar dados históricos para {symbol} {timeframe}: {str(e)}")
            return None

    def calculate_liquidation_average(self, symbol: str, current_liquidation: float) -> float:
        """
        Calcula média móvel do volume de liquidação usando dados reais do tracker

        Args:
            symbol: Par de trading
            current_liquidation: Volume de liquidação atual (usado como fallback)

        Returns:
            float: Média móvel do volume de liquidação
        """
        try:
            # Usar dados reais do tracker se disponível
            if self.liquidation_tracker and self.liquidation_tracker.is_running:
                average = self.liquidation_tracker.get_liquidation_average(
                    symbol, periods=LIQUIDATION_AVERAGE_PERIOD, time_window_minutes=5
                )
                if average > 0:
                    return average

            # Fallback: simulação baseada no volume atual
            return current_liquidation * 0.8  # 80% do valor atual como referência

        except Exception as e:
            logger.error(f"Erro ao calcular média de liquidação para {symbol}: {e}")
            return current_liquidation * 0.8  # Fallback seguro

    def check_liquidation_alert(self, symbol: str):
        """
        Verifica se deve disparar alerta de LIQUIDAÇÃO
        Critério único: volume atual 5x maior que média dos últimos 7 períodos
        """
        if not self.liquidation_tracker or not self.liquidation_tracker.is_running:
            return

        try:
            # Obter volume das últimas 5 minutos (janela atual)
            current_volume = self.liquidation_tracker.get_liquidation_volume(
                symbol, time_window_minutes=5
            )

            if current_volume <= 0:
                return

            # Obter média dos últimos 7 períodos (7 × 5 minutos = 35 minutos)
            average_volume = self.liquidation_tracker.get_liquidation_average(
                symbol, periods=LIQUIDATION_ALERT_PERIODS, time_window_minutes=5
            )

            if average_volume <= 0:
                return

            # Verificar se volume atual é 5x maior que a média
            volume_ratio = current_volume / average_volume

            if volume_ratio >= LIQUIDATION_ALERT_MULTIPLIER:
                # Disparar alerta de liquidação
                message = self._format_liquidation_alert(symbol, current_volume, average_volume, volume_ratio)
                self.send_telegram_message(message)

                logger.info(f"🚨 Alerta LIQUIDAÇÃO: {symbol} = ${current_volume:,.0f} ({volume_ratio:.1f}x média)")

        except Exception as e:
            logger.error(f"Erro na verificação de alerta de liquidação para {symbol}: {str(e)}")

    def calculate_volume_average(self, symbol: str, timeframe: str, current_volume: float) -> float:
        """
        Calcula a média móvel do volume

        Args:
            symbol: Par de trading
            timeframe: Timeframe
            current_volume: Volume atual para cache

        Returns:
            float: Média móvel do volume
        """
        cache_key = f"{symbol}_{timeframe}"

        if cache_key not in self.volume_cache:
            self.volume_cache[cache_key] = []

        # Adiciona volume atual ao cache
        self.volume_cache[cache_key].append(current_volume)

        # Mantém apenas os últimos VOLUME_AVERAGE_PERIOD volumes
        if len(self.volume_cache[cache_key]) > VOLUME_AVERAGE_PERIOD:
            self.volume_cache[cache_key].pop(0)

        # Calcula média
        if len(self.volume_cache[cache_key]) >= VOLUME_AVERAGE_PERIOD:
            return sum(self.volume_cache[cache_key]) / len(self.volume_cache[cache_key])
        else:
            # Se não temos dados suficientes, retorna o volume atual como referência
            return current_volume

    def check_rejection_and_volume(self, candle: List, symbol: str, timeframe: str) -> Tuple[bool, Dict]:
        """
        Verifica se a vela atende aos critérios de rejeição e volume

        Args:
            candle: Dados OHLCV da vela [timestamp, open, high, low, close, volume]
            symbol: Par de trading
            timeframe: Timeframe

        Returns:
            Tuple[bool, Dict]: (atende_critérios, dados_da_análise)
        """
        try:
            timestamp, open_price, high, low, close, volume = candle

            # Calcula range e pavios
            body_range = abs(close - open_price)
            total_range = high - low

            if total_range == 0:
                return False, {}

            # Calcula pavios superior e inferior
            upper_wick = high - max(open_price, close)
            lower_wick = min(open_price, close) - low

            # Pavio significativo (maior pavio)
            max_wick = max(upper_wick, lower_wick)
            wick_ratio = max_wick / total_range

            # Verifica volume médio
            volume_average = self.calculate_volume_average(symbol, timeframe, volume)
            volume_ratio = volume / volume_average if volume_average > 0 else 1.0

            # Busca volume de liquidação
            liquidation_volume = self.fetch_liquidation_volume(symbol, timestamp)

            # Calcula média histórica de liquidação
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
            logger.error(f"Erro na análise da vela: {str(e)}")
            return False, {}

    def is_price_near_liquidity_zone(self, price: float, zones: List[float], tolerance_percent: float = 2.0) -> bool:
        """
        Verifica se o preço está próximo de uma zona de liquidez

        Args:
            price: Preço atual
            zones: Lista de zonas de liquidez
            tolerance_percent: Tolerância percentual

        Returns:
            bool: True se está próximo de uma zona
        """
        for zone in zones:
            tolerance = zone * (tolerance_percent / 100)
            if abs(price - zone) <= tolerance:
                return True
        return False

    def check_engulfing_pattern(self, current_candle: List, previous_candle: List) -> bool:
        """
        Verifica se a vela atual engolfa a vela anterior

        Args:
            current_candle: Vela atual [ts, o, h, l, c, v]
            previous_candle: Vela anterior (rejeição)

        Returns:
            bool: True se há engolfo
        """
        try:
            _, _, curr_high, curr_low, curr_close, _ = current_candle
            _, _, prev_high, prev_low, prev_close, _ = previous_candle

            # Engolfo bullish: fecha acima do high da vela anterior
            # Engolfo bearish: fecha abaixo do low da vela anterior
            if prev_close > previous_candle[1]:  # Vela anterior bullish (rejeição de baixa)
                return curr_close > prev_high
            else:  # Vela anterior bearish (rejeição de alta)
                return curr_close < prev_low

        except Exception as e:
            logger.error(f"Erro na verificação de engolfo: {str(e)}")
            return False

    def run_monitoring_cycle(self, symbol: str, timeframe: str, zones: List[float]):
        """
        Executa um ciclo de monitoramento para um par e timeframe específico

        Args:
            symbol: Par de trading
            timeframe: Timeframe
            zones: Zonas de liquidez para o ativo
        """
        try:
            # Busca dados históricos (últimas 2 velas para análise)
            ohlcv_data = self.fetch_historical_data(symbol, timeframe, limit=2)

            if not ohlcv_data or len(ohlcv_data) < 2:
                return

            # Vela mais recente (já fechada)
            current_candle = ohlcv_data[-1]
            previous_candle = ohlcv_data[-2]


            # Verifica se a vela atual atende aos critérios normais
            meets_criteria, analysis_data = self.check_rejection_and_volume(
                current_candle, symbol, timeframe
            )

            if not meets_criteria:
                return

            # Estado da última vela de rejeição
            state_key = f"{symbol}_{timeframe}"
            current_price = current_candle[4]  # close price

            # Verifica se está próximo de zona de liquidez
            near_liquidity_zone = self.is_price_near_liquidity_zone(current_price, zones)

            # ALERTA DE POSSÍVEL DIVAP
            if near_liquidity_zone:
                # Salva estado para verificação de engolfo na próxima vela
                self.last_rejection_state[state_key] = {
                    'candle': current_candle,
                    'analysis': analysis_data,
                    'timestamp': current_candle[0]
                }

                message = self._format_possible_divap_message(
                    symbol, timeframe, current_candle, analysis_data, zones
                )
                self.send_telegram_message(message)

            # ALERTA DE DIVAP FRACO
            else:
                message = self._format_movement_message(
                    symbol, timeframe, current_candle, analysis_data
                )
                self.send_telegram_message(message)

            # Verifica se há engolfo da vela anterior (DIVAP CONFIRMADO)
            if state_key in self.last_rejection_state:
                rejection_data = self.last_rejection_state[state_key]

                # Verifica se passou tempo suficiente para uma nova vela
                time_diff = current_candle[0] - rejection_data['timestamp']
                expected_interval = self._timeframe_to_ms(timeframe)

                if time_diff >= expected_interval:
                    if self.check_engulfing_pattern(current_candle, rejection_data['candle']):
                        message = self._format_confirmed_divap_message(
                            symbol, timeframe, current_candle, rejection_data['analysis']
                        )
                        self.send_telegram_message(message)

                        # Remove o estado após confirmação
                        del self.last_rejection_state[state_key]

        except Exception as e:
            logger.error(f"Erro no ciclo de monitoramento {symbol} {timeframe}: {str(e)}")

    def _timeframe_to_ms(self, timeframe: str) -> int:
        """Converte timeframe para milissegundos"""
        multipliers = {'m': 60 * 1000, 'h': 60 * 60 * 1000, 'd': 24 * 60 * 60 * 1000}
        if timeframe[-1] in multipliers:
            return int(timeframe[:-1]) * multipliers[timeframe[-1]]
        return 60 * 1000  # padrão 1 minuto

    def _format_liquidation_alert(self, symbol: str, current_volume: float,
                                 average_volume: float, volume_ratio: float) -> str:
        """Formata mensagem de alerta de LIQUIDAÇÃO"""
        message = f"""
💥 <b>ALERTA DE LIQUIDAÇÃO FORÇADA</b>

<b>Ativo:</b> {symbol}
<b>Volume Atual (5min):</b> ${current_volume:,.0f}
<b>Média Histórica (7 períodos):</b> ${average_volume:,.0f}
<b>Ratio:</b> {volume_ratio:.1f}x

<i>🚨 Volume de liquidação 5x acima da média!</i>
        """.strip()

        return message

    def _format_possible_divap_message(self, symbol: str, timeframe: str,
                                     candle: List, analysis: Dict, zones: List[float]) -> str:
        """Formata mensagem de possível DIVAP"""
        timestamp, open_price, high, low, close = candle

        direction = "📈 BULLISH" if analysis['direction'] == 'bullish' else "📉 BEARISH"

        message = f"""
🟡 <b>ALERTA DE POSSÍVEL DIVAP</b>

<b>Ativo:</b> {symbol}
<b>Timeframe:</b> {timeframe}
<b>Direção:</b> {direction}
<b>Preço:</b> ${close:.2f}

<b>Métricas:</b>
• Liquidação: ${analysis['liquidation_volume']:,.0f} ({analysis['liquidation_ratio']:.1f}x média)
• Volume Ratio: {analysis['volume_ratio']:.2f}x
• Pavio Ratio: {analysis['wick_ratio']:.2f}

<b>Zonas Próximas:</b> {', '.join([f'${z:.0f}' for z in zones])}

⏳ <i>Aguardando confirmação de engolfo na próxima vela...</i>
        """.strip()

        return message

    def _format_confirmed_divap_message(self, symbol: str, timeframe: str,
                                      candle: List, prev_analysis: Dict) -> str:
        """Formata mensagem de DIVAP confirmado"""
        timestamp, open_price, high, low, close = candle

        direction = "📈 BULLISH" if prev_analysis['direction'] == 'bullish' else "📉 BEARISH"

        message = f"""
🟢 <b>DIVAP CONFIRMADO - SINAL DE ENTRADA</b>

<b>Ativo:</b> {symbol}
<b>Timeframe:</b> {timeframe}
<b>Direção:</b> {direction}
<b>Preço:</b> ${close:.2f}

<b>Confirmação:</b> Engolfo da vela de rejeição anterior
<b>Liquidação Anterior:</b> ${prev_analysis['liquidation_volume']:,.0f}

🚀 <b>SINAL DE ENTRADA ATIVADO</b>
        """.strip()

        return message

    def _format_movement_message(self, symbol: str, timeframe: str,
                               candle: List, analysis: Dict) -> str:
        """Formata mensagem de movimento fora da zona"""
        timestamp, open_price, high, low, close = candle

        direction = "📈 BULLISH" if analysis['direction'] == 'bullish' else "📉 BEARISH"

        message = f"""
🔵 <b>ALERTA DE DIVAP FRACO</b>

<b>Ativo:</b> {symbol}
<b>Timeframe:</b> {timeframe}
<b>Direção:</b> {direction}
<b>Preço:</b> ${close:.2f}

<b>Métricas:</b>
• Liquidação: ${analysis['liquidation_volume']:,.0f} ({analysis['liquidation_ratio']:.1f}x média)
• Volume Ratio: {analysis['volume_ratio']:.2f}x
• Pavio Ratio: {analysis['wick_ratio']:.2f}

<i>DIVAP com força reduzida - critérios atendidos mas fora da zona ideal</i>
        """.strip()

        return message

    def run(self):
        """Loop principal do bot"""
        logger.info("Iniciando monitoramento DIVAP...")

        # Teste inicial de conexão
        try:
            self.exchange.load_markets()
            logger.info("Conexão com Binance estabelecida")
        except Exception as e:
            logger.error(f"Erro na conexão com Binance: {str(e)}")
            return

        # Iniciar tracker de liquidações
        logger.info("🧊 Iniciando rastreamento de liquidações em tempo real...")
        self.liquidation_tracker.start()

        # Aguardar um pouco para o tracker conectar
        time.sleep(3)

        # Teste inicial (console apenas)
        test_message = "🤖 Bot DIVAP iniciado com sucesso!\n\nMonitorando: " + ", ".join(SYMBOLS[:5]) + "..."
        if not self.send_telegram_message(test_message):
            logger.error("Erro no teste inicial")
            return

        cycle_count = 0
        liquidation_check_count = 0

        # Loop otimizado: sincronizado com fechamento de candles de 5m
        while True:
            try:
                cycle_count += 1
                logger.info(f"Iniciando ciclo {cycle_count} (sincronizado com candle 5m)")

                # === VERIFICAÇÕES COMPLETAS DE DIVAP (apenas no fechamento de candle) ===
                # Itera sobre todos os símbolos e timeframes
                for symbol in SYMBOLS:
                    for timeframe in TIMEFRAMES:
                        try:
                            zones = LIQUIDITY_ZONES.get(symbol, [])
                            self.run_monitoring_cycle(symbol, timeframe, zones)

                            # Pequena pausa entre requests para evitar rate limits
                            time.sleep(0.1)

                        except Exception as e:
                            logger.error(f"Erro no ciclo DIVAP {symbol} {timeframe}: {str(e)}")
                            continue

                logger.info(f"Ciclo DIVAP {cycle_count} concluído.")

                # === VERIFICAÇÕES DE LIQUIDAÇÃO MAIS FREQUENTES ===
                # Enquanto aguarda o próximo candle de 5m, faz verificações de liquidação a cada 30s
                next_candle_close = self.calculate_next_5m_candle_close()
                logger.info(f"Próximo candle 5m fecha em: {next_candle_close}")

                # Loop de verificações de liquidação até o fechamento do candle
                while datetime.now() < next_candle_close:
                    liquidation_check_count += 1
                    logger.info(f"Verificação de liquidação #{liquidation_check_count}")

                    # Verificações de liquidação para todos os símbolos
                    for symbol in SYMBOLS:
                        if LIQUIDATION_ALERT_ENABLED:
                            try:
                                self.check_liquidation_alert(symbol)
                            except Exception as e:
                                logger.error(f"Erro no alerta de liquidação {symbol}: {str(e)}")

                    # Aguarda 30 segundos para próxima verificação de liquidação
                    time.sleep(MONITORING_INTERVAL_SECONDS)

                    # Verifica se já passou do tempo do candle (segurança)
                    if datetime.now() >= next_candle_close:
                        break

            except KeyboardInterrupt:
                logger.info("Bot interrompido pelo usuário")
                break
            except Exception as e:
                logger.error(f"Erro no loop principal: {str(e)}")
                # Em caso de erro, aguarda um tempo antes de tentar novamente
                time.sleep(MONITORING_INTERVAL_SECONDS)

def main():
    """Função principal"""
    # Verificações do Telegram comentadas (usando apenas console)
    # if 'SEU_TELEGRAM_TOKEN_AQUI' in TELEGRAM_TOKEN:
    #     print("❌ ERRO: Configure seu TELEGRAM_TOKEN no código!")
    #     return
    #
    # if 'SEU_CHAT_ID_AQUI' in TELEGRAM_CHAT_ID:
    #     print("❌ ERRO: Configure seu TELEGRAM_CHAT_ID no código!")
    #     return

    # Inicia o bot
    bot = DIVAPAlertBot()
    bot.run()

if __name__ == "__main__":
    main()
