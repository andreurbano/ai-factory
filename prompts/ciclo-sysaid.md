---
description: Executa o ciclo autônomo completo pós-commit: lança Tarefas e Atividades em MonitorDeTarefas, posta no Teams, aguarda via timer (schedule) a criação no SYSAID, sincroniza IDs/datas, lança Atividades no SYSAID e preenche a Solução.
---

# Objetivo
Orquestrar de ponta a ponta o ciclo completo da skill `monitor-tarefas-sysaid` em uma única execução contínua (acompanhável pelo celular via **Antigravity Remote Control**):
**Git (`commit/push`) → `MonitorDeTarefas` (`999xxx`) → Postagem no Teams → Espera programada (`schedule`) pela abertura no SYSAID → Sincronização de IDs/datas → Lançamento de Atividades no SYSAID → Preenchimento da Solução + Re-sincronização final.**

# Passos Obrigatórios

## 1. Pré-leitura rápida (em paralelo)
- Leia `skills/monitor-tarefas-sysaid/SKILL.md`, `skills/monitor-tarefas-sysaid/references/schema-planilha.md`, `skills/monitor-tarefas-sysaid/references/template-teams.md`, `skills/monitor-tarefas-sysaid/references/sysaid-atividades-solucao.md` e a skill `gsheets`.
- Execute em paralelo:
  - `git status -sb` e `git log -n 20 --date=iso --oneline` no repositório atual.
  - 1 leitura das últimas linhas de `Tarefas!A:B` e `Atividades!A:C` em `MonitorDeTarefas` (`1Vxljabuwks5ScY-vXbDkNyewsEbazIGYB3dEeSvALWc`).

## 2. Configuração única via menus clicáveis (`ask_question`)
Colete em **uma única rodada** todos os parâmetros ainda não informados pelo usuário (usando o cache de `schema-planilha.md`):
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
   - `100% autônomo: executa todas as etapas até gravar Solução, mudar Status para Em Validação pelo Solicitante, responder NÃO ao modal KB e re-sincronizar as 4 datas finais`

## 3. Fase A — Git, Planilha e Microsoft Teams (execução imediata)
1. Se autorizado no passo 2, faça o commit padronizado (verificando ausência de segredos) e `git push`.
2. Monte `<scratch>/spec.json` com os commits do período (1 tarefa por commit, 8h úteis/dia, blocos redondos, sem almoço `12:00–13:00`, sem fins de semana/feriados) e gere os payloads com:
   ```bash
   python3 ~/ai-factory/skills/monitor-tarefas-sysaid/scripts/gerar-payloads.py \
     --input <scratch>/spec.json --out-dir <scratch>/payloads
   ```
3. Execute as 3 chamadas `gsheets`: `raw-batch` (`raw_batch_prepare.json`) → `batch` (`batch_write.json`) → `batch` (`batch_verify.json`).
4. Publique a solicitação de chamados no **Microsoft Teams Web** (`https://teams.cloud.microsoft/`, **Desenvolvimento → Comunicados**) usando o fluxo rápido de `template-teams.md` (2 `@menções` reais + injeção instantânea de `teams_body.html` via `evaluate_script`).

## 4. Fase B — Espera inteligente pela criação no SYSAID (via `schedule`)
1. **Nunca use `sleep` no shell.** Agende o timer nativo com a ferramenta `schedule` (`DurationSeconds: 3600` para 1h ou `7200` para 2h) passando no `Prompt` o resumo dos códigos provisórios (`999xxx`), hashes dos commits, títulos esperados e contador de tentativas (`tentativa 1/N`).
2. Ao acordar em cada tentativa:
   - Inspecione `https://centraldeservicos.fiocruz.br/` em modo somente leitura (`INCQS - Sistemas N2` e `#Listagem Completa`).
   - Se o SYSAID solicitar login/MFA/CAPTCHA, **pare imediatamente** e notifique o usuário (sem tentar burlar).
   - Case cada tarefa `999xxx` usando **hash do commit `(Commit: <hash>)` na descrição + título**. Se houver ambiguidade, **não adivinhe** — pause e pergunte ao usuário.
   - Se todos os chamados esperados foram encontrados, avance para a **Fase C**.
   - Se algum chamado ainda não existir e houver tentativas restantes, reagende novo `schedule` (`DurationSeconds: 1800` ou `3600`) mantendo o estado do que já foi localizado (ou processe os já encontrados e continue aguardando apenas os pendentes).
   - Se atingir o limite de tentativas sem encontrar os chamados, encerre a espera com relatório claro e oriente rodar `/atualizar-sysaid` quando forem abertos.

## 5. Fase C — Sincronização, Atividades, Solução e Re-sincronização Final
1. **Atualizar `MonitorDeTarefas` (1 `gsheets mutate batch`):** substituir `999xxx` pelo ID oficial do SYSAID em `Tarefas` (`B:F`, `H`) e em todas as linhas vinculadas de `Atividades` (`B`), sem tocar em `N`, `Q`, `R`.
2. **Lançar Atividades no SYSAID (`/browser`):** para cada chamado localizado (`SREdit.jsp?id=<ID>`), abrir aba **`Atividades`**, verificar anti-duplicidade, lançar todas as atividades da planilha (*jQuery UI DateTimePicker* `DD-MM-YYYY HH:MM:SS` + `Done` → `Descrição` → `Add Activity`), clicar em **`Aplicar`** e confirmar `Todas as atividades` + `Tempo total` pós-reload.
3. **Solução e Status:**
   - Redija a **Solução** padronizada em PT-BR (`knowledge-base/sysaid-fluxo-atendimento.md`).
   - **Modo Semi-autônomo:** pause exibindo o texto da `Solução` e peça 1 confirmação para gravar na aba `Solução` e mudar o `Status` (ex.: `Em Validação pelo Solicitante`).
   - **Modo 100% autônomo** *(ou após confirmação)*: grave na aba **`Solução`**, mude `Status` para `Em Validação pelo Solicitante`, clique em **`Aplicar`** e responda **`NÃO`** ao modal de Base de Conhecimento do SYSAID.
4. **Re-sincronização final obrigatória:** após o recarregamento do chamado salvo, releia no SYSAID os 4 campos atualizados (`Data de solicitação` → `DtSolicitacao`, `Data de modificação` → `DtModificao`, `Data de encerramento` → `DtEncerramento`, `Prazo de SLA` → `DtPrazoSLA`) + `Status` e atualize `MonitorDeTarefas` via `gsheets mutate batch`, validando `DuracaoTarefa` e `DuracaoTarefaTexto`.

# Regras
- Responda sempre em **português do Brasil**.
- Nunca use `sleep` em shell para esperar — use sempre a ferramenta nativa `schedule`.
- Nunca sobrescreva fórmulas (`N`, `Q`, `R`) nem execute comandos destrutivos na planilha.
- Em qualquer dúvida de casamento entre `999xxx` e chamado do SYSAID, ou se a sessão/login expirar, pause imediatamente e acione o usuário.
- Para ciclos longos de várias horas, recomende opcionalmente combinar com `/goal` se o usuário quiser máxima persistência.

# Formato de Saída
- **Resumo do ciclo concluído:** commit(s) processado(s), linha(s) em `MonitorDeTarefas` (`999xxx → ID SYSAID oficial`), postagem no Teams, Atividades lançadas no SYSAID (`Tempo total`), `Solução` gravada, `Status` final e as 4 datas finais re-sincronizadas na planilha.
