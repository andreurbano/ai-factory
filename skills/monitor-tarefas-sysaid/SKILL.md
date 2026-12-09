---
name: monitor-tarefas-sysaid
description: Automação ponta a ponta de controle de tarefas e horas a partir de commits Git: cria Tarefas e Atividades na planilha Google Sheets MonitorDeTarefas (via gsheets), prepara a postagem de abertura de chamados SYSAID no Microsoft Teams Web (via /browser) e atualiza posteriormente os IDs provisórios pelos números oficiais do SYSAID. USE QUANDO o usuário pedir para lançar tarefas/atividades a partir de commits, atualizar a planilha MonitorDeTarefas, postar pedido de chamados SYSAID no Teams ou substituir códigos provisórios (999xxx) por IDs oficiais do SYSAID. NÃO USE para criar scripts operacionais do GLPI (use glpi-10-018) ou migração GLPI 12 (use glpi-12-migracao-plugins).
---

# Objetivo
Automatizar o ciclo completo de registro de entregas de desenvolvimento com **máxima velocidade e integridade**:
**Commits Git → Planilha Google Sheets `MonitorDeTarefas` (`Tarefas` + `Atividades`) → Postagem no Microsoft Teams (`Desenvolvimento → Comunicados`) → Fechamento pós-SYSAID.**

## Pré-requisitos do Ambiente
- **Google Sheets:** plugin `gsheets` conectado (`gsheets --version`). Ler a skill `gsheets` antes de executar mutações.
- **Microsoft Teams Web:** servidor MCP `chrome-devtools` ativo em `~/.gemini/config/mcp_config.json`, com sessão autenticada em `https://teams.cloud.microsoft/`.

## Carregamento Progressivo (Progressive Disclosure)
- Cache de `Tabelas`, schema completo e pipeline rápido em 2 gravações: [references/schema-planilha.md](./references/schema-planilha.md)
- Padrão rápido do Microsoft Teams (2 `@menções` + colagem HTML em 1 passo): [references/template-teams.md](./references/template-teams.md)
- Gerador local de payloads validados (`raw_batch_prepare.json`, `batch_write.json`, `batch_verify.json`, `teams_body.html`): [scripts/gerar-payloads.py](./scripts/gerar-payloads.py)

## Regras de Negócio Obrigatórias
1. **Granularidade:** criar sempre **1 tarefa na aba `Tarefas` para cada commit** do período (em ordem cronológica).
2. **Código provisório (`IdSYSAID`):** quando ainda não houver chamado no SYSAID, usar código **numérico** sequencial na faixa `999xxx` (maior `999xxx` existente + 1; se não houver, `999001`). Nunca usar texto.
3. **Datas de controle SYSAID (`C:F`):** deixar `DtSolicitacao`, `DtModificao`, `DtEncerramento` e `DtPrazoSLA` **em branco** quando o chamado ainda for provisório.
4. **Classificação padrão (`Tarefas`):** usar o cache de `Tabelas` em `references/schema-planilha.md` (evita leitura extra da aba `Tabelas`). Para `Pendente`, gravar `" Pendente"` (o `gerar-payloads.py` normaliza automaticamente).
5. **Regras de horário (`Atividades`):** jornada **08:00–17:00**, **sem almoço 12:00–13:00** (**8h úteis/dia**), horas redondas (preferência por blocos de 2h), pulando sábados, domingos e feriados 2026. Vincular `Atividades.Id_Tarefa` ao `Tarefas.IdSYSAID`.
6. **Performance e integridade no Google Sheets:**
   - Sempre usar `scripts/gerar-payloads.py` para montar e validar todos os payloads.
   - Executar no máximo **2 chamadas de escrita**: `1 raw-batch` (copia linha-molde de `Tarefas` + formatação de datas de `Atividades`) e `1 batch` (grava `Tarefas` e `Atividades` juntos).
   - **Nunca sobrescrever** `N`, `Q` e `R` em `Tarefas` nem executar comandos destrutivos (`delete-sheet`, `delete-rows`, `clear`).
7. **Performance e segurança no Microsoft Teams:**
   - Usar o modo híbrido rápido: digitar apenas as **2 `@menções` reais** (`@Adalberto Lamim da Silva` e `@Suellen da Silva Pinudo Gomes`) e **injetar todo o corpo formatado de `teams_body.html` em 1 única chamada `evaluate_script`** (nunca digitar o texto longo caractere por caractere).
   - **Sempre pausar antes de clicar em Postar**, salvo se o usuário escolher explicitamente `Postar direto no Teams sem confirmação`.

## Fluxo 1 — Lançamento Rápido (`/lancar-tarefas`)
1. **Coleta inicial em paralelo:** rodar `git log -n 20 --date=iso --oneline` + **1 única leitura** das últimas linhas de `Tarefas!A:B` e `Atividades!A:C` (sem reler `Tabelas`, usando o cache de `schema-planilha.md`).
2. **Seleção interativa sem digitação (`ask_question`):** apresentar menus clicáveis para **Período**, **Projeto**, **Status**, **Serviço/Atividade** e **ação no Teams** (pulando o que o usuário já informou).
3. **Gerar payloads localmente:** montar `<scratch>/spec.json` a partir dos commits do período e executar `scripts/gerar-payloads.py` para gerar `raw_batch_prepare.json`, `batch_write.json`, `batch_verify.json` e `teams_body.html`.
4. **Gravar e validar em 3 chamadas `gsheets`:** `raw-batch` (molde + formatos) → `batch` (escrita única de `Tarefas` + `Atividades`) → `batch` (`batch_verify.json`).
5. **Postagem rápida no Teams (`/browser`):** abrir/selecionar aba `teams.cloud.microsoft`, inserir assunto + 2 `@menções` reais + injetar `teams_body.html` via `evaluate_script`, respeitando o modo de confirmação escolhido.

## Fluxo 2 — Atualização pós-SYSAID (`/atualizar-sysaid`)
1. Receber o de/para `999xxx → ID SYSAID oficial`, datas (`DtSolicitacao`, `DtModificao`, `DtEncerramento`, `DtPrazoSLA`) e novo `Status`.
2. Localizar a linha em `Tarefas` e todas as linhas vinculadas em `Atividades` (`Id_Tarefa == 999xxx`).
3. Atualizar tudo em **1 único `gsheets mutate batch`** (em `Tarefas`: `B`, `C:F`, `H`; em `Atividades`: `B` de todas as linhas da tarefa) sem tocar em `N`, `Q`, `R`.
4. Validar que fórmulas `N`, `Q`, `R` recalcularam corretamente e não restou nenhum `999xxx` órfão.
