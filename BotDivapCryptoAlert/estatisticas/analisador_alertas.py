#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analisador de Alertas DIVAP
Lê logs do bot e gera estatísticas completas dos alertas
"""

import os
import re
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import numpy as np

# Configuração de estilo dos gráficos
plt.style.use('default')
sns.set_palette("husl")

class AlertAnalyzer:
    """
    Analisador de alertas dos logs do bot DIVAP
    """

    def __init__(self, log_file='../divap_alert_bot.log'):
        """
        Inicializa o analisador

        Args:
            log_file: Caminho para o arquivo de log do bot
        """
        self.log_file = log_file
        self.alerts = []
        self.stats = {}

        # Criar diretórios necessários
        os.makedirs('estatisticas/data', exist_ok=True)
        os.makedirs('estatisticas/results', exist_ok=True)
        os.makedirs('estatisticas/plots', exist_ok=True)

        # Padrões regex para identificar diferentes tipos de alertas
        self.patterns = {
            'LIQUIDACAO_FORCADA': r'💥.*ALERTA DE LIQUIDAÇÃO FORÇADA',
            'POSSIVEL_DIVAP': r'🟡.*ALERTA DE POSSÍVEL DIVAP',
            'DIVAP_CONFIRMADO': r'🟢.*DIVAP CONFIRMADO',
            'DIVAP_FRACO': r'🔵.*ALERTA DE DIVAP FRACO'
        }

        # Excluir alertas de teste de engolfo
        self.exclude_patterns = [
            r'🧪.*ALERTA DE TESTE.*ENGOLFO',
            r'🤖 Bot DIVAP iniciado'
        ]

        print("📊 Analisador de Alertas DIVAP inicializado")

    def parse_log_file(self):
        """
        Lê e analisa o arquivo de log
        """
        if not os.path.exists(self.log_file):
            print(f"❌ Arquivo de log não encontrado: {self.log_file}")
            return []

        print(f"📖 Lendo arquivo de log: {self.log_file}")

        alerts = []
        current_alert = None
        in_alert = False

        try:
            with open(self.log_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    # Verificar se linha contém timestamp de log
                    if 'INFO' in line or 'WARNING' in line or 'ERROR' in line:
                        # Extrair timestamp da linha de log
                        timestamp_match = re.search(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', line)
                        if timestamp_match:
                            log_timestamp = timestamp_match.group(1)

                            # Verificar se é um alerta (não excluído)
                            alert_content = line.split(' - ', 2)[-1] if ' - ' in line else line

                            # Verificar se deve ser excluído
                            should_exclude = any(re.search(pattern, alert_content) for pattern in self.exclude_patterns)

                            if not should_exclude:
                                # Verificar tipo de alerta
                                alert_type = None
                                for tipo, pattern in self.patterns.items():
                                    if re.search(pattern, alert_content):
                                        alert_type = tipo
                                        break

                                if alert_type:
                                    # Extrair informações do alerta
                                    alert_info = self._parse_alert_content(alert_content, alert_type, log_timestamp)
                                    if alert_info:
                                        alerts.append(alert_info)

        except Exception as e:
            print(f"❌ Erro ao ler arquivo de log: {e}")

        self.alerts = alerts
        print(f"✅ Encontrados {len(alerts)} alertas válidos")
        return alerts

    def _parse_alert_content(self, content, alert_type, timestamp):
        """
        Extrai informações específicas de um alerta
        """
        try:
            alert_data = {
                'timestamp': timestamp,
                'datetime': datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S'),
                'type': alert_type,
                'content': content.strip()
            }

            # Extrair informações específicas baseado no tipo
            if alert_type == 'LIQUIDACAO_FORCADA':
                # Extrair símbolo, volume, ratio
                symbol_match = re.search(r'Ativo:\s*([A-Z/]+)', content)
                volume_match = re.search(r'Volume Atual.*?:\s*\$([0-9,]+)', content)
                ratio_match = re.search(r'Ratio:\s*([0-9.]+)x', content)

                if symbol_match:
                    alert_data['symbol'] = symbol_match.group(1)
                if volume_match:
                    alert_data['volume'] = float(volume_match.group(1).replace(',', ''))
                if ratio_match:
                    alert_data['ratio'] = float(ratio_match.group(1))

            elif alert_type in ['POSSIVEL_DIVAP', 'DIVAP_CONFIRMADO', 'DIVAP_FRACO']:
                # Extrair símbolo, timeframe, direção, preço
                symbol_match = re.search(r'Ativo:\s*([A-Z/]+)', content)
                timeframe_match = re.search(r'Timeframe:\s*([0-9a-z]+)', content)
                direction_match = re.search(r'Direção:\s*(BULLISH|BEARISH)', content)
                price_match = re.search(r'Preço:\s*\$([0-9.]+)', content)

                if symbol_match:
                    alert_data['symbol'] = symbol_match.group(1)
                if timeframe_match:
                    alert_data['timeframe'] = timeframe_match.group(1)
                if direction_match:
                    alert_data['direction'] = direction_match.group(1).lower()
                if price_match:
                    alert_data['price'] = float(price_match.group(1))

                # Extrair métricas para DIVAP
                if alert_type in ['POSSIVEL_DIVAP', 'DIVAP_FRACO']:
                    liq_match = re.search(r'Liquidação:\s*\$([0-9,]+).*?\(([0-9.]+)x', content)
                    vol_match = re.search(r'Volume Ratio:\s*([0-9.]+)x', content)
                    wick_match = re.search(r'Pavio Ratio:\s*([0-9.]+)', content)

                    if liq_match:
                        alert_data['liquidation_volume'] = float(liq_match.group(1).replace(',', ''))
                        alert_data['liquidation_ratio'] = float(liq_match.group(2))
                    if vol_match:
                        alert_data['volume_ratio'] = float(vol_match.group(1))
                    if wick_match:
                        alert_data['wick_ratio'] = float(wick_match.group(1))

            return alert_data

        except Exception as e:
            print(f"Erro ao fazer parse do alerta: {e}")
            return None

    def generate_statistics(self):
        """
        Gera estatísticas completas dos alertas
        """
        if not self.alerts:
            print("⚠️  Nenhum alerta para analisar")
            return {}

        print("📊 Gerando estatísticas...")

        df = pd.DataFrame(self.alerts)

        # Estatísticas gerais
        stats = {
            'periodo_analise': {
                'inicio': df['datetime'].min().strftime('%Y-%m-%d %H:%M:%S'),
                'fim': df['datetime'].max().strftime('%Y-%m-%d %H:%M:%S'),
                'dias': (df['datetime'].max() - df['datetime'].min()).days
            },
            'total_alerts': len(df),
            'alerts_por_tipo': df['type'].value_counts().to_dict(),
            'alerts_por_dia': len(df) / max(1, (df['datetime'].max() - df['datetime'].min()).days),
        }

        # Estatísticas por símbolo
        if 'symbol' in df.columns:
            symbol_stats = {}
            for symbol in df['symbol'].unique():
                symbol_df = df[df['symbol'] == symbol]
                symbol_stats[symbol] = {
                    'total': len(symbol_df),
                    'por_tipo': symbol_df['type'].value_counts().to_dict(),
                    'frequencia_diaria': len(symbol_df) / max(1, (df['datetime'].max() - df['datetime'].min()).days)
                }
            stats['alerts_por_simbolo'] = symbol_stats

        # Estatísticas por timeframe
        if 'timeframe' in df.columns:
            timeframe_stats = {}
            for tf in df['timeframe'].unique():
                tf_df = df[df['timeframe'] == tf]
                timeframe_stats[tf] = {
                    'total': len(tf_df),
                    'por_tipo': tf_df['type'].value_counts().to_dict(),
                    'por_simbolo': tf_df['symbol'].value_counts().to_dict() if 'symbol' in tf_df.columns else {}
                }
            stats['alerts_por_timeframe'] = timeframe_stats

        # Estatísticas temporais
        df['hour'] = df['datetime'].dt.hour
        df['day_of_week'] = df['datetime'].dt.day_name()
        df['date'] = df['datetime'].dt.date

        stats['distribuicao_horaria'] = df['hour'].value_counts().sort_index().to_dict()
        stats['distribuicao_semanal'] = df['day_of_week'].value_counts().to_dict()
        stats['alerts_por_dia_calendario'] = {str(k): v for k, v in df.groupby('date').size().to_dict().items()}

        # Estatísticas de performance (se houver preços)
        if 'price' in df.columns:
            price_stats = df['price'].describe().to_dict()
            stats['estatisticas_preco'] = price_stats

        # Estatísticas de liquidação (se houver volume)
        if 'volume' in df.columns:
            volume_stats = df['volume'].describe().to_dict()
            stats['estatisticas_volume'] = volume_stats

        self.stats = stats
        print("✅ Estatísticas geradas!")
        return stats

    def export_data(self):
        """
        Exporta dados para arquivos
        """
        if not self.alerts:
            return

        print("📄 Exportando dados...")

        # DataFrame completo
        df = pd.DataFrame(self.alerts)

        # CSV completo
        df.to_csv('estatisticas/results/alerts_completos.csv', index=False, encoding='utf-8')

        # CSV por tipo
        for alert_type in df['type'].unique():
            df_type = df[df['type'] == alert_type]
            df_type.to_csv(f'estatisticas/results/alerts_{alert_type.lower()}.csv', index=False, encoding='utf-8')

        # JSON com estatísticas (converter datas para string)
        stats_json = self._convert_dates_for_json(self.stats)
        with open('estatisticas/results/estatisticas.json', 'w', encoding='utf-8') as f:
            json.dump(stats_json, f, indent=2, ensure_ascii=False, default=str)

        print("✅ Dados exportados!")

    def generate_plots(self):
        """
        Gera gráficos das estatísticas
        """
        if not self.alerts:
            return

        print("📈 Gerando gráficos...")

        df = pd.DataFrame(self.alerts)

        # 1. Alertas por tipo
        plt.figure(figsize=(10, 6))
        if not df.empty:
            df['type'].value_counts().plot(kind='bar', color='skyblue')
            plt.title('Distribuição de Alertas por Tipo')
            plt.xlabel('Tipo de Alerta')
            plt.ylabel('Quantidade')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig('estatisticas/plots/alertas_por_tipo.png', dpi=300, bbox_inches='tight')
            plt.close()

        # 2. Alertas por símbolo (se existir coluna)
        if 'symbol' in df.columns:
            plt.figure(figsize=(12, 6))
            df['symbol'].value_counts().plot(kind='bar', color='lightgreen')
            plt.title('Alertas por Símbolo')
            plt.xlabel('Símbolo')
            plt.ylabel('Quantidade')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig('estatisticas/plots/alertas_por_simbolo.png', dpi=300, bbox_inches='tight')
            plt.close()

        # 3. Alertas por timeframe (se existir coluna)
        if 'timeframe' in df.columns:
            plt.figure(figsize=(8, 6))
            df['timeframe'].value_counts().plot(kind='pie', autopct='%1.1f%%', colors=['gold', 'lightcoral', 'lightskyblue'])
            plt.title('Distribuição por Timeframe')
            plt.tight_layout()
            plt.savefig('estatisticas/plots/distribuicao_timeframe.png', dpi=300, bbox_inches='tight')
            plt.close()

        # 4. Distribuição horária
        if not df.empty:
            plt.figure(figsize=(12, 6))
            df['datetime'].dt.hour.value_counts().sort_index().plot(kind='line', marker='o', color='orange', linewidth=2)
            plt.title('Distribuição Horária dos Alertas')
            plt.xlabel('Hora do Dia')
            plt.ylabel('Número de Alertas')
            plt.grid(True, alpha=0.3)
            plt.xticks(range(0, 24))
            plt.tight_layout()
            plt.savefig('estatisticas/plots/distribuicao_horaria.png', dpi=300, bbox_inches='tight')
            plt.close()

        # 5. Distribuição semanal
        if not df.empty:
            plt.figure(figsize=(10, 6))
            days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            weekly_data = df['datetime'].dt.day_name().value_counts()
            weekly_data = weekly_data.reindex(days_order)
            weekly_data.plot(kind='bar', color='purple')
            plt.title('Distribuição Semanal dos Alertas')
            plt.xlabel('Dia da Semana')
            plt.ylabel('Número de Alertas')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.savefig('estatisticas/plots/distribuicao_semanal.png', dpi=300, bbox_inches='tight')
            plt.close()

        # 6. Timeline de alertas (últimos 30 dias se houver muitos dados)
        if len(df) > 10:
            plt.figure(figsize=(15, 6))
            df_daily = df.set_index('datetime').resample('D').size()
            df_daily.plot(kind='line', color='red', linewidth=2)
            plt.title('Timeline de Alertas (Diário)')
            plt.xlabel('Data')
            plt.ylabel('Número de Alertas')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            plt.savefig('estatisticas/plots/timeline_alertas.png', dpi=300, bbox_inches='tight')
            plt.close()

        print("✅ Gráficos gerados!")

    def generate_report(self):
        """
        Gera relatório final em markdown
        """
        if not self.stats:
            return

        print("📝 Gerando relatório final...")

        stats = self.stats

        # Construir relatório usando concatenação de strings para evitar problemas com f-strings
        report = """# 📊 Relatório de Estatísticas - Alertas DIVAP

