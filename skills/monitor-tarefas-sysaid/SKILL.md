---
name: monitor-tarefas-sysaid
description: Automação ponta a ponta de controle de tarefas e horas a partir de commits Git: cria Tarefas e Atividades na planilha Google Sheets MonitorDeTarefas (via gsheets), prepara a postagem de abertura de chamados SYSAID no Microsoft Teams Web (via /browser), atualiza os IDs provisórios pelos números oficiais do SYSAID, lança as Atividades no SYSAID e redige/preenche a aba Solução. USE QUANDO o usuário pedir para lançar tarefas/atividades a partir de commits, atualizar a planilha MonitorDeTarefas, postar pedido de chamados SYSAID no Teams, substituir códigos provisórios (999xxx) por IDs oficiais do SYSAID, lançar atividades no SYSAID ou escrever/preencher a Solução de um chamado no SYSAID. NÃO USE para criar scripts operacionais do GLPI (use glpi-10-018) ou migração GLPI 12 (use glpi-12-migracao-plugins).
---

# Objetivo
Automatizar o ciclo completo de registro e fechamento de entregas de desenvolvimento com **máxima velocidade e integridade**:
**Commits Git → Planilha Google Sheets `MonitorDeTarefas` (`Tarefas` + `Atividades`) → Postagem no Microsoft Teams (`Desenvolvimento → Comunicados`) → Sincronização SYSAID + Lançamento de Atividades + Preenchimento da Solução.**

## Pré-requisitos do Ambiente
- **Google Sheets:** plugin `gsheets` conectado (`gsheets --version`). Ler a skill `gsheets` antes de executar mutações.
- **Chrome DevTools (`/browser`):** Chrome aberto no perfil padrão com `chrome://inspect/#remote-debugging` ativado (`/home/urbano/.config/google-chrome/DevToolsActivePort`), logado em `https://teams.cloud.microsoft/` e/ou `https://centraldeservicos.fiocruz.br/`.

## Carregamento Progressivo (Progressive Disclosure)
- Cache de `Tabelas`, schema completo e pipeline rápido em 2 gravações: [references/schema-planilha.md](./references/schema-planilha.md)
- Padrão rápido do Microsoft Teams (2 `@menções` + colagem HTML em 1 passo): [references/template-teams.md](./references/template-teams.md)
- Guia operacional do SYSAID (leitura de chamados, aba `Atividades` e aba `Solução`): [references/sysaid-atividades-solucao.md](./references/sysaid-atividades-solucao.md)
- Regras institucionais do SYSAID (Base de Conhecimento sincronizada): [references/kb/sysaid-fluxo-atendimento.md](./references/kb/sysaid-fluxo-atendimento.md)
- Gerador local de payloads validados (`raw_batch_prepare.json`, `batch_write.json`, `batch_verify.json`, `teams_body.html`): [scripts/gerar-payloads.py](./scripts/gerar-payloads.py)

## Regras de Negócio Obrigatórias
1. **Granularidade:** criar sempre **1 tarefa na aba `Tarefas` para cada commit** do período (em ordem cronológica).
2. **Código provisório (`IdSYSAID`):** quando ainda não houver chamado no SYSAID, usar código **numérico** sequencial na faixa `999xxx` (maior `999xxx` existente + 1; se não houver, `999001`). Nunca usar texto.
3. **Datas de controle SYSAID (`C:F`):** deixar `DtSolicitacao`, `DtModificao`, `DtEncerramento` e `DtPrazoSLA` **em branco** quando o chamado ainda for provisório.
4. **Classificação padrão (`Tarefas`):** usar o cache de `Tabelas` em `references/schema-planilha.md` (para `Pendente`, gravar `" Pendente"` — `gerar-payloads.py` normaliza automaticamente).
5. **Regras de horário (`Atividades`):** jornada **08:00–17:00**, **sem almoço 12:00–13:00** (**8h úteis/dia**), horas redondas (preferência por blocos de 2h), pulando sábados, domingos e feriados 2026. Vincular `Atividades.Id_Tarefa` ao `Tarefas.IdSYSAID`.
6. **Performance e integridade no Google Sheets:**
   - Sempre usar `scripts/gerar-payloads.py` no lançamento inicial (`1 raw-batch` + `1 batch` de escrita + `1 batch` de verificação).
   - **Nunca sobrescrever** `N`, `Q` e `R` em `Tarefas` nem executar comandos destrutivos (`delete-sheet`, `delete-rows`, `clear`).
