#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para executar análise de estatísticas dos alertas DIVAP
Instala dependências automaticamente e executa a análise
"""

import os
import sys
import subprocess

def install_dependencies():
    """Instala dependências necessárias para análise"""
    print("📦 Instalando dependências de análise...")

    try:
        # Instalar dependências de análise
        subprocess.check_call([
            sys.executable, '-m', 'pip', 'install', 'pandas>=1.5.0', 'matplotlib>=3.6.0', 'seaborn>=0.11.0'
        ])
        print("✅ Dependências instaladas com sucesso!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao instalar dependências: {e}")
        return False

def run_analysis():
    """Executa a análise de estatísticas"""
    print("📊 Executando análise de estatísticas...")

    try:
        # Executar analisador
        subprocess.check_call([sys.executable, 'analisador_alertas.py'])
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro durante a análise: {e}")
        return False

def show_results():
    """Mostra resumo dos resultados"""
    results_dir = 'results'
    plots_dir = 'plots'

    if os.path.exists(results_dir):
        print("\n📁 ARQUIVOS DE RESULTADOS:")
        csv_files = [f for f in os.listdir(results_dir) if f.endswith('.csv')]
        json_files = [f for f in os.listdir(results_dir) if f.endswith('.json')]
        md_files = [f for f in os.listdir(results_dir) if f.endswith('.md')]

        if csv_files:
            print("📄 CSVs gerados:")
            for f in csv_files:
                print(f"   - {f}")

        if json_files:
            print("📋 JSONs gerados:")
            for f in json_files:
                print(f"   - {f}")

        if md_files:
            print("📝 Relatórios gerados:")
            for f in md_files:
                print(f"   - {f}")

    if os.path.exists(plots_dir):
        print("\n📈 GRÁFICOS GERADOS:")
        png_files = [f for f in os.listdir(plots_dir) if f.endswith('.png')]
        for f in png_files:
            print(f"   - {f}")

def main():
    """Função principal"""
    print("📊 ANALISADOR DE ESTATÍSTICAS - Alertas DIVAP")
    print("="*60)

    # Verificar se estamos na pasta correta
    if not os.path.exists('analisador_alertas.py'):
        print("❌ Execute este script dentro da pasta 'estatisticas/'")
        sys.exit(1)

    # Verificar se o log do bot existe
    log_path = '../divap_alert_bot.log'
    if not os.path.exists(log_path):
        print(f"❌ Arquivo de log não encontrado: {log_path}")
        print("💡 Execute o bot DIVAP primeiro para gerar logs")
        sys.exit(1)

    # Instalar dependências
    if not install_dependencies():
        sys.exit(1)

    # Executar análise
    if run_analysis():
        print("\n" + "="*60)
        print("🎉 ANÁLISE DE ESTATÍSTICAS CONCLUÍDA!")
        show_results()
        print("\n💡 Para ver os gráficos, abra os arquivos .png na pasta 'plots/'")
        print("📖 Para ver estatísticas detalhadas, leia o relatório em 'results/relatorio_estatisticas.md'")
        print("="*60)
    else:
        print("❌ Análise falhou!")
        sys.exit(1)

if __name__ == "__main__":
    main()
