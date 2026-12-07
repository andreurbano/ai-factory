# Formulários (Formcreator → Forms Nativo) e Plugin Fields

---

## 1. Regra de Ouro da Transição de Formulários

| Ambiente | Tecnologia de Formulários | Como Atuar |
| :--- | :--- | :--- |
| **GLPI 10.0.18 (Origem)** | Plugin **Formcreator** (`>= 2.13.10`) | Manter/preparar formulários existentes, normalizar estrutura, exportar JSONs como backup e evitar criar dependências frágeis fora do padrão que dificultem a migração. |
| **Transição (Migração)** | Rotina nativa CLI / **Formcreator `3.0.0` (Migration Tool)** | Ferramenta **exclusivamente transitória** para migrar dados das tabelas `glpi_plugin_formcreator_*` para o módulo nativo **Forms**. Remover ao concluir e validar. |
| **GLPI 12.0.3 (Destino)** | Módulo Nativo **Forms** (`Administração > Forms`) | **Todo novo formulário no GLPI 12 deve ser criado no módulo nativo Forms.** Não tentar forçar a instalação do Formcreator `2.x` no GLPI 12. |

> **Alerta ao usuário:** sempre sinalizar claramente essa mudança quando o usuário pedir para criar formulários no GLPI 12 citando "Formcreator", orientando o uso do módulo nativo **Forms**.

---

## 2. Boas Práticas de Design de Formulários (Formcreator 10.x e Forms Nativo 12.x)

### Estrutura Mínima a Documentar Antes de Criar
- **Identificação:** nome claro e padronizado com sigla do departamento/entidade (ex.: `[ATPI] Solicitação de Projeto` ou convenção da organização).
- **Escopo e Acesso:** Entidade dona, `is_recursive`, Categoria de formulário, Perfis/Grupos com permissão de acesso e validadores (quando houver aprovação).
- **Estrutura Interna:** Seções lógicas → Perguntas (tipo, obrigatoriedade, texto de ajuda, valor padrão) → Condições de exibição.
- **Destinos (Targets):** Chamado, Mudança ou Problema — título dinâmico, descrição montada com as respostas/tags das perguntas, categoria ITIL, tipo (Incidente/Requisição), urgência, grupo técnico atribuído e SLA/regras.

### Padrões de Qualidade
1. **Um formulário por processo:** evitar formulários monolíticos com dezenas de ramificações condicionais.
2. **Condições simples e testáveis:** evitar cadeias condicionais profundas (A → B → C → D) que dificultam manutenção e migração.
3. **Distinguir configuração de dados operacionais:** nunca misturar tabelas de definição do formulário com tabelas de respostas submetidas (`FormAnswer`) ou chamados gerados (`Ticket`).
4. **Versionamento:** exportar formulários em JSON e versionar no repositório Git antes de alterações relevantes ou migrações.
5. **Diagnóstico antes de hack:** se um formulário ou campo não aparece, verificar nesta ordem:
   1. Ativo e publicado?
   2. Entidade ativa e herança (`is_recursive`)?
   3. Controle de acesso (Perfis/Grupos/Usuários)?
   4. Condições de exibição?
   5. Logs PHP/SQL — **nunca** tentar mascarar erro de permissão com CSS ou SQL manual no banco.

---

## 3. Plugin Fields (Compatível nas Duas Versões)

O **Fields** continua sendo um plugin oficial ativo no GLPI 12 para adicionar blocos/abas de campos extras em Chamados, Ativos, Usuários, Entidades e demais itens suportados.

### Boas Práticas de Modelagem no Fields
- **Nomenclatura padronizada:** definir prefixo/convenção clara para **Containers** e **Campos** (ex.: por departamento ou domínio funcional).
- **Tipo de dado definitivo desde o início:** escolher cuidadosamente entre texto, número, data, dropdown, múltiplo dropdown, checkbox, etc. Alterar o tipo de um campo com dados em produção é arriscado e pode causar perda de dados.
- **Escopo e segurança:** configurar corretamente **Entidade**, `is_recursive` e permissões de leitura/escrita por **Perfil** em cada container.
- **Regeneração de classes/arquivos:** após criar ou alterar containers/campos, validar a regeneração das classes do plugin (diretório `files/_plugins/fields/`) e conferir permissões do usuário do servidor web (`www-data`).
- **Impacto antes de alterar/excluir:** ao mover, renomear ou remover um campo, verificar dependências em formulários, regras de negócio, notificações, relatórios, APIs e plugins próprios.

### Migração do Fields (10.0.18 → 12.0.3)
1. **Inventariar tabelas reais** no banco de origem (não usar lista presumida, pois o Fields gera tabelas dinâmicas por container e dropdown!):
   ```sql
   SHOW TABLES LIKE 'glpi_plugin_fields_%';
   ```
2. **Atualizar Fields antes de migrar formulários** (exigência quando formulários mapeiam perguntas para campos do Fields; versões modernas como `1.23.0` / `1.24.6+` / compatíveis com `12.0.x` são necessárias para preservar mapeamentos como dropdowns múltiplos).
3. **Copiar `files/_plugins/fields/`** junto com a migração de arquivos (ou regenerar após validar as definições no banco).
4. **Interação via código em plugins próprios:** consultar no código instalado do Fields o nome exato da classe/tabela gerada para o container e usar as APIs padrão do GLPI (`CommonDBTM`, `$DB->request()`), evitando SQL rígido não verificado.

---

## 4. Integração Formulários (Formcreator / Forms Nativo) + Fields
1. Verificar primeiro se há mapeamento nativo direto entre a pergunta do formulário e o campo do **Fields** na versão instalada do GLPI 12 + Fields.
2. Quando não houver mapeamento direto (ou houver regra condicional complexa de preenchimento), implementar via **plugin próprio** usando hook pós-criação do chamado (`item_add` em `Ticket`) ou serviço dedicado, garantindo idempotência e validação de Entidade.
3. **Teste ponta a ponta obrigatório:**
   - Abrir formulário com usuário de teste (perfil comum na Entidade alvo) → submeter → conferir chamado gerado → conferir preenchimento e persistência dos campos na aba/bloco do **Fields** → validar visibilidade para atendente e solicitante.