**Período de Análise:** {periodo_inicio} até {periodo_fim}
**Dias Analisados:** {dias}
**Data do Relatório:** {data_relatorio}

## 📈 Estatísticas Gerais

- **Total de Alertas:** {total_alerts:,}
- **Média de Alertas por Dia:** {media_diaria:.1f}
- **Tipos de Alertas Ativos:** {tipos_ativos}

## 🎯 Distribuição por Tipo de Alerta

{tipos_alertas}

## 📊 Análise por Símbolo

{analise_simbolos}

## ⏱️ Análise por Timeframe

{analise_timeframes}

## 📅 Padrões Temporais

### Distribuição Horária
{distribuicao_horaria}

### Distribuição Semanal
{distribuicao_semanal}

## 📁 Arquivos Gerados

### Dados Exportados
- `results/alerts_completos.csv` - Todos os alertas analisados
- `results/estatisticas.json` - Estatísticas completas em JSON
- Arquivos CSV separados por tipo de alerta

### Gráficos
- `plots/alertas_por_tipo.png`
- `plots/alertas_por_simbolo.png`
- `plots/distribuicao_timeframe.png`
- `plots/distribuicao_horaria.png`
- `plots/distribuicao_semanal.png`
- `plots/timeline_alertas.png`

## 🎲 Observações

