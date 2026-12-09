# Fluxo Institucional SYSAID — Chamados, Atividades e Solução

Convenções operacionais para acompanhamento, lançamento de horas (Atividades) e redação da Solução de chamados no SYSAID institucional da Fiocruz/INCQS.

## Ambiente e Acesso
- **Portal SYSAID:** `https://centraldeservicos.fiocruz.br/`
- **URL direta do chamado:** `https://centraldeservicos.fiocruz.br/SREdit.jsp?id=<ID>&fromId=List&isFromAll=true`
- **Visão padrão da equipe:** `INCQS - Sistemas N2` (Unidade: `INCQS`, Categoria: `Sistemas Corporativos Cogetic > Suporte e Sustentação em Sistema`).
- **Conexão via Chrome no WSL (`/browser`):** abrir `google-chrome &` no perfil padrão (sem `--user-data-dir`) e marcar o checkbox em `chrome://inspect/#remote-debugging` (gera `/home/urbano/.config/google-chrome/DevToolsActivePort`).

## Ciclo de Vida do Chamado
1. **Abertura via Teams (`Desenvolvimento → Comunicados`):** solicitação formal com assunto `Criar chamados para SYSAID`, mencionando `@Adalberto Lamim da Silva` e `@Suellen da Silva Pinudo Gomes`. Enquanto aguarda abertura, a planilha `MonitorDeTarefas` usa códigos provisórios numéricos `999xxx`.
2. **Sincronização Planilha ↔ SYSAID:** ao criar o chamado no SYSAID, substituir `999xxx` pelo ID oficial nas abas `Tarefas` e `Atividades` de `MonitorDeTarefas`, trazendo exatamente `DtSolicitacao`, `DtModificao`, `DtEncerramento`, `DtPrazoSLA` e `Status`.
3. **Lançamento de Atividades no SYSAID (Aba `Atividades`):**
   - Sempre conferir se já existem atividades lançadas para evitar duplicidade.
   - Campos: `Hora inicial` e `Hora final` no formato `DD-MM-YYYY HH:MM:SS` (usando o *jQuery UI DateTimePicker* + `Done` para calcular `Total` automaticamente), `Descrição`, `Usuário` (`Andre Urbano`) e botão **`Add Activity`**.
   - **Regra obrigatória de persistência:** após adicionar todas as atividades com `Add Activity`, clicar em **`Aplicar`** ou **`Salvar`** no topo do chamado e confirmar o `Tempo total` após recarregamento.
4. **Redação da Solução (Aba `Solução`):**
   - Preencher o campo **`Solução`** com texto claro, objetivo, em **português do Brasil** e pronto para validação do solicitante e auditoria técnica.
   - Estrutura padrão recomendada:
     1. **Resumo da entrega:** o que foi concluído/implementado de forma direta.
     2. **Principais entregas realizadas:** lista objetiva em tópicos (artefatos, scripts, configurações, documentos).
     3. **Validação e evidências:** testes executados, referência de commit/repositório e total de horas registradas na aba Atividades.
     4. **Status / Próximo passo:** indicar prontidão para validação pelo solicitante (ou observações de homologação/produção).
   - **Segurança:** nunca incluir senhas, tokens, chaves privadas ou dados pessoais sensíveis (PII) no texto da Solução.
5. **Encerramento / Validação e Re-sincronização Pós-Salvamento:**
   - Somente alterar o `Status` (ex.: para `Em Validação pelo Solicitante` ou `Encerrado`) mediante confirmação explícita do responsável pelo chamado.
   - Ao alterar o `Status` para `Em Validação pelo Solicitante` e salvar, o SYSAID exibe o modal *"Deseja inserir detalhes do Registro de Serviço na base de conhecimentos/perguntas frequentes?"*: responder sempre **`NÃO`** (salvo orientação expressa em contrário).
   - **Regra obrigatória pós-salvamento:** após salvar a `Solução` e/ou alteração de `Status`, o SYSAID atualiza automaticamente **`Data de modificação`** e preenche **`Data de encerramento`** (quando entra em `Em Validação pelo Solicitante`/`Encerrado`). Sempre reler e re-sincronizar os 4 campos (`Data de solicitação` → `DtSolicitacao`, `Data de modificação` → `DtModificao`, `Data de encerramento` → `DtEncerramento`, `Prazo de SLA` → `DtPrazoSLA`) + `Status` na planilha `MonitorDeTarefas`.
