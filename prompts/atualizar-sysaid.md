---
description: Sincroniza chamados do SYSAID com a planilha MonitorDeTarefas (substitui 999xxx pelos IDs oficiais e preenche datas/status), lança as Atividades no SYSAID via REST API v1 (~2s) e redige/preenche a Solução.
---

# Objetivo
Executar o fluxo rápido pós-abertura de chamados no SYSAID seguindo a skill `monitor-tarefas-sysaid` com o **motor REST API v1** (~2–4 segundos no SYSAID, zero cliques/snapshots):
**`GET /api/v1/sr` → `POST /api/v1/sr/{id}/activity` + `PUT /api/v1/sr/{id}` + `GET /api/v1/sr/{id}` → 1 único `gsheets mutate batch` em `MonitorDeTarefas`.**

# Passos Obrigatórios
1. **Carregar referências:** Leia `skills/monitor-tarefas-sysaid/SKILL.md`, `skills/monitor-tarefas-sysaid/references/schema-planilha.md`, `skills/monitor-tarefas-sysaid/references/sysaid-atividades-solucao.md` e a skill `gsheets`.
2. **Ler tarefas provisórias (`999xxx`) e consultar SYSAID em < 1s (em paralelo):**
   - Leia em `MonitorDeTarefas` (`1Vxljabuwks5ScY-vXbDkNyewsEbazIGYB3dEeSvALWc`) as tarefas `999xxx` (ou o ID informado pelo usuário) e suas linhas vinculadas em `Atividades`.
   - Use o subagente `browser` com **`Model: "flash"`** na aba autenticada de `https://centraldeservicos.fiocruz.br/` executando **1 único `evaluate_script`** com o snippet gerado por `python3 ~/ai-factory/skills/monitor-tarefas-sysaid/scripts/gerar-sysaid-ops.py list-js` (sem cliques nem `take_snapshot`).
   - Se a sessão do SYSAID estiver expirada (`401`/`403`/login), pare e avise o usuário.
3. **Confirmar ações via menus clicáveis (`ask_question`):**
   - Apresente o de/para localizado (`999xxx → ID SYSAID`) e o texto sugerido da **Solução** (padrão de `knowledge-base/sysaid-fluxo-atendimento.md`), e pergunte em uma única interação:
     1. Quais chamados recebem lançamento de **Atividades** no SYSAID;
     2. Se deve gravar a **Solução** no SYSAID;
     3. Qual **Status final** aplicar (`Manter atual`, `Em Atendimento` = `108`, ou `Em Validação pelo Solicitante` = `110`).
4. **Executar tudo no SYSAID em 1 único `evaluate_script` (~2–4s total, `Model: "flash"`):**
   - Gere o JS pronto (com epoch ms `-03:00` e `userId: 25422` pré-calculados; se houver 2+ chamados, agrupe todos em `{"tickets": [...]}`) rodando `python3 ~/ai-factory/skills/monitor-tarefas-sysaid/scripts/gerar-sysaid-ops.py exec-js --input <scratch>/sysaid_exec_spec.json --out <scratch>/sysaid_exec.js`.
   - Envie `<scratch>/sysaid_exec.js` ao subagente `browser` (`Model: "flash"`) para disparar em **1 única chamada `evaluate_script`** (nunca dispare 2 `evaluate_script` simultâneos!): verificar anti-duplicidade via `sr.info.find(x => x.key === 'activities')?.value || []` dentro de `GET /api/v1/sr/{id}` (pois `sr.activities` não existe no topo, `sr.info` também tem `childs: []` e `GET /activity` retorna `405`; para excluir/refazer atividades usar `DELETE /api/v1/sr/{id}/activity` com corpo JSON `{"id": <actId>}` + `Content-Type: application/json`, pois `?ids=` retorna `500`, `[ids]` retorna `400` e `/activity/{actId}` retorna `404`), lançar `POST /api/v1/sr/{id}/activity`, executar `PUT /api/v1/sr/{id}` (se aprovados) e `GET /api/v1/sr/{id}` retornando as 4 datas finais atualizadas (`insert_time`, `update_time`, `close_time`, `due_date`) e o `status` confirmado de todos os chamados.
   - *(Usar UI `SREdit.jsp` + modal KB `NÃO` apenas como fallback se a API REST falhar.)*
5. **Sincronizar `MonitorDeTarefas` com `gsheets mutate batch` sequencial:**
   - Gere os chunks com `python3 ~/ai-factory/skills/monitor-tarefas-sysaid/scripts/gerar-sysaid-ops.py sync-sheets --input <scratch>/sysaid_sync_spec.json --out-dir <scratch>/sync_chunks` e execute **1 chamada `gsheets mutate batch` por vez** (nunca encadear com `&&` nem disparar vários `gsheets` simultâneos, evitando timeout de 30s no handshake do sandbox do plugin).
   - **Nunca sobrescrever** `N`, `Q` ou `R` em `Tarefas`.

# Regras
- Responda sempre em **português do Brasil**.
- Sempre prefira a API REST v1 via `evaluate_script` em vez de cliques/snapshots no SYSAID.
- Nunca altere o `Status` nem grave `Solução` no SYSAID sem autorização explícita do usuário.
- Nunca inclua senhas, tokens ou dados sensíveis no texto da Solução.

# Formato de Saída
- Tabela do de/para sincronizado em `MonitorDeTarefas` (`999xxx → ID SYSAID`, 4 datas finais, `Status`, linhas de `Atividades`).
- Resumo da execução via REST API v1 no SYSAID (quantidade de atividades `HTTP 200`, `Solução`, `Status` final e tempo total em ms).
