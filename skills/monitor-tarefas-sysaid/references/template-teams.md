# Padrão Oficial — Postagem Rápida no Microsoft Teams (Abertura de Chamados SYSAID)

## 1. Destino no Microsoft Teams Web
- **URL:** `https://teams.cloud.microsoft/`
- **Equipe:** `Desenvolvimento`
- **Canal:** `Comunicados`
- **Aba:** `Posts` / `Postagens`
- **Assunto (título da postagem):** `Criar chamados para SYSAID`
- **Menções obrigatórias (`@`):**
  - `@Adalberto Lamim da Silva` (`adalberto.lamim@fiocruz.br`)
  - `@Suellen da Silva Pinudo Gomes` (`suellen.pinudo@fiocruz.br`)

---

## 2. Template HTML da Mensagem
Gerado automaticamente por `scripts/gerar-payloads.py` em `<scratch>/payloads/teams_body.html`:

```html
<p>Favor criar o <strong>chamado/tarefa</strong> abaixo para GLPI ServiceDesk:</p>
<p><br></p>
<p><strong>Tarefa 01</strong><br>
<strong>Serviço/Atividade:</strong> Analisar, Criar e/ou Alterar Código/Scripts<br>
<strong>Título:</strong> &lt;Titulo&gt;<br>
<strong>Descrição detalhada:</strong> &lt;DescricaoDetalhadada&gt;</p>
```
*(Para 2+ tarefas, usa `os <strong>chamados/tarefas</strong>` e repete blocos `Tarefa 01`, `Tarefa 02`, ...)*

---

## 3. Procedimento Rápido no `/browser` (~15–20s em vez de 3+ minutos)

**Regra de velocidade:** NÃO digite o corpo linha por linha com `Ctrl+B` e evite múltiplos `take_snapshot` completos do DOM gigante do Teams! Use o fluxo híbrido abaixo:

1. **Selecionar aba já aberta:** chamar `list_pages`, localizar a aba `teams.cloud.microsoft` e selecionar com `select_page` (só abrir nova aba se não existir).
2. **Garantir canal e abrir compositor:**
   - Se já estiver em `Desenvolvimento | Comunicados`, clicar direto em **Start a post / Iniciar uma postagem**.
   - Se pedir login/MFA, pausar imediatamente e avisar o usuário.
3. **Preencher Assunto:** preencher o campo `Add a subject / Adicionar um assunto` com `Criar chamados para SYSAID`.
4. **Inserir apenas as 2 `@menções` reais no editor do corpo:**
   - Focar no editor `contenteditable` do corpo da mensagem.
   - Digitar `@Adalberto Lamim`, aguardar o popup de menção e pressionar `Enter` (ou clicar na opção **Adalberto Lamim da Silva**).
   - Pressionar `Shift+Enter`, digitar `@Suellen da Silva`, aguardar o popup e pressionar `Enter` (ou clicar em **Suellen da Silva Pinudo Gomes**).
   - Pressionar `Shift+Enter` duas vezes para abrir a linha abaixo das menções.
5. **Injetar TODO o corpo HTML formatado em 1 única chamada (`evaluate_script`):**
   - Com o cursor posicionado no editor após as 2 menções, executar **1 único `evaluate_script`** disparando um evento de colagem HTML (`ClipboardEvent('paste')` com `DataTransfer` contendo `text/html` e `text/plain` — com fallback para `document.execCommand('insertHTML', false, html)`) usando o conteúdo exato de `teams_body.html`:
     ```javascript
     (htmlContent, plainText) => {
       const editor = document.querySelector('[data-tid="ckeditor"] [contenteditable="true"], div[role="textbox"][contenteditable="true"]');
       if (!editor) return { ok: false, error: 'editor not found' };
       editor.focus();
       const dt = new DataTransfer();
       dt.setData('text/html', htmlContent);
       dt.setData('text/plain', plainText);
       const pasteEvent = new ClipboardEvent('paste', {
         clipboardData: dt,
         bubbles: true,
         cancelable: true
       });
       const handled = !editor.dispatchEvent(pasteEvent);
       if (!handled && !editor.innerText.includes('Favor criar')) {
         document.execCommand('insertHTML', false, htmlContent);
       }
       return {
         ok: editor.innerText.includes('Favor criar'),
         preview: editor.innerText.slice(0, 400)
       };
     }
     ```
   - Verificar imediatamente pelo retorno `{ ok: true, preview }` que as 2 menções + negrito + texto completo estão no compositor — sem precisar digitar centenas de caracteres nem gastar 15 turnos de snapshot!
6. **Trava de Segurança:**
   - **Modo padrão (rascunho com confirmação):** **NÃO clicar em Postar / Post**; retornar resumo + confirmação de que o rascunho está pronto e aguardar o "OK" do usuário para clicar em **Post**.
   - **Modo direto (somente se o usuário escolheu "Postar direto no Teams sem confirmação"):** clicar em **Post / Postar**, confirmar 1 única publicação no feed e encerrar.
