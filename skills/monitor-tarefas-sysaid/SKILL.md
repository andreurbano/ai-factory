---
name: monitor-tarefas-sysaid
description: Automação ponta a ponta de controle de tarefas e horas a partir de commits Git: cria Tarefas e Atividades na planilha Google Sheets MonitorDeTarefas (via gsheets), prepara a postagem de abertura de chamados SYSAID no Microsoft Teams Web (via /browser) e atualiza posteriormente os IDs provisórios pelos números oficiais do SYSAID. USE QUANDO o usuário pedir para lançar tarefas/atividades a partir de commits, atualizar a planilha MonitorDeTarefas, postar pedido de chamados SYSAID no Teams ou substituir códigos provisórios (999xxx) por IDs oficiais do SYSAID. NÃO USE para criar scripts operacionais do GLPI (use glpi-10-018) ou migração GLPI 12 (use glpi-12-migracao-plugins).
---

# Objetivo
Automatizar o ciclo completo de registro de entregas de desenvolvimento:
**Commits Git → Planilha Google Sheets `MonitorDeTarefas` (`Tarefas` + `Atividades`) → Postagem no Microsoft Teams (`Desenvolvimento → Comunicados`) → Fechamento pós-SYSAID.**

## Pré-requisitos do Ambiente
- **Google Sheets:** plugin `gsheets` conectado (`gsheets --version` e `gsheets readonly ...` / `gsheets mutate ...`). Ler a skill `gsheets` antes de executar mutações.
- **Microsoft Teams Web:** servidor MCP `chrome-devtools` ativo em `~/.gemini/config/mcp_config.json`, com sessão autenticada em `https://teams.cloud.microsoft/`.

## Carregamento Progressivo (Progressive Disclosure)
Consulte os detalhes completos apenas quando necessário:
- Estrutura de abas, IDs, colunas, fórmulas, dropdowns e regras de data da planilha: [references/schema-planilha.md](./references/schema-planilha.md)
- Padrão oficial da postagem no Microsoft Teams e trava de segurança de envio: [references/template-teams.md](./references/template-teams.md)

## Regras de Negócio Obrigatórias
1. **Granularidade:** criar sempre **1 tarefa na aba `Tarefas` para cada commit** do período (em ordem cronológica, do mais antigo para o mais recente).
2. **Código provisório (`IdSYSAID`):** quando ainda não houver chamado no SYSAID, usar código **numérico** sequencial na faixa `999xxx` (consultar a coluna `B` de `Tarefas` e incrementar a partir do maior `999xxx` existente; se não houver, iniciar em `999001`). Nunca usar texto no `IdSYSAID`.
3. **Datas de controle SYSAID (`C` a `F`):** quando o chamado ainda não existir no SYSAID, deixar `DtSolicitacao`, `DtModificao`, `DtEncerramento` e `DtPrazoSLA` **em branco**.
4. **Classificação padrão (`Tarefas`):**
   - `Projeto` (col `G`): inferir pelo repositório (`ai-factory` / `servicedesk` → `GLPI - Servicedesk`; `ajuda_harpya` → `GLPI - Central de Ajuda Harpya`) e validar contra `Tabelas!S2:S7`.
   - `Status` (col `H`): usar `" Pendente"` (com espaço inicial exato de `Tabelas!L16` para manter a validação de dados válida) enquanto aguarda abertura no SYSAID.
   - `ServicoAtividade` (col `I`): padrão `"Analisar, Criar e/ou Alterar Código/Scripts"` (ou outra opção exata de `Tabelas!P2:P12`).
   - `Atividades Gerada` (col `P`): `"Sim"`.
5. **Regras de horário (`Atividades`):**
   - Jornada útil: **08:00 às 17:00**, **sem contabilizar almoço das 12:00 às 13:00** (**8 horas úteis/dia**).
   - Blocos sempre em **horas redondas** (sem minutos; preferência por blocos de 2h: `08:00–10:00`, `10:00–12:00`, `13:00–15:00`, `15:00–17:00`).
   - Pular sábados, domingos e feriados cadastrados em `Tabelas!H2:I19`.
   - Vincular `Atividades.Id_Tarefa` (col `B`) exatamente ao `Tarefas.IdSYSAID` (col `B`).
