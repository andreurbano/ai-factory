---
description: Lança Tarefas e Atividades na planilha MonitorDeTarefas (Google Sheets) a partir dos commits Git com seleção interativa (período, Projeto, Status e Serviço/Atividade) e prepara a postagem no Microsoft Teams.
---

# Objetivo
Executar o fluxo completo e **otimizado para máxima velocidade** da skill `monitor-tarefas-sysaid` com **mínima digitação na interface**:
**Seleção Interativa (`ask_question`) → `gerar-payloads.py` → 2 gravações no `MonitorDeTarefas` → Postagem rápida no Microsoft Teams Web (2 `@menções` + colagem HTML em 1 passo).**

# Passos Obrigatórios
1. **Carregar referências e estado atual (em paralelo, sem reler `Tabelas`):**
   - Leia `skills/monitor-tarefas-sysaid/SKILL.md`, `skills/monitor-tarefas-sysaid/references/schema-planilha.md` (já contém o cache completo de `Tabelas`), `skills/monitor-tarefas-sysaid/references/template-teams.md` e a skill `gsheets`.
   - Execute em paralelo:
     - `git log -n 20 --date=iso --oneline` no repositório atual.
     - **1 única chamada** de leitura das últimas linhas de `Tarefas!A:B` e `Atividades!A:C` em `MonitorDeTarefas` (`1Vxljabuwks5ScY-vXbDkNyewsEbazIGYB3dEeSvALWc`) para obter última linha/ID, maior `999xxx` e última data lançada.
2. **Coleta interativa via menus clicáveis (`ask_question`) — 1 única tela:**
   - Para qualquer parâmetro ainda não informado pelo usuário, chame `ask_question` usando as listas em cache de `schema-planilha.md` (sempre com `(Recommended)` na opção padrão/inferida):
     1. **Período da Jornada (Data Início → Data Final):** atalhos clicáveis já calculados (ex.: próximo dia útil após a última atividade até hoje `17:00`, hoje `08:00–17:00`, etc.) + opção `Informar Data Início e Data Final manualmente` (que solicita `Data Início: DD/MM/AAAA HH:MM` e `Data Final: DD/MM/AAAA HH:MM`).
     2. **Projeto** (`GLPI - Servicedesk`, `GLPI - Central de Ajuda Harpya`, `GLPI - APROJ`, `GLPI - STA`, `Harpya`, `Portal INCQS - Projeto/Sustentação`).
     3. **Status** (`Pendente`, `Em Atendimento`, `Em Validação pelo Solicitante`, `Encerrado`).
     4. **Serviço/Atividade** (lista completa de `schema-planilha.md`, padrão `Analisar, Criar e/ou Alterar Código/Scripts`).
     5. **Ação no Microsoft Teams:**
        - `(Recommended) Montar rascunho no Teams e pedir confirmação antes de postar`
        - `Postar direto no Teams sem confirmação`
        - `Apenas gravar na planilha (não abrir Teams)`
3. **Coletar commits e gerar payloads com `scripts/gerar-payloads.py`:**
   - Rode `git log --reverse --stat --date=iso` para os commits do período (1 tarefa por commit).
   - Escreva `<scratch>/spec.json` (respeitando 8h úteis/dia, blocos redondos, sem almoço `12:00–13:00`, sem fins de semana/feriados) e execute:
     ```bash
     python3 ~/ai-factory/skills/monitor-tarefas-sysaid/scripts/gerar-payloads.py \
       --input <scratch>/spec.json --out-dir <scratch>/payloads
     ```
4. **Gravar e verificar na planilha em chunks `<= 1,1 KB` (sequencial, 1 chamada `gsheets` por vez):**
   - **Passo 1:** `gsheets mutate raw-batch 1Vxljabuwks5ScY-vXbDkNyewsEbazIGYB3dEeSvALWc -f <scratch>/payloads/raw_batch_prepare.json` *(copia linha-molde de `Tarefas` + formatação de `Atividades` juntos)*.
   - **Passo 2:** executar **1 chamada `gsheets mutate batch` por vez** para cada chunk `batch_write_01.json`, `batch_write_02.json`, ... gerado pelo `gerar-payloads.py` *(nunca encadear com `&&` nem disparar vários `gsheets` em paralelo, evitando timeout de 30s no handshake do sandbox do plugin)*.
   - **Passo 3:** verificar com `readonly read` as linhas gravadas em `Tarefas` (fórmulas `N`, `Q`, `R`) e `Atividades`.
5. **Postagem rápida no Microsoft Teams Web (`/browser` com `Model: "flash"`):**
   - Invoque o subagente `browser` usando **`Model: "flash"`** passando o HTML exato gerado em `<scratch>/payloads/teams_body.html` e instrua seguir o fluxo híbrido rápido de `template-teams.md`:
     - Selecionar aba `teams.cloud.microsoft` (`Desenvolvimento → Comunicados`).
     - Preencher Assunto `Criar chamados para SYSAID`.
     - Digitar apenas as **2 `@menções` reais** (`@Adalberto Lamim da Silva` e `@Suellen da Silva Pinudo Gomes`).
     - **Injetar todo o corpo formatado de `teams_body.html` em 1 única chamada `evaluate_script`** (zero digitação linha a linha!).
     - Parar antes de clicar em Postar (salvo se o usuário escolheu `Postar direto no Teams sem confirmação`).

# Regras
- Responda sempre em **português do Brasil**.
- Nunca sobrescreva fórmulas (`N`, `Q`, `R`) nem execute comandos destrutivos na planilha.
- Nunca clique em **Postar** no Teams sem autorização explícita.

# Formato de Saída
- Tabela resumo das **Tarefas** gravadas (linha, `Id`, `IdSYSAID`, commit, período).
- Tabela resumo das **Atividades** gravadas (linha, `Id`, `Id_Tarefa`, data, horário, descrição).
- Status da postagem/rascunho no **Microsoft Teams** (e confirmação para publicar, quando aplicável).
