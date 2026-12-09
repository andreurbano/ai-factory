---
description: Lança Tarefas e Atividades na planilha MonitorDeTarefas (Google Sheets) a partir dos commits Git com seleção interativa (período, Projeto, Status e Serviço/Atividade) e prepara a postagem no Microsoft Teams.
---

# Objetivo
Executar o fluxo completo e automatizado da skill `monitor-tarefas-sysaid` com **mínima digitação na interface**:
**Seleção Interativa (`ask_question`) → Commits Git → Planilha `MonitorDeTarefas` (`Tarefas` + `Atividades`) → Rascunho de postagem no Microsoft Teams (`Desenvolvimento → Comunicados`).**

# Passos Obrigatórios
1. **Carregar referências e contexto prévio (sem perguntar ainda):**
   - Leia `skills/monitor-tarefas-sysaid/SKILL.md`, `skills/monitor-tarefas-sysaid/references/schema-planilha.md`, `skills/monitor-tarefas-sysaid/references/template-teams.md` e a skill `gsheets`.
   - Consulte em paralelo:
     - Últimas linhas de `Tarefas` e `Atividades` em `MonitorDeTarefas` (`1Vxljabuwks5ScY-vXbDkNyewsEbazIGYB3dEeSvALWc`) para identificar a **última data já lançada** e o próximo `Id` / `999xxx`.
     - Listas oficiais da aba `Tabelas` (`Projetos` em `S2:S7`, `Status SYSAID` em `L2:L19`, `Serviços/Atividades` em `P2:P12` e feriados em `H2:I19`).
     - Commits recentes do repositório atual (`git log -n 20 --date=iso --oneline`).
2. **Coleta interativa via menus clicáveis (`ask_question`) — sem precisar digitar:**
   - Para qualquer parâmetro ainda não informado pelo usuário, chame a ferramenta **`ask_question`** apresentando seletores clicáveis (colocando sempre a opção padrão/inferida em primeiro com `(Recommended)`):
     1. **Período da Jornada (Data Início → Data Final):**
        - Calcule opções prontas e clicáveis com base na última data lançada na planilha, nos commits pendentes e na data atual (ex.: `(Recommended) <próximo dia útil pós-planilha> 08:00 até <hoje> 17:00`, `<hoje> 08:00 até <hoje> 17:00`, `<ontem útil> 08:00 até <hoje> 17:00`, `Informar Data Início e Data Final manualmente`).
        - Se o usuário selecionar **"Informar Data Início e Data Final manualmente"** (e não preencher no campo `Other`), peça em seguida no formato exato de dois campos:
          ```text
          Data Início: DD/MM/AAAA HH:MM
          Data Final: DD/MM/AAAA HH:MM
          ```
     2. **Projeto** *(lista carregada de `Tabelas!S2:S7`, com o projeto inferido pelo repositório atual em primeiro como `(Recommended)` — ex.: `GLPI - Servicedesk`)*.
     3. **Status** *(principais opções de `Tabelas!L2:L19`: `(Recommended) Pendente`, `Em Atendimento`, `Em Validação pelo Solicitante`, `Encerrado` — ao gravar `Pendente`, converter automaticamente para `" Pendente"` conforme `Tabelas!L16`)*.
     4. **Serviço/Atividade** *(lista carregada de `Tabelas!P2:P12`, com `(Recommended) Analisar, Criar e/ou Alterar Código/Scripts` em primeiro)*.
     5. **Postagem no Microsoft Teams:**
        - `(Recommended) Montar rascunho no Teams e pedir confirmação antes de postar`
        - `Postar direto no Teams sem confirmação`
        - `Apenas gravar na planilha (não abrir Teams)`
3. **Filtrar e confirmar commits do período:**
   - Liste em ordem cronológica (`git log --reverse --stat --date=iso`) os commits correspondentes ao período selecionado (e pergunte rapidamente apenas se não houver commits no intervalo ou se o usuário quiser incluir outro repositório).
4. **Gravar `Tarefas` (1 tarefa por commit):**
   - Duplique a linha-molde (`PASTE_NORMAL`) para preservar fórmulas (`N`, `Q`, `R`) e validações.
   - Grave `A:M` e `P` (`"Sim"`) com os valores selecionados pelo usuário (`Projeto`, `Status` respeitando `" Pendente"` de `Tabelas!L16`, `ServicoAtividade`), `IdSYSAID` provisório `999xxx` sequencial e `C:F` em branco (se provisório).
5. **Gravar `Atividades` (8h úteis/dia, blocos redondos, sem almoço 12:00–13:00):**
   - Distribua as horas úteis do período entre as tarefas pulando sábados, domingos e feriados de `Tabelas!H2:I19`.
   - Vincule `Id_Tarefa` ao `IdSYSAID` provisório correspondente, grave via `gsheets mutate batch`, aplique `PASTE_FORMAT` via `raw-batch` e valide `DATE`/`DATE_TIME` com `inspect-cell`.
6. **Preparar postagem no Microsoft Teams Web (`/browser`):**
   - Conforme a escolha feita no passo 2, acione o subagente `browser` na aba `https://teams.cloud.microsoft/` → **Desenvolvimento → Comunicados → Postagens**, preencha assunto, `@menções` reais (`@Adalberto Lamim da Silva` e `@Suellen da Silva Pinudo Gomes`) e os blocos `Tarefa NN`.
   - **Pare antes de clicar em Postar** e peça confirmação, salvo se o usuário tiver selecionado `Postar direto no Teams sem confirmação`.

# Regras
- Responda sempre em **português do Brasil**.
- Sempre prefira a ferramenta `ask_question` para coletar `Período`, `Projeto`, `Status`, `ServicoAtividade` e ação no `Teams`, reduzindo a digitação do usuário ao mínimo.
- Nunca sobrescreva fórmulas (`N`, `Q`, `R`) nem execute comandos destrutivos na planilha.
- Nunca clique em **Postar** no Teams sem autorização explícita.

# Formato de Saída
- Tabela resumo das **Tarefas** gravadas (linha, `Id`, `IdSYSAID`, commit, período).
- Tabela resumo das **Atividades** gravadas (linha, `Id`, `Id_Tarefa`, data, horário, descrição).
- Status do rascunho no **Microsoft Teams** (e confirmação para publicar, quando aplicável).
