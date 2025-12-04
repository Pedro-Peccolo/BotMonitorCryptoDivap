# 🗂️ Guia do Repositório Git - Sistema DIVAP

## ✅ **Repositório Criado com Sucesso!**

Seu projeto DIVAP agora está versionado com Git. Aqui está o guia completo de como usar o sistema de versionamento.

## 📊 **Status Atual:**
```
Branch: master
Commit: 673d5b8 🚀 Commit inicial - Sistema DIVAP completo
Arquivos: 30 files changed, 3628 insertions(+)
Status: Working tree clean (tudo commitado)
```

## 🎯 **Estrutura do Repositório:**

```
BotDivapCryptoAlert/
├── .git/                          # 🔒 Repositório Git (oculto)
├── .gitignore                     # 🚫 Arquivos ignorados
├── GIT_README.md                  # 📖 Este guia
├── README.md                      # 📚 Documentação principal
├── requirements.txt               # 📦 Dependências principais
├── config_example.py              # ⚙️ Exemplo de configuração
├── divap_alert_bot.py             # 🤖 Bot principal
├── liquidation_tracker.py         # 🧊 Tracker de liquidações
├── demo_liquidations.py           # 🎮 Demo interativo
├── test_bot.py                    # ✅ Testes do bot
├── backtesting/                   # 📈 Sistema de backtesting
├── estatisticas/                  # 📊 Sistema de estatísticas
└── divap_alert_bot.log            # 📝 Logs (ignorado pelo Git)
```

## 🚀 **Comandos Essenciais do Git:**

### **Ver Status:**
```bash
git status
```

### **Ver Histórico:**
```bash
git log --oneline  # Histórico resumido
git log            # Histórico completo
```

### **Adicionar Arquivos:**
```bash
git add arquivo.py              # Adicionar arquivo específico
git add .                       # Adicionar todos os arquivos
git add *.py                    # Adicionar apenas .py
```

### **Fazer Commit:**
```bash
git commit -m "Mensagem descritiva"
git commit -am "Mensagem"       # Add + commit em um passo
```

### **Ver Diferenças:**
```bash
git diff                        # Mudanças não commitadas
git diff --staged               # Mudanças prontas para commit
git diff HEAD~1                 # Diferenças do último commit
```

## 📝 **Fluxo de Trabalho Recomendado:**

### **1. Antes de Modificar:**
```bash
git status                      # Ver o que mudou
git diff                        # Ver detalhes das mudanças
```

### **2. Após Modificar:**
```bash
git add .                       # Adicionar mudanças
git status                      # Confirmar o que será commitado
```

### **3. Commit das Mudanças:**
```bash
git commit -m "✨ Adicionei nova funcionalidade X

- Descrição do que foi feito
- Por que foi necessário
- Impacto esperado"
```

### **4. Verificar:**
```bash
git log --oneline              # Confirmar commit
git status                     # Confirmar working tree limpo
```

## 🎯 **Mensagens de Commit Sugeridas:**

### **Para Novos Recursos:**
```
✨ Add new liquidation alert system
🔧 Improve backtesting performance
🎨 Enhance statistics visualizations
```

### **Para Correções:**
```
🐛 Fix WebSocket reconnection issue
🔒 Security: Remove API keys from logs
⚡ Performance: Optimize data parsing
```

### **Para Melhorias:**
```
📈 Enhance DIVAP criteria accuracy
📊 Add more detailed statistics
🎯 Improve alert precision
```

## 🔍 **Arquivos Ignorados (.gitignore):**

O `.gitignore` está configurado para **não versionar**:
- ✅ Logs do bot (`*.log`)
- ✅ Dados temporários (`estatisticas/data/`)
- ✅ Chaves API (`*.key`, `*.secret`)
- ✅ Ambiente virtual (`venv/`, `.env/`)
- ✅ Cache Python (`__pycache__/`)
- ✅ Arquivos do sistema (`.DS_Store`, `Thumbs.db`)

## 🏷️ **Branches (Para Desenvolvimento Avançado):**

### **Criar Branch:**
```bash
git branch feature/nova-funcionalidade
git checkout feature/nova-funcionalidade
# ou
git checkout -b feature/nova-funcionalidade
```

### **Mesclar Branch:**
```bash
git checkout master
git merge feature/nova-funcionalidade
```

## 🔄 **Backup e Sincronização:**

### **Para GitHub/GitLab:**
```bash
# Criar repositório remoto
echo "Crie um repositório no GitHub/GitLab e copie a URL"

# Adicionar remoto
git remote add origin https://github.com/SEU_USUARIO/divap-crypto-alert.git

# Enviar para remoto
git push -u origin master
```

### **Backup Local:**
```bash
# Criar backup
git bundle create backup.bundle --all

# Restaurar backup
git clone backup.bundle backup-repo/
```

## 📊 **Monitoramento do Projeto:**

### **Ver Estatísticas:**
```bash
git shortlog -sn            # Commits por autor
git log --pretty=format: --numstat | awk 'NF==3 {plus+=$1; minus+=$2} END {print "Adicionado:", plus, "Removido:", minus}'
```

### **Ver Arquivos Mais Modificados:**
```bash
git log --pretty=format: --name-only | sort | uniq -c | sort -rg | head -10
```

## 🚨 **Dicas Importantes:**

### **✅ Sempre Faça:**
- Commit frequente com mensagens descritivas
- Use `git status` antes de commitar
- Mantenha o `.gitignore` atualizado
- Faça backup regular

### **❌ Nunca Faça:**
- Commite arquivos grandes desnecessariamente
- Inclua chaves API ou dados sensíveis
- Faça commits muito grandes sem descrição
- Ignore o `.gitignore`

## 🎯 **Próximos Passos:**

1. **Configure seu Git pessoal:**
   ```bash
   git config --global user.name "Seu Nome"
   git config --global user.email "seu.email@exemplo.com"
   ```

2. **Para GitHub:**
   ```bash
   # Crie um repositório no GitHub
   # Adicione o remoto
   git remote add origin https://github.com/SEU_USUARIO/divap-crypto-alert.git
   git push -u origin master
   ```

3. **Continue desenvolvendo:**
   ```bash
   # Faça mudanças
   git add .
   git commit -m "Descrição das mudanças"
   git push  # Se tiver remoto
   ```

## 🎉 **Repositório Pronto!**

Seu projeto DIVAP agora está **profissionalmente versionado** com Git! 🚀

**💡 Use o Git para manter o histórico de desenvolvimento, fazer backups automáticos e colaborar futuramente.**
