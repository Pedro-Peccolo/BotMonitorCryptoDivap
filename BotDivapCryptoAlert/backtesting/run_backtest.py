#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para executar o backtesting DIVAP
Instala dependências automaticamente e executa o backtest
"""

import os
import sys
import subprocess

def install_dependencies():
    """Instala dependências necessárias para o backtesting"""
    print("📦 Instalando dependências do backtesting...")

    try:
        # Instalar dependências do backtesting
        subprocess.check_call([
            sys.executable, '-m', 'pip', 'install', '-r', 'requirements_backtesting.txt'
        ])
        print("✅ Dependências instaladas com sucesso!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar dependências: {e}")
        return False

def run_backtest():
    """Executa o backtesting"""
    print("🎯 Executando DIVAP Backtester...")
    print("="*60)

    try:
        # Executar o backtester
        subprocess.check_call([sys.executable, 'divap_backtester.py'])
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro durante o backtest: {e}")
        return False

def main():
    """Função principal"""
    print("🚀 DIVAP Backtest Runner")
    print("="*60)

    # Verificar se estamos na pasta correta
    if not os.path.exists('divap_backtester.py'):
        print("❌ Execute este script dentro da pasta 'backtesting/'")
        sys.exit(1)

    # Instalar dependências
    if not install_dependencies():
        sys.exit(1)

    # Executar backtest
    if run_backtest():
        print("\n" + "="*60)
        print("🎉 BACKTEST CONCLUÍDO COM SUCESSO!")
        print("📁 Verifique a pasta 'results/' para os resultados")
        print("📊 Verifique a pasta 'plots/' para os gráficos")
        print("="*60)
    else:
        print("❌ Backtest falhou!")
        sys.exit(1)

if __name__ == "__main__":
    main()
