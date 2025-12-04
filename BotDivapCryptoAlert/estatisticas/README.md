# 📊 Sistema de Estatísticas - Alertas DIVAP

Sistema completo para análise estatística dos alertas gerados pelo bot DIVAP. Lê os logs automaticamente e gera relatórios detalhados com gráficos.

## 🎯 Funcionalidades

- **📖 Leitura Automática**: Analisa logs do bot DIVAP em tempo real
- **📊 Estatísticas Completas**: Alertas por tipo, símbolo, timeframe, horário
- **📈 Gráficos Profissionais**: Visualizações em matplotlib
- **📄 Relatórios Detalhados**: Markdown com todas as métricas
- **💾 Dados Estruturados**: CSV e JSON para análise posterior
- **⏰ Padrões Temporais**: Distribuição horária e semanal

## 🚀 Como Usar

### Opção 1: Execução Automática (Recomendado)
```bash
cd estatisticas/
python3 run_estatisticas.py
```

### Opção 2: Execução Manual
```bash
cd estatisticas/
pip install pandas matplotlib seaborn
python3 analisador_alertas.py
```

## 📁 Estrutura de Arquivos

```
estatisticas/
├── data/              # Dados temporários de processamento
├── results/           # Resultados da análise
│   ├── alerts_completos.csv
│   ├── alerts_liquidacao_forcada.csv
│   ├── alerts_possivel_divap.csv
│   ├── alerts_divap_confirmado.csv
│   ├── alerts_divap_fraco.csv
│   ├── estatisticas.json
│   └── relatorio_estatisticas.md
├── plots/             # Gráficos gerados
│   ├── alertas_por_tipo.png
│   ├── alertas_por_simbolo.png
│   ├── distribuicao_timeframe.png
│   ├── distribuicao_horaria.png
│   ├── distribuicao_semanal.png
│   └── timeline_alertas.png
├── analisador_alertas.py    # Script principal
├── run_estatisticas.py      # Executor automático
└── README.md
```

## 📊 Estatísticas Geradas

### Gerais
- **Total de alertas** no período
- **Média de alertas por dia**
- **Distribuição por tipo** de alerta

### Por Símbolo
- Quantidade total por ativo
- Frequência diária por ativo
- Distribuição por tipo de alerta

### Por Timeframe
- Alertas por timeframe (5m, 15m, 1h)
- Combinação símbolo + timeframe

### Temporais
- **Distribuição horária**: Quando acontecem mais alertas
- **Distribuição semanal**: Dias com mais atividade
- **Timeline**: Evolução temporal dos alertas

## 📈 Gráficos Disponíveis

1. **Barras por Tipo**: Quantidade de cada tipo de alerta
2. **Barras por Símbolo**: Alertas por ativo (ranking)
3. **Pizza por Timeframe**: Distribuição percentual
4. **Linha Horária**: Padrões de atividade por hora
5. **Barras Semanais**: Atividade por dia da semana
6. **Timeline**: Evolução diária dos alertas

## 🎯 Tipos de Alertas Analisados

- **💥 LIQUIDAÇÃO FORÇADA**: Volume 5x acima da média
- **🟡 POSSÍVEL DIVAP**: Todos critérios + zona
- **🟢 DIVAP CONFIRMADO**: Engolfo de confirmação
- **🔵 DIVAP FRACO**: Critérios ok, mas fora da zona

> **Nota**: Alertas de teste de engolfo são automaticamente excluídos

## 📋 Pré-requisitos

- **Python 3.7+**
- **Logs do bot**: Arquivo `../divap_alert_bot.log` deve existir
- **Alertas gerados**: Bot deve ter rodado e gerado alertas

## 🔧 Personalização

### Alterar Período de Análise
```python
# No analisador_alertas.py, modificar:
start_date = '2024-01-01'  # Data inicial
end_date = '2024-12-31'    # Data final
```

### Modificar Tipos de Alertas
```python
# Adicionar novos padrões regex:
self.patterns = {
    'NOVO_TIPO': r'emoji.*padrão do alerta',
    # ... outros tipos
}
```

### Personalizar Gráficos
```python
# Modificar cores, estilos, etc. nas funções de plot
plt.style.use('dark_background')  # Tema escuro
# ou
sns.set_palette("Set2")  # Paleta de cores diferente
```

## 📄 Arquivos de Saída

### CSV (Dados Brutos)
- `alerts_completos.csv`: Todos os alertas com metadados
- Arquivos separados por tipo para análise granular

### JSON (Estatísticas)
- `estatisticas.json`: Todas as métricas agregadas

### Markdown (Relatório)
- `relatorio_estatisticas.md`: Relatório executivo completo

### PNG (Gráficos)
- Gráficos em alta resolução para apresentações

## 🚨 Filtros Automáticos

O sistema automaticamente **exclui**:
- ✅ Mensagens de inicialização do bot
- ✅ Alertas de teste de engolfo
- ✅ Linhas de log que não são alertas
- ✅ Dados corrompidos ou incompletos

## 📊 Interpretação dos Resultados

### Alertas por Tipo
- **LIQUIDAÇÃO**: Eventos raros de alto impacto
- **POSSÍVEL DIVAP**: Oportunidades de entrada
- **CONFIRMADO**: Sinais de alta confiança
- **FRACO**: Alertas complementares

### Distribuição Temporal
- **Horária**: Identifica horários de maior volatilidade
- **Semanal**: Dias com maior atividade de mercado

### Por Símbolo
- Ativos mais "alertadores" = maior volatilidade
- Frequência ajuda a identificar pares mais ativos

## 🎲 Limitações

- **Baseado em logs**: Precisão depende da qualidade dos logs
- **Dados históricos**: Limitado ao período de execução do bot
- **Sem contexto de mercado**: Análise puramente estatística
- **Exclusão de testes**: Alertas de engolfo são removidos

## 💡 Dicas de Uso

1. **Execute regularmente** para acompanhar evolução
2. **Compare períodos** diferentes para identificar padrões
3. **Use gráficos** para apresentações e relatórios
4. **Combine com backtesting** para validação completa
5. **Monitore frequência** para ajustar estratégias

## 🔄 Atualização Automática

O sistema lê **automaticamente** o arquivo de log mais recente:
- `../divap_alert_bot.log` (do diretório do bot)
- Não requer intervenção manual
- Atualiza estatísticas em tempo real

---

**🎯 Estatísticas são fundamentais para otimizar e validar estratégias de trading!**

Execute `python3 run_estatisticas.py` e veja insights valiosos sobre seus alertas DIVAP!
