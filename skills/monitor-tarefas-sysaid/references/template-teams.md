# Padrão Oficial — Postagem no Microsoft Teams (Abertura de Chamados SYSAID)

## 1. Destino no Microsoft Teams Web
- **URL:** `https://teams.cloud.microsoft/`
- **Equipe:** `Desenvolvimento`
- **Canal:** `Comunicados`
- **Aba:** `Postagens`
- **Assunto (título da postagem):** `Criar chamados para SYSAID`
- **Menções obrigatórias (`@`):**
  - `@Adalberto Lamim da Silva`
  - `@Suellen da Silva Pinudo Gomes`

---

## 2. Template da Mensagem

### Para 1 tarefa
```text
@Adalberto Lamim da Silva
@Suellen da Silva Pinudo Gomes

Favor criar o chamado/tarefa abaixo para <ProjetoSimplificado>:

Tarefa 01
Serviço/Atividade: <ServicoAtividade>
Título: <Titulo>
Descrição detalhada: <DescricaoDetalhadada>
```

### Para 2 ou mais tarefas
```text
@Adalberto Lamim da Silva
@Suellen da Silva Pinudo Gomes

Favor criar os chamados/tarefas abaixo para <ProjetoSimplificado>:

Tarefa 01
Serviço/Atividade: <ServicoAtividade>
Título: <Titulo>
Descrição detalhada: <DescricaoDetalhadada>

Tarefa 02
Serviço/Atividade: <ServicoAtividade>
Título: <Titulo>
Descrição detalhada: <DescricaoDetalhadada>
```

### Formatação Visual (Negrito no Teams)
- **chamado/tarefa** (ou **chamados/tarefas**) em negrito.
- **Tarefa 01**, **Tarefa 02**, ... em negrito.
- Rótulos **Serviço/Atividade:**, **Título:** e **Descrição detalhada:** em negrito.
- `<ProjetoSimplificado>`: para `GLPI - Servicedesk`, escrever `GLPI ServiceDesk`; para `GLPI - Central de Ajuda Harpya`, escrever `GLPI Ajuda Harpya`.

---

## 3. Procedimento via Agente de Navegador (`/browser` + `chrome-devtools` MCP)
1. Listar abas abertas (`list_pages`) e selecionar a aba `https://teams.cloud.microsoft/` (ou abrir uma nova aba caso não esteja aberta).
2. Se o Teams pedir login/MFA, **pausar imediatamente** e avisar o usuário para autenticar na janela do Chrome.
3. Garantir que está em **Equipes → Desenvolvimento → Comunicados → Postagens**.
4. Clicar em **Iniciar uma postagem** (*Start a post*).
5. Preencher o campo de **Assunto** (*Add a subject*): `Criar chamados para SYSAID`.
6. No corpo da mensagem:
   - Digitar `@Adalberto Lamim` e selecionar **Adalberto Lamim da Silva** no autocomplete do Teams (para gerar menção real com notificação).
   - Quebrar linha, digitar `@Suellen da Silva` e selecionar **Suellen da Silva Pinudo Gomes** no autocomplete.
   - Inserir a linha de abertura (`Favor criar os chamados/tarefas abaixo para ...:`) e cada bloco `Tarefa NN` com negrito nos rótulos.
7. **TRAVA DE SEGURANÇA OBRIGATÓRIA:**
   - **NÃO clicar em Postar** automaticamente por padrão.
   - Capturar um snapshot/resumo do rascunho preenchido e pedir confirmação explícita do usuário ("Rascunho pronto no Teams — posso clicar em Postar?").
   - Só clicar em **Postar** após o "OK" do usuário (ou se o usuário tiver instruído explicitamente "pode postar direto sem confirmar").
8. Caso o usuário prefira apenas o texto (sem usar o navegador), entregar o bloco pronto em Markdown para copiar e colar.
