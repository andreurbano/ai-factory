---
name: monitor-tarefas-sysaid
description: Automação ponta a ponta de controle de tarefas e horas a partir de commits Git: cria Tarefas e Atividades na planilha Google Sheets MonitorDeTarefas (via gsheets), prepara a postagem de abertura de chamados SYSAID no Microsoft Teams Web (via /browser), atualiza os IDs provisórios pelos números oficiais do SYSAID, lança as Atividades no SYSAID e redige/preenche a aba Solução. USE QUANDO o usuário pedir para lançar tarefas/atividades a partir de commits, atualizar a planilha MonitorDeTarefas, postar pedido de chamados SYSAID no Teams, substituir códigos provisórios (999xxx) por IDs oficiais do SYSAID, lançar atividades no SYSAID ou escrever/preencher a Solução de um chamado no SYSAID. NÃO USE para criar scripts operacionais do GLPI (use glpi-10-018) ou migração GLPI 12 (use glpi-12-migracao-plugins).
---

# Objetivo
Automatizar o ciclo completo de registro e fechamento de entregas de desenvolvimento com **máxima velocidade (~25–30s ponta a ponta) e integridade**:
**Commits Git → Planilha Google Sheets `MonitorDeTarefas` (`Tarefas` + `Atividades`) → Postagem no Microsoft Teams (`Desenvolvimento → Comunicados`) → SYSAID REST API v1 (sincronização, Atividades, Solução e Status).**

## Pré-requisitos do Ambiente
- **Google Sheets:** plugin `gsheets` conectado (`gsheets --version`). Ler a skill `gsheets` antes de executar mutações.
- **Chrome DevTools (`/browser`):** Chrome aberto no perfil padrão (`nohup google-chrome >/dev/null 2>&1 & disown` no WSL2, silenciando avisos inofensivos de D-Bus) com `chrome://inspect/#remote-debugging` ativado (`/home/urbano/.config/google-chrome/DevToolsActivePort`), logado em `https://teams.cloud.microsoft/` e/ou `https://centraldeservicos.fiocruz.br/`.

## Carregamento Progressivo (Progressive Disclosure)
- Cache de `Tabelas`, schema completo e pipeline rápido em 2 gravações: [references/schema-planilha.md](./references/schema-planilha.md)
- Padrão rápido do Microsoft Teams (2 `@menções` + colagem HTML em 1 passo): [references/template-teams.md](./references/template-teams.md)
- Motor rápido do SYSAID via **REST API v1** (`/api/v1/sr`, `/activity`, códigos de `status`, `userId=25422`): [references/sysaid-atividades-solucao.md](./references/sysaid-atividades-solucao.md)
- Regras institucionais do SYSAID (Base de Conhecimento sincronizada): [references/kb/sysaid-fluxo-atendimento.md](./references/kb/sysaid-fluxo-atendimento.md)
- Gerador local de payloads da planilha + Teams (`raw_batch_prepare.json`, chunks `batch_write_*.json` `<= 1,1 KB`, `teams_body.html`): [scripts/gerar-payloads.py](./scripts/gerar-payloads.py)
- Gerador Script-First do SYSAID (`list-js`, `exec-js` com epoch ms pré-calculados e `sync-sheets` em chunks `<= 1,1 KB`): [scripts/gerar-sysaid-ops.py](./scripts/gerar-sysaid-ops.py)

## Regras de Negócio e Performance Obrigatórias
1. **Granularidade:** criar sempre **1 tarefa na aba `Tarefas` para cada commit** do período (em ordem cronológica).
2. **Código provisório (`IdSYSAID`):** quando ainda não houver chamado no SYSAID, usar código **numérico** sequencial `999xxx` (maior `999xxx` existente + 1; se não houver, `999001`). Nunca usar texto.
3. **Datas SYSAID (`C:F`):** deixar em branco enquanto provisório; ao sincronizar, mapear `insert_time` → `DtSolicitacao`, `update_time` → `DtModificao`, `close_time` → `DtEncerramento`, `due_date` → `DtPrazoSLA`.
4. **Classificação padrão (`Tarefas`):** usar o cache de `Tabelas` em `references/schema-planilha.md` (`" Pendente"` normalizado automaticamente por `gerar-payloads.py`).
5. **Regras de horário (`Atividades`):** jornada **08:00–17:00**, **sem almoço 12:00–13:00** (**8h úteis/dia**), horas redondas (preferência por blocos de 2h), pulando fins de semana e feriados 2026. Vincular `Atividades.Id_Tarefa` ao `Tarefas.IdSYSAID`.
6. **Velocidade e integridade no Google Sheets:**
   - Usar `scripts/gerar-payloads.py` no lançamento inicial (`1 raw-batch` + chunks `batch_write_*.json` `<= 1,1 KB`).
   - **Nunca encadear vários comandos `gsheets` com `&&` nem disparar múltiplos `gsheets` em paralelo** (disparos simultâneos podem gerar timeout de 30s no handshake do sandbox do plugin); executar **1 chamada `gsheets mutate batch` por vez**, agrupando faixas contíguas no mesmo arquivo JSON.
   - **Nunca sobrescrever** `N`, `Q` e `R` em `Tarefas` nem executar comandos destrutivos (`delete-sheet`, `delete-rows`, `clear`).