6. **Integridade da planilha:**
   - **Nunca sobrescrever** as colunas de fórmula `N`, `Q` e `R` em `Tarefas`. Sempre copiar a linha-molde (`copy-paste` `PASTE_NORMAL`) antes de gravar `A:M` e `P`.
   - **Nunca executar comandos destrutivos** (`delete-sheet`, `delete-rows`, `clear`) sem autorização explícita.
   - Em `Atividades`, copiar o formato da última linha preenchida (`PASTE_FORMAT`) para manter `dd/MM/yyyy` (col `C`) e `dd-mm-yyyy hh:mm:ss` (cols `E:F`) como valores reais `DATE`/`DATE_TIME`, e validar com `inspect-cell`.
7. **Segurança no Microsoft Teams:**
   - Montar o rascunho completo no canal **Desenvolvimento → Comunicados** com menções reais (`@Adalberto Lamim da Silva` e `@Suellen da Silva Pinudo Gomes`).
   - **Sempre pausar e pedir confirmação do usuário antes de clicar em Postar**, salvo se o usuário tiver autorizado explicitamente a publicação imediata no comando.

## Fluxo 1 — Lançamento de Tarefas e Atividades (`/lancar-tarefas`)
1. **Pré-leitura da planilha e commits:** consultar últimas linhas de `Tarefas`/`Atividades`, listas oficiais de `Tabelas` (`Projetos`, `Status`, `Serviços/Atividades`, feriados) e commits recentes (`git log -n 20 --date=iso --oneline`).
2. **Coleta interativa sem digitação (`ask_question`):** apresentar seletores clicáveis para **Período da Jornada** (atalhos inteligentes calculados a partir do último lançamento + opção manual `Data Início: DD/MM/AAAA HH:MM` / `Data Final: DD/MM/AAAA HH:MM`), **Projeto** (`Tabelas!S2:S7`), **Status** (`Tabelas!L2:L19`), **Serviço/Atividade** (`Tabelas!P2:P12`) e **ação no Teams**.
3. **Coletar commits do período:** rodar `git log --reverse --stat --date=iso` no(s) repositório(s) informado(s) para o período selecionado.
4. **Gravar `Tarefas`:** duplicar a linha-molde com fórmulas/validações para a quantidade de commits, gravar `A:M` e `P` via `gsheets mutate batch`.
5. **Gravar `Atividades`:** distribuir as horas úteis do período entre as tarefas (blocos redondos, sem almoço `12:00–13:00`), gravar `A:F` via `gsheets mutate batch` e aplicar `PASTE_FORMAT` via `raw-batch`.
6. **Validar escrita:** conferir valores formatados, fórmulas (`N`, `Q`, `R`) e `inspect-cell` (confirmando `DATE`/`DATE_TIME` real).
7. **Montar postagem no Teams:** acionar o subagente `browser` na aba `https://teams.cloud.microsoft/` seguindo [references/template-teams.md](./references/template-teams.md) e respeitar a confirmação configurada antes de publicar.

## Fluxo 2 — Atualização pós-SYSAID (`/atualizar-sysaid`)
1. Receber do usuário o mapeamento `IdProvisorio (999xxx) → IdSYSAID oficial`, as datas (`DtSolicitacao`, `DtModificao`, `DtEncerramento`, `DtPrazoSLA`) e o novo `Status` (ex.: `Em Validação pelo Solicitante` ou `Encerrado`).
2. Localizar a linha correspondente em `Tarefas` e **todas** as linhas vinculadas em `Atividades` (`Id_Tarefa == 999xxx`).
3. Atualizar em lote (`gsheets mutate batch`):
   - Em `Tarefas`: `B` (`IdSYSAID`), `C:F` (datas), `H` (`Status`).
   - Em `Atividades`: `B` (`Id_Tarefa`) de todas as linhas daquela tarefa.
4. Verificar com `readonly read` e `inspect-cell` que as fórmulas `N`, `Q` (`DuracaoTarefa`) e `R` (`DuracaoTarefaTexto`) recalcularam corretamente e nenhuma atividade ficou órfã com `999xxx`.
