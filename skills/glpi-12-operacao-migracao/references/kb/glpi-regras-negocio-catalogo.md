# Catálogo e Governança de Regras de Negócio Customizadas (GLPI 12.0.3+)

Fonte única da verdade para decidir **onde implementar** e **como catalogar** regras de negócio e cadastros customizados no ServiceDesk INCQS (GLPI 12.0.3+).

## 1. Matriz de Decisão: Nativo vs Plugin Próprio

Antes de propor ou codificar qualquer plugin PHP, percorrer esta ordem obrigatória:

| Necessidade | 1ª Opção (Nativo GLPI 12) | Quando evoluir para Plugin Próprio (`glpi-plugin-regras-negocio`) |
| :--- | :--- | :--- |
| **Formulários de solicitação** | Módulo nativo **Forms** (`Administração > Forms`) | Validações cruzadas complexas em tempo real, busca em sistemas externos ou geração dinâmica multi-destino não suportada nativamente. |
| **Campos extras em Chamados/Ativos** | Plugin oficial **Fields** (`1.25.1+`) | Quando o dado exige tabela relacional própria (1:N), CRUD administrativo independente ou regra de cálculo/integridade complexa. |
| **Atribuição, SLA, categoria, aprovação simples** | **Administração > Regras** (Regras de negócio de Chamados/Ativos) | Quando a condição depende de cadastros próprios do INCQS, alçadas hierárquicas customizadas, cruzamento com múltiplas tabelas ou bloqueio condicional na gravação (`$item->input = false`). |
| **Identidade visual / cores / logos** | `glpi_entities.custom_css_code` (Tabler UI) | Somente se houver demanda de painel administrativo de temas/upload de assets por departamento. |
| **Integrações externas / rotinas agendadas** | Webhooks nativos + High-Level API v3 | Quando exige transformação de payload, fila com retry/idempotência, `CronTask` dedicada ou sincronização bidirecional específica. |

## 2. Padrão de Governança de Cadastros de Regras em Plugins

Todo cadastro de regra de negócio implementado em plugin próprio no INCQS deve seguir:

1. **Multi-Entidade nativo:** tabela `glpi_plugin_<slug>_<entidade>` com colunas `entities_id`, `is_recursive`, `is_active`, `date_creation`, `date_mod`.
2. **Feature Flag por Entidade:** toda regra deve poder ser ligada/desligada e parametrizada por departamento (`entities_id`) sem necessidade de novo deploy.
3. **Permissões granulares (`ProfileRight`):** separar direito de leitura (`READ`), cadastro/edição (`UPDATE`/`CREATE`), exclusão (`PURGE`) e administração da regra — validados **sempre no servidor** (`Session::checkRight()`).
4. **Rastreabilidade:** registrar em `Log` (histórico nativo do GLPI) alterações feitas no cadastro da regra e registrar em log técnico/auditoria quando a regra bloquear ou modificar um item (ID do item, `entities_id`, código da regra, resultado).
5. **Nomenclatura:**
   - Slug do plugin: `lowercase` alfanumérico (ex.: `incqsrules`, `incqscadastros`) conforme padrão GLPI (`PLUGIN_KEY_PATTERN = '/^[a-z0-9]+$/i'`).
   - Namespace PSR-4: `GlpiPlugin\<SlugCapitalizado>\` (ex.: `GlpiPlugin\Incqsrules\`).
   - Prefixo de tabelas: `glpi_plugin_<slug>_*`.

## 3. Catálogo Vivo de Plugins e Regras Customizadas do INCQS

> Atualizar esta tabela sempre que um novo plugin próprio ou cadastro de regra de negócio for criado ou alterado.

| Plugin (`slug`) | Regra / Cadastro (`rule_code`) | Entidades Alvo | Gatilho / Hook | Tabelas (`glpi_plugin_*`) | Direito (`ProfileRight`) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `incqsui` (`1.7.0`) | `UI_USER_HEADER_NAME` — Substitui texto da Entidade pelo nome do usuário logado no cabeçalho superior direito, preservando a Entidade ativa no tooltip (`title`) | Todas (`FIOCRUZ`, `INCQS`, `CRA`, `LABMET`, `CiBio`, `SGT`, `SGTI`, `ATPI`) | `Hooks::ADD_JAVASCRIPT` (`public/js/user-header.js`, sessões autenticadas) | *(nenhuma tabela própria)* | Sessão autenticada (`Session::getLoginUserID()`) | Ativo em `servicedesk120003` (`006.03`) |
| `incqsui` (`1.7.0`) | `UI_HELPDESK_DEFAULT_ENTITY_HOME` — Direciona a Home da interface simplificada (`helpdesk`) para os formulários da Entidade padrão do usuário (`glpi_users.entities_id` → `/ServiceCatalog?category=<ID>`), mantendo `Home` (Entidade padrão) + `Catálogo de serviços` (todas as Entidades/INCQS) com destaque ativo sincronizado e preservando intacta a interface `central` | Todas (com resolução automática por `glpi_users.entities_id` → `glpi_forms_categories` e fallback `/ServiceCatalog`; escape `/Helpdesk?classic_home=1`) | `Hooks::POST_INIT`, `Hooks::REDEFINE_MENUS`, `Hooks::ADD_JAVASCRIPT` (`hook.php` + `public/js/user-header.js`) | *(usa nativas `glpi_users`, `glpi_entities`, `glpi_forms_categories`)* | Sessão autenticada com `Session::getCurrentInterface() === 'helpdesk'` | Ativo em `servicedesk120003` (`006.03`) |
| `incqsui` (`1.7.0`) | `UI_HELPDESK_HOME_THEME` — Harmoniza a tela principal do Perfil Usuário (`body.helpdesk`) e o Catálogo de Serviços: iluminação radial sutil, divisória degradê sob o topo, menu superior em pílulas com item ativo destacado, avatar arredondado e dropdown `.user-menu`/Perfis na paleta da Entidade, breadcrumb quente com pílula ativa, cards `14px` com filete superior `--tblr-primary`, descrições quentes, micro-escala no ícone e seta `→` no hover | Todas (adaptação automática via `--tblr-body-bg`, `--tblr-body-color` e `--tblr-primary`) | `Hooks::ADD_CSS` (`css/helpdesk-home.css`) | *(nenhuma tabela própria)* | Sessão autenticada (`helpdesk` e Catálogo) | Ativo em `servicedesk120003` (`006.03`) |
| `incqsui` (`1.7.0`) | `UI_FORM_RENDERER_THEME` — Harmoniza o preenchimento de todos os formulários nativos (`/Form/Render/{id}`, autenticados e públicos): cabeçalho em card com filete `4px` `--tblr-primary` concatenando `Nome - Descrição` inline (traço e descrição em fonte menor e sem negrito via `:has(*)`), seções creme `14px`, inputs/Select2/TinyMCE com foco na paleta, `.fileupload` sem azul padrão (`::file-selector-button` e micro-badge `i`), botões e card de confirmação pós-envio | Todas (adaptação automática via `--tblr-body-bg`, `--tblr-body-color` e `--tblr-primary`) | `Hooks::ADD_CSS` + `Hooks::ADD_CSS_ANONYMOUS_PAGE` (`css/form-renderer.css`) | *(nenhuma tabela própria)* | Autenticados (`central`/`helpdesk`) e formulários públicos | Ativo em `servicedesk120003` (`006.03`) |
| `incqsui` (`1.7.0`) | `UI_ADMIN_CENTRAL_THEME` — Harmoniza a interface padrão (`body.central`: Dashboard, KPIs, badges de ícones, gráficos ECharts via `Proxy` compatível com Webpack read-only em paleta multicolorida editorial de 10 cores liderada pela Entidade para barras/pizzas/linhas, sidebar sem scrollbar/linhas duplas, topo e tabelas), redireciona seleção de perfil `central` (`?_redirected_from_profile_selector=true`) direto ao Dashboard, força `Central$0` no servidor e oculta barra de abas, `.filters_toolbar`, `.filter-dashboard` e `.night-mode` preservando modo escuro e `?forcetab=` | Todas (adaptação automática via `--tblr-body-bg`, `--tblr-body-color` e `--tblr-primary`) | `Hooks::POST_INIT` (`hook.php`) + `Hooks::ADD_CSS` (`css/admin-dashboard.css`) + `Hooks::ADD_JAVASCRIPT` (`js/admin-dashboard.js`) | *(nenhuma tabela própria)* | Sessão autenticada com `body.central` | Ativo em `servicedesk120003` (`006.03`) |
| `incqsui` (`1.7.0`) | `UI_TICKETS_SEARCH_THEME` — Harmoniza a tela de Chamados e demais listagens/grids (`.search_page`, `.search-card`, `table.search-results`, `.search-header`, `.search-pager`, breadcrumb, botões contextuais `Kanban global`/`Adicionar`, pills de Prioridade `.badge_block` com indicador circular e micro-badges `a.dropdown_tooltip`) nos perfis Administrador e Usuário | Todas (adaptação automática via `--tblr-body-bg`, `--tblr-body-color` e `--tblr-primary`) | `Hooks::ADD_CSS` (`css/tickets-search.css`) | *(nenhuma tabela própria)* | Sessão autenticada (`central` e `helpdesk`) | Ativo em `servicedesk120003` (`006.03`) |
| `incqsui` (`1.7.0`) | `UI_LOGIN_ANONYMOUS_THEME` — Aplica o mesmo padrão visual pastel (fundo radial, card creme arredondado com filete `--tblr-primary`, inputs/autofill, botão `Entrar`, divisória degradê acima de `FIOCRUZ + SUS 35 ANOS` e pílula `Ajuda`) na Tela de Login e páginas anônimas | Raiz (`FIOCRUZ`, páginas anônimas) | `Hooks::ADD_CSS_ANONYMOUS_PAGE` (`css/login-theme.css`, registrado fora de `Session::getLoginUserID()`) | *(nenhuma tabela própria)* | Público (páginas anônimas de login/recuperação) | Ativo em `servicedesk120003` (`006.03`) |
