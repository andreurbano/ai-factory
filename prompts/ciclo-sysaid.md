---
description: Executa o ciclo autônomo completo pós-commit: lança Tarefas e Atividades em MonitorDeTarefas, posta no Teams, aguarda via timer (schedule) a criação no SYSAID, sincroniza IDs/datas, lança Atividades no SYSAID via REST API v1 e preenche a Solução.
---

# Objetivo
Orquestrar de ponta a ponta o ciclo completo da skill `monitor-tarefas-sysaid` com **máxima velocidade** (acompanhável pelo celular via **Antigravity Remote Control**):
**Git (`commit/push`) → `MonitorDeTarefas` (`999xxx`) → Postagem rápida no Teams → Espera programada (`schedule`) → SYSAID REST API v1 (~2s/chamado) → Sincronização final em 1 `batch`.**

# Passos Obrigatórios

## 1. Pré-leitura rápida (em paralelo)
- Leia `skills/monitor-tarefas-sysaid/SKILL.md`, `skills/monitor-tarefas-sysaid/references/schema-planilha.md`, `skills/monitor-tarefas-sysaid/references/template-teams.md`, `skills/monitor-tarefas-sysaid/references/sysaid-atividades-solucao.md` e a skill `gsheets`.
- Execute em paralelo:
  - `git status -sb` e `git log -n 20 --date=iso --oneline` no repositório atual.
  - 1 leitura das últimas linhas de `Tarefas!A:B` e `Atividades!A:C` em `MonitorDeTarefas` (`1Vxljabuwks5ScY-vXbDkNyewsEbazIGYB3dEeSvALWc`).

## 2. Configuração única via menus clicáveis (`ask_question`)
Colete em **uma única rodada** todos os parâmetros ainda não informados (usando o cache de `schema-planilha.md`):
1. **Commit e Push (somente se houver mudanças locais ou commits sem push):**
   - `(Recommended) Commitar e dar push antes de iniciar o ciclo`
   - `Usar apenas os commits já existentes`
2. **Período da Jornada (Data Início → Data Final):**
   - Atalhos clicáveis calculados a partir da última data lançada + hoje (`08:00–17:00`), ou `Informar Data Início e Data Final manualmente` (`DD/MM/AAAA HH:MM`).
3. **Projeto, Status inicial e Serviço/Atividade:**
   - Opções de `schema-planilha.md` com padrões recomendados (`GLPI - Servicedesk`, `Pendente`, `Analisar, Criar e/ou Alterar Código/Scripts`).
4. **Espera automática pela criação no SYSAID (`schedule`):**
   - `(Recommended) Aguardar 1h inicial e verificar a cada 30 min (até 6 tentativas)`
   - `Aguardar 2h iniciais e verificar a cada 1h (até 4 tentativas)`
   - `Verificar imediatamente (chamados já abertos no SYSAID)`
5. **Nível de autonomia:**
   - `(Recommended) Semi-autônomo: executa Planilha + Teams + espera + Atividades no SYSAID e pausa só para 1 confirmação antes de gravar Solução e mudar Status`
   - `100% autônomo: executa todas as etapas até gravar Solução, mudar Status para Em Validação pelo Solicitante (110) e re-sincronizar as 4 datas finais`

## 3. Fase A — Git, Planilha e Microsoft Teams (execução imediata)
1. Se autorizado no passo 2, faça o commit padronizado (verificando ausência de segredos) e `git push`.
2. Monte `<scratch>/spec.json` com os commits do período (1 tarefa por commit, 8h úteis/dia, blocos redondos, sem almoço `12:00–13:00`, sem fins de semana/feriados) e execute `scripts/gerar-payloads.py`.
3. Execute `raw-batch` (`raw_batch_prepare.json`) e em seguida execute os chunks `batch_write_*.json` (`<= 1,1 KB`) com **1 chamada `gsheets mutate batch` por vez** (sem encadear `&&` nem disparar vários `gsheets` em paralelo, evitando timeout de 30s no handshake do sandbox do plugin).
4. Publique a solicitação de chamados no **Microsoft Teams Web** (`teams.cloud.microsoft/`, **Desenvolvimento → Comunicados**) usando o subagente `browser` com **`Model: "flash"`** e o fluxo rápido de `template-teams.md` (2 `@menções` reais + injeção instantânea de `teams_body.html` via `evaluate_script`).

