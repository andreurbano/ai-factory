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
   - Use o subagente `browser` na aba autenticada de `https://centraldeservicos.fiocruz.br/` executando **1 único `evaluate_script`** com `GET /api/v1/sr?responsibility=25422&limit=10&fields=title,status,insert_time,update_time,close_time,due_date,description` (sem cliques nem `take_snapshot`).
   - Se a sessão do SYSAID estiver expirada (`401`/`403`/login), pare e avise o usuário.
3. **Confirmar ações via menus clicáveis (`ask_question`):**
   - Apresente o de/para localizado (`999xxx → ID SYSAID`) e o texto sugerido da **Solução** (padrão de `knowledge-base/sysaid-fluxo-atendimento.md`), e pergunte em uma única interação:
     1. Quais chamados recebem lançamento de **Atividades** no SYSAID;
     2. Se deve gravar a **Solução** no SYSAID;
     3. Qual **Status final** aplicar (`Manter atual`, `Em Atendimento` = `108`, ou `Em Validação pelo Solicitante` = `110`).
4. **Executar tudo no SYSAID em 1 único `evaluate_script` (~2–3s por chamado):**
   - Conferir anti-duplicidade antes de postar atividades.
   - Enviar cada atividade via **`POST /api/v1/sr/{id}/activity`** com `{ userId: 25422, fromTime: <epochMs>, toTime: <epochMs>, description: "..." }` (`userId` inteiro!).
   - Enviar `status` e/ou `solution` (se aprovados) via **`PUT /api/v1/sr/{id}`** com `{ id: "<ID>", info: [...] }`.
   - Executar **`GET /api/v1/sr/{id}`** imediatamente no mesmo script para retornar as 4 datas finais atualizadas (`insert_time`, `update_time`, `close_time`, `due_date`) e o `status` confirmado.
   - *(Usar UI `SREdit.jsp` + modal KB `NÃO` apenas como fallback se a API REST falhar.)*
5. **Sincronizar `MonitorDeTarefas` em 1 único `gsheets mutate batch`:**
   - **Nunca encadear vários comandos `gsheets` com `&&`.**
   - Atualizar no mesmo `batch`: `Tarefas` (`B:F` com `IdSYSAID` e as 4 datas finais convertidas para `DD/MM/YYYY HH:MM:SS`, `H` com o `Status` exato de `Tabelas!L2:L19`) e `Atividades` (`B` de todas as linhas da tarefa).
   - **Nunca sobrescrever** `N`, `Q` ou `R` em `Tarefas`.

# Regras
- Responda sempre em **português do Brasil**.
- Sempre prefira a API REST v1 via `evaluate_script` em vez de cliques/snapshots no SYSAID.
- Nunca altere o `Status` nem grave `Solução` no SYSAID sem autorização explícita do usuário.
- Nunca inclua senhas, tokens ou dados sensíveis no texto da Solução.

# Formato de Saída
- Tabela do de/para sincronizado em `MonitorDeTarefas` (`999xxx → ID SYSAID`, 4 datas finais, `Status`, linhas de `Atividades`).
- Resumo da execução via REST API v1 no SYSAID (quantidade de atividades `HTTP 200`, `Solução`, `Status` final e tempo total em ms).
