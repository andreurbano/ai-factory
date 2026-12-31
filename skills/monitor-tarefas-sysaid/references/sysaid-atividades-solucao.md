# Guia Operacional Rápido — SYSAID via REST API v1 (`evaluate_script`)

Procedimento validado em produção (`https://centraldeservicos.fiocruz.br/`) que reduz cada operação no SYSAID de **4–18 minutos para ~2–4 segundos**, sem cliques, sem *snapshots* pesados, sem *DateTimePicker* e sem modal de Base de Conhecimento.

> **Regra de ouro de velocidade (Combo Flash + Script-First):**
> 1. Gere o JS pronto e os chunks da planilha localmente via `scripts/gerar-sysaid-ops.py` (evita o LLM gastar segundos escrevendo JS e calculando epoch ms).
> 2. **Nunca dispare 2 `evaluate_script` simultâneos!** Se houver 2 ou mais chamados, agrupe todos em `{"tickets": [...]}` no `exec-js` para rodar em **1 único `evaluate_script`** (evita competição de prompts de permissão!).
> 3. Invoque o subagente `browser` sempre com **`Model: "flash"`** na aba já autenticada de `centraldeservicos.fiocruz.br` (`{ credentials: 'include' }`).
> 4. Use a interface gráfica (`SREdit.jsp`) **somente como fallback** caso algum endpoint REST retorne erro inesperado.

### Comandos do Gerador `scripts/gerar-sysaid-ops.py`
```bash
# 1) Gerar JS pronto para listar os últimos chamados atribuídos (userId=25422)
python3 ~/ai-factory/skills/monitor-tarefas-sysaid/scripts/gerar-sysaid-ops.py list-js

# 2) Gerar JS pronto (epoch ms -03:00 pré-calculados) para POST /activity + PUT /sr + GET /sr
python3 ~/ai-factory/skills/monitor-tarefas-sysaid/scripts/gerar-sysaid-ops.py exec-js \
  --input <scratch>/sysaid_exec_spec.json --out <scratch>/sysaid_exec.js

# 3) Gerar chunks <= 1.1KB para sincronizar MonitorDeTarefas em paralelo
python3 ~/ai-factory/skills/monitor-tarefas-sysaid/scripts/gerar-sysaid-ops.py sync-sheets \
  --input <scratch>/sysaid_sync_spec.json --out-dir <scratch>/sync_chunks
```

---

## 1. Pré-requisito de Conexão no Chrome (WSL)
- O agente `/browser` conecta via `/home/urbano/.config/google-chrome/DevToolsActivePort` (Chrome aberto no perfil padrão com `nohup google-chrome >/dev/null 2>&1 & disown` — silenciando logs inofensivos de `/run/dbus/system_bus_socket` no WSL2 — e checkbox marcado em `chrome://inspect/#remote-debugging`).
- A aba `https://centraldeservicos.fiocruz.br/` deve estar autenticada (se a API retornar `401`/`403` ou HTML de login, **pare imediatamente** e peça ao usuário para fazer login).

---

## 2. Referência Validada da API REST v1 do SYSAID (Fiocruz)

### Constantes do ambiente
- **`userId` (inteiro!) de Andre Urbano:** `25422` (`login_user`: `"andre.urbano"`, `name`: `"FIOCRUZ\\andre.urbano"`).
- **Códigos de `status` (`GET /api/v1/list/status`):**
  - `108` → `Em Atendimento`
  - `110` → `Em Validação pelo Solicitante`
  - `112` → `Encerrado`
  - `113` → `Encerrado pelo Solicitante`
  - `115` → `Pendente` *(na planilha `MonitorDeTarefas`, gravar `" Pendente"` conforme `Tabelas!L16`)*
  - `100` `Agendado` | `101` `Aguardando Aprovação` | `102` `Aguardando Fornecedor` | `103` `Aguardando Solicitante` | `107` `Em Análise` | `111` `Encaminhado` | `121` `Aguardando Validação`

### Mapeamento de Campos (`GET /api/v1/sr/{id}` → `MonitorDeTarefas`)
O JSON retorna `info: [{ key, value, valueCaption }, ...]` onde as atividades ficam no item `key === 'activities'` (`sr.info.find(x => x.key === 'activities')?.value || []` — **não** em `sr.activities` no nível raiz):
- `insert_time.valueCaption` → `DtSolicitacao` (col `C`) *(converter `DD-MM-YYYY HH:MM:SS` → `DD/MM/YYYY HH:MM:SS`)*
- `update_time.valueCaption` → `DtModificao` (col `D`)
- `close_time.valueCaption` → `DtEncerramento` (col `E` — vazio `""` se `null`)
- `due_date.valueCaption` → `DtPrazoSLA` (col `F`)
- `status.valueCaption` (trim, exceto `" Pendente"`) → `Status` (col `H`)

### Regras Críticas do Endpoint `/activity` (Validado em Produção)
- **`GET /api/v1/sr/{id}/activity` retorna `HTTP 405 Method Not Allowed`:** para listar atividades existentes (anti-duplicidade ou redistribuição), **sempre** ler `sr.info.find(x => x.key === 'activities')?.value || []` dentro de `GET /api/v1/sr/{id}` (cada item expõe `id` inteiro). **Nunca** buscar genericamente por `Array.isArray(x.value)` porque `sr.info` também contém `childs: []`.
- **Exclusão de atividades (`OPTIONS` retorna `Allow: DELETE,POST,OPTIONS`):** para remover atividades ao refazer/redistribuir horas (inclusive em chamados já no status `110`), enviar **1 requisição por atividade**:
  ```javascript
  await fetch(`/api/v1/sr/${srId}/activity`, {
    method: 'DELETE',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ id: Number(actId) })
  });
  ```
  - `?ids=<actId>` retorna **`HTTP 500`** (`message: null`);
  - array JSON `[actId]` retorna **`HTTP 400`** (*Cannot deserialize `ServiceRequestActivity` out of `START_ARRAY`*);
  - rota `DELETE /api/v1/sr/{id}/activity/{actId}` retorna **`HTTP 404`**.