## 4. Fase B — Espera inteligente pela criação no SYSAID (via `schedule` + `GET /api/v1/sr`)
1. **Nunca use `sleep` no shell.** Agende o timer nativo com `schedule` (`DurationSeconds: 3600` para 1h ou `7200` para 2h) passando no `Prompt` os códigos provisórios (`999xxx`), hashes dos commits, títulos esperados e contador de tentativas (`tentativa 1/N`).
2. Ao acordar em cada tentativa:
   - Execute **1 único `evaluate_script`** via subagente `browser` (**`Model: "flash"`**) na aba `https://centraldeservicos.fiocruz.br/` usando o JS gerado por `scripts/gerar-sysaid-ops.py list-js` (< 1s, sem navegar nem tirar snapshots!).
   - Se retornar `401`/`403` ou tela de login/MFA/CAPTCHA, **pare imediatamente** e notifique o usuário.
   - Case cada tarefa `999xxx` usando **hash do commit `(Commit: <hash>)` na descrição + título**. Se houver ambiguidade, **não adivinhe** — pause e pergunte ao usuário.
   - Se todos os chamados foram encontrados, avance para a **Fase C**. Caso contrário, reagende novo `schedule` (`1800` ou `3600`s) até o limite de tentativas.

## 5. Fase C — Execução Rápida via SYSAID REST API v1 + Sync em 1 `batch`
1. **Lançar Atividades + Solução + Status no SYSAID (~2s/chamado via `gerar-sysaid-ops.py exec-js` + `browser` `Model: "flash"`):**
   - Redija a **Solução** padronizada em PT-BR (`knowledge-base/sysaid-fluxo-atendimento.md`).
   - **Modo Semi-autônomo:** lance primeiro as atividades (se ainda não lançadas), pause exibindo o texto da `Solução` e peça 1 confirmação para gravar via `PUT /api/v1/sr/{id}` e definir o `Status` (`108` `Em Atendimento` ou `110` `Em Validação pelo Solicitante`).
   - **Modo 100% autônomo** *(ou após confirmação)*: gere o script pronto com `scripts/gerar-sysaid-ops.py exec-js` (agrupando múltiplos chamados em `{"tickets": [...]}`) e execute em **1 único `evaluate_script`** (nunca 2 `evaluate_script` simultâneos!) executando `POST /activity` + `PUT /sr/{id}` com `status: "110"` + `solution` + `GET /sr/{id}` para ler as 4 datas finais atualizadas.
2. **Sincronização final em `MonitorDeTarefas` (`gsheets mutate batch` sequencial):** gere os chunks com `scripts/gerar-sysaid-ops.py sync-sheets` e execute **1 chamada `gsheets mutate batch` por vez**, atualizando `Tarefas` (`B:F`, `H`) e `Atividades` (`B`) sem tocar em `N`, `Q`, `R`.

# Regras
- Responda sempre em **português do Brasil**.
- Nunca use `sleep` em shell para esperar — use sempre a ferramenta nativa `schedule`.
- Sempre prefira a API REST v1 do SYSAID (`evaluate_script`) e nunca encadeie comandos `gsheets` com `&&`.
- Nunca sobrescreva fórmulas (`N`, `Q`, `R`) nem execute comandos destrutivos na planilha.
- Em qualquer dúvida de casamento entre `999xxx` e chamado do SYSAID, ou se a sessão expirar, pause imediatamente e acione o usuário.

# Formato de Saída
- **Resumo do ciclo concluído:** commit(s), linha(s) em `MonitorDeTarefas` (`999xxx → ID SYSAID oficial`), postagem no Teams, Atividades lançadas via REST API v1 (`HTTP 200`), `Solução` gravada, `Status` final e as 4 datas finais sincronizadas.
