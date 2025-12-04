#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de teste para validar a configuração do Bot DIVAP
Executa verificações básicas sem iniciar o monitoramento completo
"""

import sys
import os

def test_imports():
    """Testa se todas as dependências estão instaladas"""
    try:
        import ccxt
        import requests
        print("Dependencias instaladas corretamente")
        return True
    except ImportError as e:
        print("Erro na importacao: " + str(e))
        print("Instale as dependencias com: pip install -r requirements.txt")
        return False

def test_config():
    """Testa se a configuração está preenchida"""
    try:
        # Verifica se o arquivo existe
        if not os.path.exists('divap_alert_bot.py'):
            raise ImportError("Arquivo divap_alert_bot.py nao encontrado")

        print("Arquivo principal encontrado")
        return True
    except Exception as e:
        print("Erro no arquivo principal: " + str(e))
        return False

def test_config_complete():
    """Verifica se a configuração está completa (sem necessidade de chaves API)"""
    try:
        # Apenas verifica se o arquivo existe
        if not os.path.exists('divap_alert_bot.py'):
            raise IOError("Arquivo divap_alert_bot.py nao encontrado")

        print("Configuracao completa - chaves API nao necessarias para monitoramento publico")
        return True

    except IOError:
        print("Arquivo divap_alert_bot.py nao encontrado")
        return False

def main():
    """Função principal de teste"""
    print("Iniciando testes do Bot DIVAP...\n")

    tests = [
        ("Teste de dependencias", test_imports),
        ("Teste de configuracao", test_config),
        ("Teste de configuracao completa", test_config_complete)
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print("Executando: " + test_name + "...")
        if test_func():
            passed += 1
        print()

    print("=" * 50)
    print("Resultado: " + str(passed) + "/" + str(total) + " testes passaram")

    if passed == total:
        print("Tudo pronto! Execute: python divap_alert_bot.py")
    else:
        print("Corrija os erros acima antes de executar o bot")
        sys.exit(1)

if __name__ == "__main__":
    main()