7. **Segurança no Microsoft Teams e no SYSAID:**
   - No **Teams**, digitar apenas as **2 `@menções` reais** e injetar `teams_body.html` em 1 passo; pausar antes de **Postar** salvo autorização explícita.
   - No **SYSAID**, conferir anti-duplicidade antes de lançar atividades, clicar em **`Aplicar`**/`Salvar` para persistir, **nunca alterar `Status`** sem aprovação do usuário e sempre apresentar/confirmar o texto da **Solução** antes de gravar na aba `Solução`.

## Fluxo 1 — Lançamento Rápido (`/lancar-tarefas`)
1. **Coleta inicial em paralelo:** `git log -n 20 --date=iso --oneline` + 1 leitura das últimas linhas de `Tarefas!A:B` e `Atividades!A:C` (sem reler `Tabelas`).
2. **Seleção interativa (`ask_question`):** Período, Projeto, Status, Serviço/Atividade e ação no Teams.
3. **Gerar payloads localmente:** montar `<scratch>/spec.json` e rodar `scripts/gerar-payloads.py`.
4. **Gravar e validar em 3 chamadas `gsheets`:** `raw-batch` → `batch` escrita → `batch` verificação.
5. **Postagem rápida no Teams (`/browser`):** assunto + 2 `@menções` reais + injeção de `teams_body.html` via `evaluate_script`.

## Fluxo 2 — Fechamento e Integração SYSAID (`/atualizar-sysaid`)
1. **Ler chamados no SYSAID (`/browser`) ou receber de/para manual:** obter ID oficial, `DtSolicitacao`, `DtModificao`, `DtEncerramento`, `DtPrazoSLA` e `Status` de cada tarefa `999xxx`.
2. **Atualizar `MonitorDeTarefas` em 1 `gsheets mutate batch`:** substituir `999xxx` pelo ID oficial em `Tarefas` (`B:F`, `H`) e em todas as linhas vinculadas de `Atividades` (`B`), sem tocar em `N`, `Q`, `R`.
3. **Confirmar ações no SYSAID (`ask_question`):** perguntar quais chamados devem receber lançamento de **Atividades**, se deve preencher a aba **Solução** e se o **Status** deve ser mantido ou alterado (ex.: `Em Validação pelo Solicitante`).
4. **Lançar Atividades no SYSAID (`/browser`):** seguir [references/sysaid-atividades-solucao.md](./references/sysaid-atividades-solucao.md) (`Novo` → *jQuery UI DateTimePicker* `DD-MM-YYYY HH:MM:SS` → `Add Activity` → **`Aplicar`** → verificar `Tempo total` pós-reload).
5. **Redigir e preencher a `Solução` + re-sincronizar datas:** gerar o texto técnico padronizado em PT-BR (entregas, evidências/commits, horas registradas e prontidão para validação), apresentar ao usuário e, após aprovação, gravar na aba **`Solução`** + **`Aplicar`** (respondendo **`NÃO`** ao popup de base de conhecimento do SYSAID quando mudar para `Em Validação pelo Solicitante`). Em seguida, reler os 4 campos atualizados no SYSAID (`Data de solicitação`, `Data de modificação`, `Data de encerramento` e `Prazo de SLA`) + `Status` e re-sincronizar na planilha `MonitorDeTarefas`.

## Fluxo 3 — Ciclo Autônomo Completo (`/ciclo-sysaid`)
Encadeia os Fluxos 1 e 2 em uma única execução contínua (acompanhável pelo celular via Antigravity Remote Control):
1. Coleta opções em 1 única tela (`ask_question`), incluindo intervalo de espera e modo **Semi-autônomo** vs **100% autônomo**.
2. Executa `commit/push` (se solicitado), grava `MonitorDeTarefas` (`gerar-payloads.py` + 3 chamadas `gsheets`) e publica a solicitação no Teams.
3. Usa a ferramenta nativa **`schedule`** (nunca `sleep`) para aguardar 1h–2h e verificar periodicamente o SYSAID até localizar os chamados criados pela equipe (casando por hash do commit + título).
4. Executa automaticamente o Fluxo 2 completo (sincronização da planilha, lançamento de Atividades no SYSAID, Solução, `Status` e re-sincronização final das 4 datas), pausando imediatamente em caso de login/MFA expirado ou ambiguidade.
