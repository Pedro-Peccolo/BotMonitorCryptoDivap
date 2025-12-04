#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demonstração do Sistema de Liquidações em Tempo Real
Mostra como o bot coleta dados reais de liquidação da Binance
"""

import time
import sys
from datetime import datetime
from liquidation_tracker import LiquidationTracker

def demo_callback(liquidation):
    """Callback para mostrar liquidações em tempo real"""
    timestamp = datetime.fromtimestamp(liquidation['timestamp'] / 1000)
    print("💥 LIQUIDAÇÃO DETECTADA:")
    print(f"   🕒 {timestamp}")
    print(f"   📊 {liquidation['symbol'].upper()} {liquidation['side']}")
    print(f"   💰 ${liquidation['volume_usd']:,.0f} USD")
    print(f"   📈 Preço: ${liquidation['price']:.4f}")
    print(f"   🔢 Quantidade: {liquidation['quantity']:.4f}")
    print("-" * 50)

def main():
    print("🎯 DEMONSTRAÇÃO: Sistema de Liquidações em Tempo Real")
    print("=" * 60)
    print("Este demo mostra o bot coletando dados REAIS de liquidação")
    print("da Binance via WebSocket em tempo real.")
    print()
    print("🔍 Monitorando: BTC, ETH, BNB, ADA, SOL")
    print("⏱️  Duração: 30 segundos")
    print("=" * 60)

    # Criar tracker
    tracker = LiquidationTracker(['btcusdt', 'ethusdt', 'bnbusdt', 'adausdt', 'solusdt'])

    # Adicionar callback para mostrar liquidações
    tracker.add_liquidation_callback(demo_callback)

    # Iniciar monitoramento
    tracker.start()

    try:
        print("🚀 Iniciando monitoramento... (aguarde conexões)")
        time.sleep(5)  # Tempo para conectar

        print("📡 Conectado! Monitorando liquidações em tempo real...")
        print("💡 As liquidações aparecerão automaticamente quando ocorrerem")
        print()

        # Monitorar por 30 segundos
        for i in range(30, 0, -1):
            if i % 10 == 0:
                stats = tracker.get_liquidation_stats()
                print(f"⏱️  {i}s restantes | Total liquidações: {stats['total_liquidations']} | Volume: ${stats['total_volume_usd']:,.0f}")

            time.sleep(1)

        print("\n" + "=" * 60)

        # Mostrar estatísticas finais
        stats = tracker.get_liquidation_stats()
        print("📊 ESTATÍSTICAS FINAIS:")
        print(f"   💰 Total de liquidações: {stats['total_liquidations']}")
        print(f"   💵 Volume total liquidado: ${stats['total_volume_usd']:,.0f}")
        print(f"   📊 Símbolos monitorados: {len(stats['symbols_tracked'])}")
        print(f"   🔗 Última atualização: {stats['last_update']}")

        # Mostrar exemplo de dados por símbolo
        print("\n📋 ÚLTIMAS LIQUIDAÇÕES POR SÍMBOLO:")
        for symbol in ['btcusdt', 'ethusdt', 'bnbusdt']:
            volume = tracker.get_liquidation_volume(symbol, time_window_minutes=30)
            if volume > 0:
                print(f"   {symbol.upper()}: ${volume:,.0f} (últimos 30min)")

    except KeyboardInterrupt:
        print("\n⏹️  Demo interrompido pelo usuário")

    tracker.stop()
    print("✅ Demo concluído!")

if __name__ == "__main__":
    main()
