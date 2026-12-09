# Guia Operacional — SYSAID (`Atividades` e `Solução` via `/browser`)

Procedimento validado para inspecionar chamados, lançar **Atividades** e preencher a aba **Solução** em `https://centraldeservicos.fiocruz.br/`.

---

## 1. Pré-requisito de Conexão no Chrome (WSL)
- O agente `/browser` conecta via `/home/urbano/.config/google-chrome/DevToolsActivePort`.
- Se ocorrer erro de conexão (`DevToolsActivePort` ausente ou `404` na porta `9222`), orientar o usuário a:
  1. Fechar instâncias abertas com `--user-data-dir` customizado;
  2. Abrir `google-chrome &` no perfil padrão;
  3. Marcar *"Allow remote debugging for this browser instance"* em `chrome://inspect/#remote-debugging` e manter `https://centraldeservicos.fiocruz.br/` logado.

---

## 2. Leitura de Chamados e Sincronização com `MonitorDeTarefas`
1. Abrir/selecionar a aba `https://centraldeservicos.fiocruz.br/` (visão `INCQS - Sistemas N2`, filtro `Especialista atribuído: Andre Urbano`, ou busca em `#Listagem Completa`).
2. Localizar cada chamado pendente pelo título correspondente às tarefas `999xxx` de `MonitorDeTarefas`.
3. Abrir `https://centraldeservicos.fiocruz.br/SREdit.jsp?id=<ID>&fromId=List&isFromAll=true` (conteúdo renderizado dentro de um `<iframe>`) e extrair:
   - **ID SYSAID**
   - **Status** (ex.: `Em Atendimento`, `Pendente`, `Em Validação pelo Solicitante`, `Encerrado` — lembrar que `Pendente` na planilha usa `" Pendente"` de `Tabelas!L16`)
   - **Data de solicitação** (`DtSolicitacao`)
   - **Data de modificação** (`DtModificao`)
   - **Data de encerramento** (`DtEncerramento`, se preenchida)
   - **Prazo de SLA** (`DtPrazoSLA`)
4. Atualizar `MonitorDeTarefas` em **1 único `gsheets mutate batch`** (colunas `B:F` e `H` em `Tarefas` + coluna `B` de todas as linhas correspondentes em `Atividades`).

---

## 3. Lançamento de Atividades na Aba `Atividades`
1. Na página do chamado (`SREdit.jsp?id=<ID>`), clicar na aba **`Atividades`**.
2. **Verificação anti-duplicidade obrigatória:** conferir o contador `Todas as atividades <N>` e `Tempo total`. Se já houver atividades lançadas, comparar datas/descrições antes de adicionar qualquer item novo.
3. Para cada atividade da planilha `MonitorDeTarefas` vinculada ao chamado:
   - Clicar no botão **`Novo`**.
   - Preencher **`Hora inicial`** e **`Hora final`** no formato **`DD-MM-YYYY HH:MM:SS`**:
     - **Atenção:** os campos usam *jQuery UI DateTimePicker*. Selecionar data/hora/minuto pelo picker e clicar em **`Done`** (ou disparar o fluxo do picker) para garantir que o campo **`Total`** seja calculado automaticamente (ex.: `02:00`).
   - Preencher **`Descrição`** (`textarea`) com o texto exato da coluna `D` da aba `Atividades`.
   - Confirmar que **`Usuário`** está como **`Andre Urbano`**.
   - Clicar em **`Add Activity`**.
4. **Persistência obrigatória:** após adicionar todas as atividades do chamado:
   - Conferir `Tempo total: (<N> Atividades)` = soma esperada (ex.: `08:00`).
   - Clicar em **`Aplicar`** (ou **`Salvar`**) no topo do chamado **sem alterar o `Status`**, salvo autorização explícita do usuário.
   - Confirmar após o recarregamento que `Aplicar`/`Salvar` voltaram a ficar desabilitados e que `Todas as atividades <N>` + `Tempo total` permaneceram gravados.

---

## 4. Redação e Preenchimento da Aba `Solução`

### Padrão de Redação do Texto da Solução
Gerar o texto a partir dos commits Git e das atividades realizadas, sempre em **português do Brasil**, objetivo, auditável e sem segredos:

```text
Demanda concluída conforme solicitado.

Entregas realizadas:
- <Entrega técnica 1 com arquivos/componentes principais>
- <Entrega técnica 2>
- <Entrega técnica 3>

Validação e evidências:
- <Testes/validações executadas (ex.: ./validate.sh, ./setup.sh, testes funcionais)>
- Repositório/Commit: <repositorio> (<hash-curto>)
- Horas registradas na aba Atividades: <total> (<N> atividades em <data(s)>).

Disponível para validação pelo solicitante.
```

### Preenchimento no SYSAID (com trava de segurança)
1. **Sempre apresentar o texto proposto ao usuário** (ou confirmar via `ask_question`) antes de salvar no campo **`Solução`** do SYSAID.
2. Após aprovação:
   - Abrir a aba **`Solução`** no chamado (`SREdit.jsp?id=<ID>`).
   - Preencher o campo **`Solução`** (verificando se já existe texto prévio para não sobrescrever informação importante sem avisar).
   - Somente alterar o **`Status`** (ex.: para `Em Validação pelo Solicitante` ou `Em Atendimento`) se o usuário tiver aprovado explicitamente.
   - Clicar em **`Aplicar`** / **`Salvar`**:
     - **Popup de Base de Conhecimento do SYSAID:** ao mudar o `Status` para `Em Validação pelo Solicitante`, o SYSAID exibe o modal *"Deseja inserir detalhes do Registro de Serviço na base de conhecimentos/perguntas frequentes?"* — clicar sempre em **`NÃO`** (salvo instrução contrária).
   - **Re-sincronização obrigatória pós-reload:** após o recarregamento confirmar a persistência da `Solução` e do novo `Status`, ler novamente os 4 campos exatos exibidos no chamado (`Data de solicitação`, `Data de modificação`, `Data de encerramento` — preenchida automaticamente pelo SYSAID ao entrar em validação/encerramento — e `Prazo de SLA`) e atualizar `Tarefas` (`C:F` e `H`) em `MonitorDeTarefas` via `gsheets mutate batch`, garantindo o recálculo de `DuracaoTarefa` e `DuracaoTarefaTexto`.