- Dados extraídos dos logs do bot DIVAP
- Alertas de teste de engolfo foram excluídos da análise
- Estatísticas baseadas apenas em alertas válidos gerados pelo bot
- Gráficos gerados automaticamente com matplotlib

---
*Relatório gerado automaticamente pelo Analisador de Alertas DIVAP*
""".format(
            periodo_inicio=stats['periodo_analise']['inicio'],
            periodo_fim=stats['periodo_analise']['fim'],
            dias=stats['periodo_analise']['dias'],
            data_relatorio=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_alerts=stats['total_alerts'],
            media_diaria=stats['alerts_por_dia'],
            tipos_ativos=len(stats['alerts_por_tipo']),
            tipos_alertas=chr(10).join([f"- **{tipo.replace('_', ' ').title()}:** {quantidade:,} alertas ({quantidade/max(1, stats['total_alerts'])*100:.1f}%)" for tipo, quantidade in stats['alerts_por_tipo'].items()]),
            analise_simbolos=chr(10).join([f"### {symbol}\n- **Total:** {data['total']:,} alertas\n- **Por Tipo:** {', '.join([f'{t}: {q}' for t, q in data['por_tipo'].items()])}\n- **Frequência Diária:** {data['frequencia_diaria']:.2f}\n" for symbol, data in stats.get('alerts_por_simbolo', {}).items()]),
            analise_timeframes=chr(10).join([f"### {tf}\n- **Total:** {data['total']:,} alertas\n- **Por Tipo:** {', '.join([f'{t}: {q}' for t, q in data['por_tipo'].items()])}\n" for tf, data in stats.get('alerts_por_timeframe', {}).items()]),
            distribuicao_horaria=chr(10).join([f"- **{hora:02d}h:** {count} alertas" for hora, count in sorted(stats['distribuicao_horaria'].items())]),
            distribuicao_semanal=chr(10).join([f"- **{dia}:** {count} alertas" for dia, count in stats['distribuicao_semanal'].items()])
        )

        with open('estatisticas/results/relatorio_estatisticas.md', 'w', encoding='utf-8') as f:
            f.write(report)

        print("✅ Relatório gerado!")

    def _convert_dates_for_json(self, obj):
        """
        Converte objetos de data para strings para serialização JSON
        """
        if isinstance(obj, dict):
            return {key: self._convert_dates_for_json(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_dates_for_json(item) for item in obj]
        elif isinstance(obj, (datetime, pd.Timestamp)):
            return obj.strftime('%Y-%m-%d %H:%M:%S')
        else:
            return obj

    def run_complete_analysis(self):
        """
        Executa análise completa: leitura, estatísticas, exportação e gráficos
        """
        start_time = datetime.now()
        print("🚀 Iniciando Análise Completa de Alertas DIVAP")
        print("="*60)

        # Passo 1: Ler logs
        alerts = self.parse_log_file()

        if not alerts:
            print("⚠️  Nenhum alerta encontrado para análise")
            return

        # Passo 2: Gerar estatísticas
        self.generate_statistics()

        # Passo 3: Exportar dados
        self.export_data()

        # Passo 4: Gerar gráficos
        self.generate_plots()

        # Passo 5: Gerar relatório
        self.generate_report()

        end_time = datetime.now()
        duration = end_time - start_time

        print("="*60)
        print("✅ ANÁLISE COMPLETA FINALIZADA!")
        print(f"⏰ Duração: {duration}")
        print(f"📊 Alertas analisados: {len(alerts)}")
        print(f"📁 Resultados salvos em: estatisticas/")
        print("="*60)


def main():
    """Função principal"""
    analyzer = AlertAnalyzer()
    analyzer.run_complete_analysis()


if __name__ == "__main__":
    main()