7. **Velocidade e segurança no SYSAID e Teams (Combo Flash + Script-First):**
   - **Subagente `browser` sempre com `Model: "flash"`:** em tarefas operacionais de rotina (colagem HTML no Teams e `evaluate_script` no SYSAID), invocar o subagente `browser` explicitamente com `Model: "flash"` (3x–5x mais rápido!).
   - **SYSAID (sempre `gerar-sysaid-ops.py` + REST API v1 — ~2s/chamado!):** gerar o JS pronto localmente via `scripts/gerar-sysaid-ops.py` (`list-js` / `exec-js`, agrupando múltiplos chamados em `{"tickets": [...]}`) e executar em **1 único `evaluate_script`** na aba logada (**nunca** disparar 2 `evaluate_script` simultâneos para evitar competição de prompts de permissão!). **Nunca** navegar telas nem clicar no *DateTimePicker*, exceto em fallback se a API falhar.
   - **Teams:** digitar apenas as **2 `@menções` reais** e injetar `teams_body.html` em 1 passo; pausar antes de **Postar** salvo autorização explícita.
   - **SYSAID segurança e endpoints validados:** conferir anti-duplicidade lendo `sr.info.find(x => x.key === 'activities')?.value || []` dentro de `GET /api/v1/sr/{id}` (**não** `sr.activities` no topo e nunca buscar genericamente `Array.isArray(x.value)` porque `sr.info` também traz `childs: []`; `GET /api/v1/sr/{id}/activity` retorna `HTTP 405`); para excluir/refazer atividades existentes usar `DELETE /api/v1/sr/{id}/activity` com corpo JSON `{"id": <actId>}` e header `Content-Type: application/json` (`?ids=<actId>` retorna `500`, array `[ids]` retorna `400` e `/activity/{actId}` retorna `404`); nunca alterar `Status` nem gravar `Solução` sem aprovação explícita do usuário.

## Fluxo 1 — Lançamento Rápido (`/lancar-tarefas`)
1. **Coleta inicial em paralelo:** `git log -n 20 --date=iso --oneline` + 1 leitura das últimas linhas de `Tarefas!A:B` e `Atividades!A:C` (sem reler `Tabelas`).
2. **Seleção interativa (`ask_question`):** Período, Projeto, Status, Serviço/Atividade e ação no Teams.
3. **Gerar payloads localmente:** montar `<scratch>/spec.json` e rodar `scripts/gerar-payloads.py`.
4. **Gravar em chamadas paralelas (`gsheets`):** `raw-batch` (molde + formatos) → chunks `batch_write_*.json` (`<= 1,1 KB`) em paralelo.
5. **Postagem rápida no Teams (`/browser`):** assunto + 2 `@menções` reais + injeção de `teams_body.html` via `evaluate_script`.

## Fluxo 2 — Fechamento Rápido no SYSAID (`/atualizar-sysaid`)
1. **Ler chamados em < 1s via API REST:** `GET /api/v1/sr?responsibility=25422&fields=title,status,insert_time,update_time,close_time,due_date,description` (1 `evaluate_script`).
2. **Confirmar ações (`ask_question`):** escolher quais chamados recebem Atividades, Solução e qual `Status` final (`108` `Em Atendimento`, `110` `Em Validação pelo Solicitante`, ou manter atual).
3. **Executar tudo no SYSAID em ~2–3s (1 único `evaluate_script`):** `POST /api/v1/sr/{id}/activity` (todas as atividades) + `PUT /api/v1/sr/{id}` (`status` + `solution`) + `GET /api/v1/sr/{id}` (reler as 4 datas finais atualizadas).
4. **Sincronizar `MonitorDeTarefas` em 1 único `gsheets mutate batch`:** atualizar `Tarefas` (`B:F`, `H`) e `Atividades` (`B`) com os IDs oficiais, `Status` e as 4 datas finais.

## Fluxo 3 — Ciclo Autônomo Completo (`/ciclo-sysaid`)
Encadeia os Fluxos 1 e 2 usando a ferramenta nativa **`schedule`** (nunca `sleep`) para aguardar 1h–2h pela abertura do chamado pela equipe, checando o SYSAID em < 1s via `GET /api/v1/sr?responsibility=25422` até localizar os chamados por hash do commit + título e executar o Fluxo 2 completo.