---

## 3. Snippets Prontos (Executar em 1 único `evaluate_script`)

### A. Listar chamados recentes atribuídos a Andre Urbano (< 0,5s)
```javascript
async () => {
  const r = await fetch(
    '/api/v1/sr?responsibility=25422&limit=10&fields=title,status,insert_time,update_time,close_time,due_date,description',
    { credentials: 'include' }
  );
  if (!r.ok) return { ok: false, status: r.status };
  const list = await r.json();
  return {
    ok: true,
    items: list.map(sr => {
      const m = Object.fromEntries((sr.info || []).map(x => [x.key, x]));
      return {
        id: sr.id,
        title: m.title?.valueCaption || m.title?.value || '',
        statusId: m.status?.value,
        status: (m.status?.valueCaption || '').trim(),
        insert_time: m.insert_time?.valueCaption || '',
        update_time: m.update_time?.valueCaption || '',
        close_time: m.close_time?.valueCaption || '',
        due_date: m.due_date?.valueCaption || '',
        description: (m.description?.value || '').slice(0, 300)
      };
    })
  };
}
```

### B. Lançar Atividades + Atualizar `Status` e `Solução` + Reler 4 datas (~2–3s!)
> **Atenção:** `userId` DEVE ser **inteiro** (`25422`), e `fromTime`/`toTime` são **epoch ms** em `-03:00` (`new Date('2026-12-09T08:00:00-03:00').getTime()`).

```javascript
async ({ srId, userId = 25422, activities = [], statusId = null, solution = null }) => {
  const t0 = performance.now();
  const actResults = [];

  // 1. Postar atividades (se houver)
  for (const a of activities) {
    const r = await fetch(`/api/v1/sr/${srId}/activity`, {
      method: 'POST',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        userId: Number(userId),
        fromTime: new Date(a.fromIso).getTime(), // ex.: "2026-12-09T08:00:00-03:00"
        toTime: new Date(a.toIso).getTime(),     // ex.: "2026-12-09T10:00:00-03:00"
        description: a.description
      })
    });
    const text = await r.text();
    actResults.push({ status: r.status, ok: r.ok, body: text.slice(0, 120) });
    if (!r.ok) return { ok: false, step: 'activity', actResults };
  }

  // 2. Atualizar Status e/ou Solução (se informado)
  const info = [];
  if (statusId !== null) info.push({ key: 'status', value: String(statusId) });
  if (solution !== null) info.push({ key: 'solution', value: solution });

  let putStatus = null;
  if (info.length > 0) {
    const pr = await fetch(`/api/v1/sr/${srId}`, {
      method: 'PUT',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: String(srId), info })
    });
    putStatus = pr.status;
    if (!pr.ok) return { ok: false, step: 'put', putStatus, body: (await pr.text()).slice(0, 200), actResults };
  }

  // 3. Reler estado final + 4 datas exatas para sincronizar MonitorDeTarefas
  const gr = await fetch(`/api/v1/sr/${srId}`, { credentials: 'include' });
  const sr = await gr.json();
  const m = Object.fromEntries((sr.info || []).map(x => [x.key, x]));

  return {
    ok: true,
    elapsedMs: Math.round(performance.now() - t0),
    actResults,
    putStatus,
    final: {
      id: sr.id,
      statusId: m.status?.value,
      status: (m.status?.valueCaption || '').trim(),
      insert_time: m.insert_time?.valueCaption || '',
      update_time: m.update_time?.valueCaption || '',
      close_time: m.close_time?.valueCaption || '',
      due_date: m.due_date?.valueCaption || '',
      solutionLen: (m.solution?.value || '').length
    }
  };
}
```

---

## 4. Padrão de Redação da Solução + Segurança
- Sempre apresentar/confirmar o texto da **Solução** e o **Status final** com o usuário antes de enviar `PUT /api/v1/sr/{id}` (exceto no modo `100% autônomo` expressamente autorizado no `/ciclo-sysaid`).
- Nunca encadear múltiplos comandos `gsheets` com `&&` nem disparar chamadas `gsheets` em paralelo (evita timeout de 30s no handshake do sandbox do plugin) — usar sempre **1 chamada `gsheets mutate batch` por vez**, agrupando faixas contíguas no mesmo arquivo JSON.

```text
Demanda concluída conforme solicitado.

Entregas realizadas:
- <Entrega técnica 1 com arquivos/componentes principais>
- <Entrega técnica 2>

Validação e evidências:
- <Testes/validações executadas>
- Repositório/Commit: <repositorio> (<hash-curto>).
- Horas registradas na aba Atividades: <total> (<N> atividades em <data(s)>).

Disponível para validação pelo solicitante.
```

---

## 5. Fallback via UI (`SREdit.jsp`) — Usar somente se a API REST falhar
1. Abrir `https://centraldeservicos.fiocruz.br/SREdit.jsp?id=<ID>&fromId=List&isFromAll=true` (conteúdo dentro do `<iframe id="contentFrame">`).
2. Aba `Atividades` → `Novo` → *jQuery UI DateTimePicker* (`DD-MM-YYYY HH:MM:SS` + `Done`) → `Descrição` → `Add Activity` → **`Aplicar`**.
3. Aba `Solução` → campo `<textarea name="solution">` → alterar `Status` (se autorizado) → **`Aplicar`** → clicar em **`NÃO`** se aparecer o modal de Base de Conhecimento.
