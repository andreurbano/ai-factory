---
description: Analisa alterações do Git, verifica ausência de segredos/lixo e gera mensagem de commit padronizada (Conventional Commits) em português do Brasil.
---

# Objetivo
Auxiliar na preparação de um commit limpo, seguro e bem documentado no repositório Git atual.

# Passos Obrigatórios
1. Execute `git status -sb` e `git diff --stat` (e `git diff --cached --stat`, se houver itens em stage) para entender todas as mudanças.
2. **Checklist de Segurança e Higiene antes do commit:**
   - Verifique se não há arquivos sensíveis ou temporários rastreados/não ignorados (`config-*.sh` com senhas reais, `*.bak`, `*.log`, `*:Zone.Identifier`, `.env`, dumps `.sql`, chaves privadas).
   - Se encontrar algum item perigoso, **alerte imediatamente** e sugira adicioná-lo ao `.gitignore` ou removê-lo do stage antes de commitar.
3. Proponha uma mensagem de commit seguindo **Conventional Commits** em português do Brasil:
   - Tipos: `feat:`, `fix:`, `docs:`, `refactor:`, `chore:`, `ci:`, `test:`.
   - Título curto e imperativo (até 72 caracteres).
   - Corpo opcional em tópicos objetivos quando houver múltiplas alterações relevantes.
4. Se o usuário pedir explicitamente para executar o commit (ou commit e push), execute os comandos Git com segurança (`GIT_TERMINAL_PROMPT=0` no push) e reporte o hash final e o status da branch.

# Regras
- Responda sempre em **português do Brasil**.
- Nunca faça `git push --force`, `git reset --hard` ou commit de segredos.
- Nunca altere código funcional durante a geração do commit.

# Formato de Saída
- **Arquivos alterados:** resumo conciso.
- **Verificação de segurança:** OK ou lista de alertas.
- **Mensagem de commit sugerida** (em bloco de código).
- **Comandos sugeridos** (ou resultado da execução, se solicitado).
