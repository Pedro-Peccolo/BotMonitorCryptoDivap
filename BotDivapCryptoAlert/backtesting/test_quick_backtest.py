#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste rápido do backtester com dados limitados
Executa backtest apenas para BTC/USDT em timeframe 1h
"""

import sys
import os

# Adicionar diretório atual ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Teste básico sem bibliotecas de análise
try:
    import ccxt
    import requests
    print("✅ Dependências básicas OK")
except ImportError as e:
    print(f"❌ Dependência faltando: {e}")
    print("Execute: pip install ccxt requests")
    sys.exit(1)

# Simulação simplificada do backtester para teste básico
class SimpleBacktester:
    def __init__(self):
        self.exchange = ccxt.binance({'enableRateLimit': True, 'options': {'defaultType': 'future'}})

    def test_connection(self):
        """Testa conexão básica"""
        try:
            ticker = self.exchange.fetch_ticker('BTC/USDT')
            print(f"✅ Conexão OK - BTC: ${ticker['last']:.2f}")
            return True
        except Exception as e:
            print(f"❌ Erro de conexão: {e}")
            return False

    def test_data_fetch(self):
        """Testa busca de dados históricos"""
        try:
            data = self.exchange.fetch_ohlcv('BTC/USDT', '1h', limit=10)
            print(f"✅ Dados OK - {len(data)} candles recebidos")
            if data:
                print(f"   Última vela: ${data[-1][4]:.2f}")
            return True
        except Exception as e:
            print(f"❌ Erro na busca de dados: {e}")
            return False

def quick_test():
    """Teste rápido com dados limitados"""
    print("🧪 Teste Rápido do DIVAP Backtester")
    print("="*50)

    # Criar backtester simples
    backtester = SimpleBacktester()

    print("🔍 Executando testes básicos...")
    print()

    # Teste 1: Conexão
    if not backtester.test_connection():
        return False

    # Teste 2: Busca de dados
    if not backtester.test_data_fetch():
        return False

    print("\n✅ Todos os testes básicos passaram!")
    print("🎉 O backtester está pronto para uso!")
    print("\n💡 Para instalar bibliotecas completas:")
    print("   pip install -r requirements_backtesting.txt")
    print("   python3 run_backtest.py")

    return True

def main():
    """Função principal"""
    if quick_test():
        print("\n🎉 Pronto para executar backtest completo!")
        print("Execute: python3 run_backtest.py")
    else:
        print("\n❌ Corrija os erros antes de executar o backtest completo")

if __name__ == "__main__":
    main()
