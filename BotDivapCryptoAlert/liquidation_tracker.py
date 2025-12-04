#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Liquidation Tracker - Coleta dados reais de liquidação forçada via WebSocket
Integra com Binance Futures WebSocket para dados em tempo real
"""

import json
import threading
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
from collections import defaultdict, deque
import websocket
import ssl

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LiquidationTracker:
    """
    Rastreador de liquidações forçadas usando WebSocket da Binance
    """

    def __init__(self, symbols: List[str] = None):
        """
        Inicializa o tracker de liquidações

        Args:
            symbols: Lista de símbolos para monitorar (opcional)
        """
        self.symbols = symbols or ['btcusdt', 'ethusdt', 'bnbusdt', 'adausdt', 'solusdt']
        self.ws = None
        self.is_running = False
        self.thread = None

        # Cache de liquidações por símbolo
        # Estrutura: {symbol: deque([{'timestamp': ts, 'volume': vol, 'price': price, 'side': side}])}
        self.liquidations = defaultdict(lambda: deque(maxlen=1000))  # Últimas 1000 liquidações por símbolo

        # Estatísticas em tempo real
        self.stats = {
            'total_liquidations': 0,
            'total_volume_usd': 0.0,
            'last_update': None,
            'symbols_tracked': set()
        }

        # Callbacks para eventos
        self.on_liquidation_callbacks: List[Callable] = []

        logger.info(f"🧊 LiquidationTracker inicializado para {len(self.symbols)} símbolos")

    def add_liquidation_callback(self, callback: Callable):
        """Adiciona callback para quando uma liquidação é detectada"""
        self.on_liquidation_callbacks.append(callback)

    def _normalize_symbol(self, symbol: str) -> str:
        """Normaliza símbolo para formato Binance (lowercase, sem barra)"""
        return symbol.lower().replace('/', '').replace('usdt', 'usdt')

    def _on_message(self, ws, message):
        """Callback quando recebe mensagem do WebSocket"""
        try:
            data = json.loads(message)

            # Verificar se é uma liquidação forçada
            if 'e' in data and data['e'] == 'forceOrder':
                orders = data.get('o', [])

                for order in orders:
                    symbol = order.get('s', '').lower()
                    side = order.get('S', '')  # BUY/SELL
                    quantity = float(order.get('q', 0))
                    price = float(order.get('p', 0))
                    timestamp = data.get('E', int(time.time() * 1000))

                    # Calcular volume em USD
                    volume_usd = quantity * price

                    # Criar registro de liquidação
                    liquidation = {
                        'timestamp': timestamp,
                        'datetime': datetime.fromtimestamp(timestamp / 1000),
                        'symbol': symbol,
                        'side': side,
                        'quantity': quantity,
                        'price': price,
                        'volume_usd': volume_usd,
                        'raw_data': order
                    }

                    # Adicionar ao cache
                    self.liquidations[symbol].append(liquidation)

                    # Atualizar estatísticas
                    self.stats['total_liquidations'] += 1
                    self.stats['total_volume_usd'] += volume_usd
                    self.stats['last_update'] = datetime.now()
                    self.stats['symbols_tracked'].add(symbol)

                    # Executar callbacks
                    for callback in self.on_liquidation_callbacks:
                        try:
                            callback(liquidation)
                        except Exception as e:
                            logger.error(f"Erro no callback: {e}")

                    logger.debug(f"💰 Liquidação detectada: {symbol} {side} ${volume_usd:,.0f}")

        except json.JSONDecodeError as e:
            logger.error(f"Erro ao decodificar mensagem JSON: {e}")
        except Exception as e:
            logger.error(f"Erro no processamento da mensagem: {e}")

    def _on_error(self, ws, error):
        """Callback de erro"""
        logger.error(f"Erro no WebSocket: {error}")

    def _on_close(self, ws, close_status_code, close_msg):
        """Callback quando conexão é fechada"""
        logger.warning(f"WebSocket fechado: {close_status_code} - {close_msg}")
        self.is_running = False

    def _on_open(self, ws):
        """Callback quando conexão é aberta"""
        logger.info("🔗 WebSocket conectado à Binance - monitorando liquidações")

    def _run_websocket(self):
        """Executa o loop do WebSocket"""
        websocket.enableTrace(False)  # Desabilitar logs detalhados

        # URL do WebSocket da Binance para liquidações
        ws_url = "wss://fstream.binance.com/ws/forceOrder@arr"

        while self.is_running:
            try:
                self.ws = websocket.WebSocketApp(
                    ws_url,
                    on_message=self._on_message,
                    on_error=self._on_error,
                    on_close=self._on_close,
                    on_open=self._on_open
                )

                # Configurar SSL
                self.ws.run_forever(
                    sslopt={"cert_reqs": ssl.CERT_NONE},
                    ping_interval=30,
                    ping_timeout=10
                )

            except Exception as e:
                logger.error(f"Erro na conexão WebSocket: {e}")
                if self.is_running:
                    logger.info("🔄 Tentando reconectar em 5 segundos...")
                    time.sleep(5)

    def start(self):
        """Inicia o monitoramento de liquidações"""
        if self.is_running:
            logger.warning("LiquidationTracker já está rodando")
            return

        self.is_running = True
        self.thread = threading.Thread(target=self._run_websocket, daemon=True)
        self.thread.start()

        logger.info("🚀 LiquidationTracker iniciado - coletando liquidações em tempo real")

    def stop(self):
        """Para o monitoramento"""
        if not self.is_running:
            return

        self.is_running = False

        if self.ws:
            self.ws.close()

        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=5)

        logger.info("🛑 LiquidationTracker parado")

    def get_liquidation_volume(self, symbol: str, time_window_minutes: int = 60) -> float:
        """
        Retorna o volume total de liquidações para um símbolo em uma janela de tempo

        Args:
            symbol: Símbolo (ex: 'btcusdt')
            time_window_minutes: Janela de tempo em minutos

        Returns:
            Volume total em USD
        """
        symbol_normalized = self._normalize_symbol(symbol)

        if symbol_normalized not in self.liquidations:
            return 0.0

        # Calcular timestamp limite
        cutoff_time = datetime.now() - timedelta(minutes=time_window_minutes)
        cutoff_timestamp = int(cutoff_time.timestamp() * 1000)

        # Somar volumes dentro da janela
        total_volume = 0.0
        for liquidation in self.liquidations[symbol_normalized]:
            if liquidation['timestamp'] >= cutoff_timestamp:
                total_volume += liquidation['volume_usd']

        return total_volume

    def get_liquidation_history(self, symbol: str, limit: int = 100) -> List[Dict]:
        """
        Retorna histórico de liquidações para um símbolo

        Args:
            symbol: Símbolo (ex: 'btcusdt')
            limit: Número máximo de registros

        Returns:
            Lista de liquidações
        """
        symbol_normalized = self._normalize_symbol(symbol)

        if symbol_normalized not in self.liquidations:
            return []

        # Retornar as últimas liquidações
        return list(self.liquidations[symbol_normalized])[-limit:]

    def get_liquidation_stats(self, symbol: str = None, time_window_minutes: int = 60) -> Dict:
        """
        Retorna estatísticas de liquidação

        Args:
            symbol: Símbolo específico ou None para todos
            time_window_minutes: Janela de tempo

        Returns:
            Dicionário com estatísticas
        """
        if symbol:
            symbol_normalized = self._normalize_symbol(symbol)
            volume = self.get_liquidation_volume(symbol_normalized, time_window_minutes)
            history = self.get_liquidation_history(symbol_normalized, 1000)

            return {
                'symbol': symbol_normalized,
                'total_volume_usd': volume,
                'liquidation_count': len([l for l in history
                                        if l['timestamp'] >= (datetime.now() - timedelta(minutes=time_window_minutes)).timestamp() * 1000]),
                'time_window_minutes': time_window_minutes,
                'last_update': self.stats['last_update']
            }

        # Estatísticas gerais
        return {
            'total_liquidations': self.stats['total_liquidations'],
            'total_volume_usd': self.stats['total_volume_usd'],
            'symbols_tracked': list(self.stats['symbols_tracked']),
            'last_update': self.stats['last_update'],
            'is_running': self.is_running
        }

    def get_liquidation_average(self, symbol: str, periods: int = 21, time_window_minutes: int = 60) -> float:
        """
        Calcula média móvel do volume de liquidação

        Args:
            symbol: Símbolo
            periods: Número de períodos para média
            time_window_minutes: Janela de tempo por período

        Returns:
            Média móvel do volume
        """
        volumes = []

        # Coletar volumes dos últimos N períodos
        for i in range(periods):
            start_time = datetime.now() - timedelta(minutes=time_window_minutes * (i + 1))
            end_time = datetime.now() - timedelta(minutes=time_window_minutes * i)

            # Calcular volume neste período
            symbol_normalized = self._normalize_symbol(symbol)
            period_volume = 0.0

            if symbol_normalized in self.liquidations:
                for liquidation in self.liquidations[symbol_normalized]:
                    liquidation_time = datetime.fromtimestamp(liquidation['timestamp'] / 1000)
                    if start_time <= liquidation_time <= end_time:
                        period_volume += liquidation['volume_usd']

            volumes.append(period_volume)

        # Retornar média
        return sum(volumes) / len(volumes) if volumes else 0.0


# Instância global para uso no bot
global_tracker = None

def get_global_tracker() -> LiquidationTracker:
    """Retorna instância global do tracker"""
    global global_tracker
    if global_tracker is None:
        global_tracker = LiquidationTracker()
    return global_tracker

def start_liquidation_tracking(symbols: List[str] = None):
    """Inicia rastreamento global de liquidações"""
    tracker = get_global_tracker()
    if symbols:
        tracker.symbols = [s.lower().replace('/', '').replace('usdt', 'usdt') for s in symbols]
    tracker.start()
    return tracker

def stop_liquidation_tracking():
    """Para rastreamento global"""
    tracker = get_global_tracker()
    tracker.stop()


if __name__ == "__main__":
    # Exemplo de uso
    print("🧊 Teste do LiquidationTracker")

    def on_liquidation(liquidation):
        print(f"💰 Liquidação: {liquidation['symbol']} {liquidation['side']} ${liquidation['volume_usd']:,.0f}")

    tracker = LiquidationTracker()
    tracker.add_liquidation_callback(on_liquidation)
    tracker.start()

    try:
        # Manter rodando por 60 segundos para teste
        print("⏱️  Monitorando liquidações por 60 segundos...")
        time.sleep(60)

        # Mostrar estatísticas
        stats = tracker.get_liquidation_stats()
        print("📊 Estatísticas finais:")
        print(f"   Total liquidações: {stats['total_liquidations']}")
        print(f"   Volume total: ${stats['total_volume_usd']:,.0f}")
        print(f"   Símbolos monitorados: {len(stats['symbols_tracked'])}")

    except KeyboardInterrupt:
        print("⏹️  Interrompido pelo usuário")

    tracker.stop()
    print("✅ Teste concluído")
