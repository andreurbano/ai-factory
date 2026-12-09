---
description: Sincroniza chamados do SYSAID com a planilha MonitorDeTarefas (substitui 999xxx pelos IDs oficiais e preenche datas/status), lança as Atividades na aba Atividades do SYSAID e redige/preenche a aba Solução.
---

# Objetivo
Executar o fluxo completo pós-abertura de chamados no SYSAID seguindo a skill `monitor-tarefas-sysaid`:
**SYSAID (`centraldeservicos.fiocruz.br`) ↔ Planilha `MonitorDeTarefas` (`Tarefas` + `Atividades`) → Lançamento de `Atividades` no SYSAID → Redação e preenchimento da aba `Solução`.**

# Passos Obrigatórios
1. **Carregar referências:** Leia `skills/monitor-tarefas-sysaid/SKILL.md`, `skills/monitor-tarefas-sysaid/references/schema-planilha.md`, `skills/monitor-tarefas-sysaid/references/sysaid-atividades-solucao.md` e a skill `gsheets`.
2. **Identificar tarefas provisórias (`999xxx`) e localizar chamados no SYSAID:**
   - Leia as tarefas pendentes/provisórias (`999xxx`) na aba `Tarefas` e suas atividades correspondentes em `Atividades` da planilha `MonitorDeTarefas` (`1Vxljabuwks5ScY-vXbDkNyewsEbazIGYB3dEeSvALWc`).
   - Se o usuário não passou os IDs/datas manualmente, use o subagente `browser` (em modo somente leitura) em `https://centraldeservicos.fiocruz.br/` para localizar os chamados correspondentes e extrair: `ID SYSAID`, `Status`, `DtSolicitacao`, `DtModificao`, `DtEncerramento` e `DtPrazoSLA`.
3. **Atualizar `MonitorDeTarefas` em 1 único `gsheets mutate batch`:**
   - Em `Tarefas`: atualizar `B` (`IdSYSAID`), `C:F` (datas no formato `dd/MM/yyyy HH:mm:ss`) e `H` (`Status` exato de `Tabelas!L2:L19`, ex.: `"Em Atendimento"`, `" Pendente"`, `"Em Validação pelo Solicitante"`).
   - Em `Atividades`: substituir `B` (`Id_Tarefa`) de **todas** as linhas vinculadas ao código `999xxx` pelo ID oficial.
   - Validar com `batch` read + `inspect-cell` que as datas são `DATE_TIME` reais, fórmulas `N`/`Q`/`R` foram preservadas e nenhuma atividade ficou órfã com `999xxx`.
4. **Confirmar ações no SYSAID via menus clicáveis (`ask_question`):**
   - Pergunte em uma única interação:
     1. **Quais chamados recebem lançamento de Atividades no SYSAID** (ex.: todos os localizados, um específico ou nenhum).
     2. **Aba Solução:** gerar texto pronto para revisar/copiar, preencher automaticamente na aba `Solução` após aprovação, ou não preencher agora.
     3. **Status no SYSAID:** manter o Status atual ou alterar (ex.: para `Em Validação pelo Solicitante`) sincronizando na planilha.
5. **Lançar Atividades no SYSAID (`/browser`):**
   - Para cada chamado aprovado (`SREdit.jsp?id=<ID>`), abra a aba **`Atividades`**, confira anti-duplicidade (`Todas as atividades`), adicione cada atividade via **`Novo`** (usando o *jQuery UI DateTimePicker* `DD-MM-YYYY HH:MM:SS` + `Done` para calcular `Total`, `Descrição`, `Usuário = Andre Urbano` e **`Add Activity`**).
   - Clique obrigatoriamente em **`Aplicar`** (ou **`Salvar`**) no topo do chamado e confirme pós-recarregamento que `Todas as atividades` e `Tempo total` persistiram.
6. **Redigir e (se aprovado) preencher a aba `Solução` + re-sincronizar datas pós-salvamento:**
   - Redija a **Solução** em português do Brasil seguindo o padrão de `knowledge-base/sysaid-fluxo-atendimento.md` (resumo da entrega, entregas realizadas em tópicos, evidências/commit/validações, total de horas registradas na aba Atividades e prontidão para validação).
   - Se o usuário aprovar o preenchimento direto no SYSAID, grave no campo **`Solução`** da aba **`Solução`**, ajuste o `Status` somente se autorizado e clique em **`Aplicar`**/`Salvar`.
   - Caso o SYSAID exiba o modal *"Deseja inserir detalhes do Registro de Serviço na base de conhecimentos/perguntas frequentes?"*, clique sempre em **`NÃO`** (salvo instrução contrária).
   - **Re-sincronização final obrigatória:** após o recarregamento do chamado salvo, releia os 4 campos de data exibidos no SYSAID (`Data de solicitação` → `DtSolicitacao`, `Data de modificação` → `DtModificao`, `Data de encerramento` → `DtEncerramento`, `Prazo de SLA` → `DtPrazoSLA`) + `Status` e atualize a linha correspondente em `MonitorDeTarefas` via `gsheets mutate batch`, validando o recálculo de `DuracaoTarefa` e `DuracaoTarefaTexto`.

# Regras
- Responda sempre em **português do Brasil**.
- Nunca sobrescreva fórmulas (`N`, `Q`, `R`) nem execute comandos destrutivos na planilha.
- Nunca altere o `Status` nem salve texto na aba `Solução` do SYSAID sem autorização explícita do usuário.
- Nunca inclua senhas, tokens ou dados sensíveis no texto da Solução.

# Formato de Saída
- Tabela do de/para atualizado em `MonitorDeTarefas` (`999xxx → ID SYSAID`, datas, status, linhas de `Atividades`).
- Resumo dos lançamentos persistidos no SYSAID (quantidade de atividades e `Tempo total` por chamado).
- Texto(s) da **Solução** pronto(s) para a aba `Solução` (ou confirmação de gravação no SYSAID).
