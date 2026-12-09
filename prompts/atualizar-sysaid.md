---
description: Substitui códigos provisórios (999xxx) pelos IDs oficiais do SYSAID na planilha MonitorDeTarefas (Tarefas e Atividades), preenche as datas exatas do chamado e atualiza o status.
---

# Objetivo
Executar a etapa de fechamento/atualização pós-SYSAID seguindo a skill `monitor-tarefas-sysaid`, sincronizando os números oficiais do SYSAID e as datas exatas entre as abas `Tarefas` e `Atividades`.

# Passos Obrigatórios
1. **Carregar referências:** Leia `skills/monitor-tarefas-sysaid/SKILL.md` e `skills/monitor-tarefas-sysaid/references/schema-planilha.md` (e a skill `gsheets`).
2. **Coletar ou validar os dados informados:**
   - Se o usuário ainda não passou o de/para, leia as tarefas com `IdSYSAID` na faixa `999xxx` (ou `Status` `" Pendente"`) na aba `Tarefas` e liste-as pedindo os números oficiais do SYSAID, datas (`DtSolicitacao`, `DtModificao`, `DtEncerramento`, `DtPrazoSLA`) e novo `Status`.
   - Caso o usuário já tenha colado a resposta da Suellen/SYSAID (ou pedido para ler direto da aba do Teams), extraia os IDs e confirme quaisquer campos faltantes.
3. **Localizar todas as referências nas duas abas:**
   - Encontre a linha exata de cada `999xxx` em `Tarefas` (coluna `B`).
   - Encontre **todas** as linhas correspondentes em `Atividades` onde `Id_Tarefa == 999xxx` (coluna `B`).
4. **Atualizar em lote via `gsheets mutate batch`:**
   - Em `Tarefas`: atualizar `B` (`IdSYSAID`), `C:F` (`DtSolicitacao`, `DtModificao`, `DtEncerramento`, `DtPrazoSLA`) no formato `dd/MM/yyyy HH:mm:ss`, e `H` (`Status`, usando valor exato de `Tabelas!L2:L19`, ex.: `"Em Validação pelo Solicitante"` ou `"Encerrado"`).
   - Em `Atividades`: atualizar `B` (`Id_Tarefa`) de todas as linhas da tarefa para o novo ID oficial do SYSAID.
   - **Nunca sobrescrever** `N`, `Q` ou `R` em `Tarefas`.
5. **Validar integridade:**
   - Reler as linhas alteradas de `Tarefas` e `Atividades` via `gsheets readonly read`.
   - Validar com `inspect-cell` que `C:F` foram armazenadas como `DATE_TIME` reais e que `N`, `Q` (`DuracaoTarefa`) e `R` (`DuracaoTarefaTexto`) recalcularam sem erro.
   - Confirmar que não restou nenhuma atividade órfã apontando para o código provisório substituído.

# Regras
- Responda sempre em **português do Brasil**.
- Nunca execute comandos destrutivos (`delete-rows`, `clear`) na planilha.
- Valide sempre que `Status` corresponde exatamente a uma opção de `Tabelas!L2:L19`.

# Formato de Saída
- Resumo do de/para aplicado (`999xxx → ID SYSAID oficial`), linhas atualizadas em `Tarefas` e quantidade de linhas atualizadas em `Atividades`.
- Datas gravadas, novo `Status` e resultado do cálculo de `DuracaoTarefaTexto`.
