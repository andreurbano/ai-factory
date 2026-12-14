# Fluxo Institucional SYSAID — Chamados, Atividades e Solução

Convenções operacionais para acompanhamento, lançamento de horas (Atividades) e redação da Solução de chamados no SYSAID institucional da Fiocruz/INCQS.

## Ambiente e Acesso
- **Portal SYSAID:** `https://centraldeservicos.fiocruz.br/`
- **URL direta do chamado:** `https://centraldeservicos.fiocruz.br/SREdit.jsp?id=<ID>&fromId=List&isFromAll=true`
- **Visão padrão da equipe:** `INCQS - Sistemas N2` (Unidade: `INCQS`, Categoria: `Sistemas Corporativos Cogetic > Suporte e Sustentação em Sistema`).
- **Identificador de usuário padrão (API REST v1):** `userId = 25422` (`Andre Urbano` / `FIOCRUZ\andre.urbano`).
- **Conexão via Chrome no WSL (`/browser`):** abrir `google-chrome &` no perfil padrão (sem `--user-data-dir`) e marcar o checkbox em `chrome://inspect/#remote-debugging` (gera `/home/urbano/.config/google-chrome/DevToolsActivePort`).

## API REST v1 Oficial do SYSAID (Modo Preferencial — ~2–4s por chamado)
Executada via `fetch(..., { credentials: 'include' })` em `evaluate_script` na aba autenticada de `centraldeservicos.fiocruz.br` (zero navegação, zero *DateTimePicker*, zero modal de Base de Conhecimento):
- **Listar chamados atribuídos:** `GET /api/v1/sr?responsibility=25422&limit=10&fields=title,status,insert_time,update_time,close_time,due_date`
- **Consultar chamado completo:** `GET /api/v1/sr/<ID>` (`insert_time`, `update_time`, `close_time`, `due_date`, `status`, `solution`)
- **Atualizar Status e/ou Solução:** `PUT /api/v1/sr/<ID>` com `{ "id": "<ID>", "info": [{"key": "status", "value": "<codigo>"}, {"key": "solution", "value": "..."}] }`
- **Lançar Atividade:** `POST /api/v1/sr/<ID>/activity` com `{ "userId": 25422, "fromTime": <epoch_ms>, "toTime": <epoch_ms>, "description": "..." }` (`userId` é inteiro!)
- **Tabela principal de códigos de `status` (`GET /api/v1/list/status`):**
  - `108` — `Em Atendimento`
  - `110` — `Em Validação pelo Solicitante`
  - `112` — `Encerrado`
  - `115` — `Pendente`

## Ciclo de Vida do Chamado
1. **Abertura via Teams (`Desenvolvimento → Comunicados`):** solicitação formal com assunto `Criar chamados para SYSAID`, mencionando `@Adalberto Lamim da Silva` e `@Suellen da Silva Pinudo Gomes`. Enquanto aguarda abertura, a planilha `MonitorDeTarefas` usa códigos provisórios numéricos `999xxx`.
2. **Sincronização Planilha ↔ SYSAID:** ao localizar o chamado via `GET /api/v1/sr`, substituir `999xxx` pelo ID oficial nas abas `Tarefas` e `Atividades` de `MonitorDeTarefas` em **1 único `batch`**, trazendo exatamente `insert_time` → `DtSolicitacao`, `update_time` → `DtModificao`, `close_time` → `DtEncerramento`, `due_date` → `DtPrazoSLA` e `Status`.
3. **Lançamento de Atividades no SYSAID:**
   - Sempre usar **`POST /api/v1/sr/<ID>/activity`** com `userId: 25422` (int) e timestamps `fromTime`/`toTime` em epoch ms (`-03:00`). Conferir anti-duplicidade antes de enviar.
   - *(Fallback via UI somente se a API falhar: aba `Atividades` → `Novo` → DateTimePicker `DD-MM-YYYY HH:MM:SS` → `Add Activity` → **`Aplicar`**.)*
4. **Redação da Solução:**
   - Preencher o campo **`solution`** com texto claro, objetivo, em **português do Brasil** e pronto para validação do solicitante e auditoria técnica:
     1. **Resumo da entrega**;
     2. **Entregas realizadas** (em tópicos objetivos);
     3. **Validação e evidências** (testes, repositório/commit, horas registradas na aba Atividades);
     4. **Status / Próximo passo** (prontidão para validação pelo solicitante).
   - **Segurança:** nunca incluir senhas, tokens, chaves privadas ou dados pessoais sensíveis (PII).
5. **Encerramento / Validação e Re-sincronização Pós-Salvamento:**
   - Somente alterar o `Status` (ex.: para `110` = `Em Validação pelo Solicitante` ou `108` = `Em Atendimento`) mediante confirmação explícita do responsável pelo chamado.
   - *(No fallback via UI, responder sempre **`NÃO`** ao modal de Base de Conhecimento do SYSAID.)*
   - **Regra obrigatória pós-salvamento:** após `PUT /api/v1/sr/<ID>`, executar `GET /api/v1/sr/<ID>` para ler os 4 timestamps atualizados (`insert_time`, `update_time`, `close_time` preenchido automaticamente ao entrar em validação/encerramento, e `due_date`) + `status`, e re-sincronizar em `MonitorDeTarefas` em **1 único `batch`**.
