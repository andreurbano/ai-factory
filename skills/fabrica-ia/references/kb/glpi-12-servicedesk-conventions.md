# GLPI 12.0.3+ (ServiceDesk INCQS) — Convenções e Pipeline de Migração

Convenções oficiais da série **GLPI 12.0.3 e superiores** no ambiente **ServiceDesk INCQS**, dando continuidade ao projeto `glpi_servicedesk_100005to100028` (10.0.5 → 10.0.28) por meio da migração **lado a lado (não destrutiva)** do projeto `glpi_servicedesk_100028to120003` (`servicedesk100028` → `servicedesk120003`).

## 1. Projetos da Trilha de Evolução

| Projeto | Pasta no Workspace | Escopo |
| :--- | :--- | :--- |
| **Legado 10.0.28** | `glpi_servicedesk_100005to100028` | Upgrade 10.0.5 → 10.0.28, entidades, Formcreator 2.x, CSS pastel, LDAP/AD e publicação `090`/`091` (skill `glpi-10-018`). |
| **Migração 12.0.3+ (Lado a Lado)** | `glpi_servicedesk_100028to120003` | Migração não destrutiva de `/var/www/html/servicedesk100028` (BD `servicedesk100028`) para `/var/www/html/servicedesk120003` (BD `servicedesk120003`), PHP 8.3, Apache `/public`, Fields `1.25.1`, Forms nativo, plugin `incqsui` e ícones SVG customizados (skill `glpi-12-operacao-migracao`). |
| **Plugins Próprios 12+** | `plugins/<slug>/` | Desenvolvimento de plugins PHP 8.3+ (PSR-4 + Twig + `CommonDBTM`) para UI e regras de negócio não nativas (skill `glpi-plugin-regras-negocio`). |

## 2. Stack Confirmada (GLPI 12.0.3+)

| Componente | Ambiente Local (Dev — Lado a Lado) | Ambiente Container (Dev/Homolog INCQS) |
| :--- | :--- | :--- |
| **Origem (intacta)** | GLPI `10.0.28` em `/var/www/html/servicedesk100028` (BD `servicedesk100028`) | — |
| **Destino (GLPI 12)** | GLPI `12.0.3` em `/var/www/html/servicedesk120003` (BD `servicedesk120003`) | `12.0.3+` (`/var/www/html`) |
| **PHP** | `PHP 8.3` (`/usr/bin/php8.3` + `libapache2-mod-php8.3`) | `PHP 8.3+` (imagem Harbor INCQS) |
| **Web Server** | Apache `2.4.52` com `Alias /servicedesk120003 -> .../public` (`conf-available/glpi12-servicedesk120003.conf`) | Nginx servindo `root /var/www/html/public` na raiz `/` |
| **Banco de Dados** | MySQL `8.0.46` (`127.0.0.1:3306`, DB `servicedesk120003`) | MySQL `8.4.11` (`dv-db-lnx-v1.incqs.rj:3346`, DB `` `dv-servicedesk` ``) |
| **Formulários** | Módulo nativo **Forms** (`glpi_forms_forms`, `glpi_forms_categories`) | Módulo nativo **Forms** |
| **Campos Extras** | Plugin **Fields `1.25.1+`** (`12.0.0`–`12.0.99`) | Plugin **Fields `1.25.1+`** |
| **Plugin UI Próprio** | Plugin **`incqsui` `1.6.0`** (cabeçalho usuário + Home Self-Service + redirect pós-troca para Administrador + temas Login, Perfil Usuário/Catálogo, Formulários, Admin/Dashboard e Chamados) | Plugin **`incqsui`** |

## 3. Árvore de Entidades e Identidade Visual INCQS

- `FIOCRUZ` (id `0`, raiz — aplica CSS nas páginas anônimas/login)
  - `INCQS` (id `1`)
    - `CRA` — paleta âmbar/bege (`#f4ebd7` / `#fec95c` / `#76320d`)
    - `LABMET` — paleta rosé/vinho (`#f7ecec` / `#cc3121` / `#742c38`)
    - `CiBio` — paleta ciano/marinho (`#ebf4f5` / `#00858c` / `#182e53`)
    - `SGT` — paleta violeta/ameixa (`#efeaf6` / `#7a62a8` / `#3d2a63`)
    - `SGTI` — paleta verde-sálvia (`#edf5ef` / `#6ca078` / `#264e3a`)
    - `ATPI` — paleta rosa-antigo (`#f7eef2` / `#d07c96` / `#7a284e`)

## 4. Pipeline Completo (`glpi_servicedesk_100028to120003`)

| Script | Responsabilidade |
| :--- | :--- |
| `000.00-ExecutarTodosScripts.sh` | Orquestrador sequencial (`DRY_RUN=1`, `FORCE_RECRIAR_DESTINO=1`, `SCRIPTS="..."`). |
| `000.01-DeclararVariaveisGlobais.sh` | Variáveis de origem/destino (`GLPI_DIR_ORIGEM`/`DESTINO`, `NOME_DB_ORIGEM`/`DESTINO`), URLs e SHA-256. |
| `000.02-CredenciaisLocais.sh` | Credenciais MySQL locais (`chmod 600`, fora do Git; modelo em `.example`). |
| `000.03-FuncoesComuns.sh` | Biblioteca compartilhada (`verificar_mysql_ativo`, `atualizar_config_db_destino`, `retomar_execucao_plugins`, CLI GLPI, permissões). |
| `001.01` / `001.02` / `001.03` | Inventário da origem, dump atômico (`.part -> .sql`) de `servicedesk100028` e backup `tar.gz` de arquivos/Apache/PHP. |
| `002.01-BaixarPacotesOficiais.sh` | Download oficial GitHub com cache e validação SHA-256. |
| `003.01-PrepararPluginsNaVersao10.sh` | Clona `servicedesk100028 -> servicedesk120003` e desativa plugins legados incompatíveis **somente no destino** (origem intacta). |
| `004.01-InstalarConfigurarPhp83.sh` | Instala/garante PHP 8.3 + extensões (com fast-path quando já instalado, `FORCE_APT=1` para forçar). |
| `005.01-AtualizarCoreParaGlpi12.sh` | Implanta GLPI 12.0.3 em `servicedesk120003`, copia `config/`, `files/` e `pics -> public/pics` (incluindo `favicon.ico`), ajusta `config_db.php`, configura `config/local_define.php` (`GLPI_AJAX_DASHBOARD = false`), roda `db:update` + `migration:compute_documents_size`, normaliza URLs CSS/`text_login`, aplica Flexbox `order` no login (`Harpya-login-sus35-posicao`), contraste do menu/entidade (`Harpya-glpi12-menu-contraste`), hover/foco nos cards (`Harpya-glpi12-cards-hover`) e ocultação dos controles do catálogo (`Harpya-glpi12-catalogo-controles`). |
| `005.02-ConfigurarApachePublicGlpi12.sh` | Configura Apache `/public` (`conf-available/glpi12-servicedesk120003.conf`) + `SetEnv no-gzip 1` em `/Dashboard/Cards`, `apache2ctl configtest` e teste HTTP. |
| `006.01-InstalarAtualizarPluginFields.sh` | Retoma plugins (`plugin:resume_execution`), instala (`--force`) e ativa Fields `1.25.1`. |
| `006.02-MigrarFormcreatorParaFormsNativo.sh` | Executa `migration:formcreator_plugin_to_core` nativo e preenche `glpi_forms_categories.description` a partir de `glpi_entities.comment` (com fallback para `glpi_plugin_formcreator_categories.comment`). |
| `006.03-InstalarPluginIncqsUi.sh` | Valida sintaxe PHP 8.3, instala/ativa o plugin `incqsui` `1.6.0` (`plugins/incqsui/`: cabeçalho usuário, Home Self-Service na Entidade padrão, redirect pós-troca para Administrador no Dashboard, tema Perfil Usuário/Catálogo, tema dos Formulários `/Form/Render/*`, tema Admin/Dashboard + ECharts, aba `Central$0` no servidor, ocultação de abas/filtros/funil/lua, tema da listagem de Chamados e tema da Tela de Login) e valida HTTP `200` dos 7 assets CSS/JS. |
| `006.04-AplicarIconesCatalogoServicos.sh` | Copia os `19` ícones SVG de `img/illustrations/` para `files/_pictures/illustrations/` e vincula nativamente as `12` categorias (`glpi_forms_categories.illustration`) e os `7` formulários da CRA (`glpi_forms_forms.illustration`). |
| `007.01-ValidarPosMigracao.sh` | Desativa manutenção, reconcilia contagens `servicedesk100028` vs `servicedesk120003`, valida `system:status`, Apache (`grep -Rn`), HTTP dos assets em `/public/pics/` e logs PHP/SQL. |
| `099.01-RollbackParaVersao10.sh` | Limpa/arquiva apenas o destino (`servicedesk120003`, BD e conf Apache) e opcionalmente reverte PHP 8.1 (preservando a origem intacta; `RESTAURAR_ORIGEM=1` restaura a origem se solicitado). |

## 5. Gotchas Reais Validados na 12.0.3

1. **`pics/` moveu para `public/pics/` no GLPI 12:** não existe `pics/` na raiz do GLPI 12; logos, imagens customizadas e `favicon.ico` precisam ser copiados para `public/pics/`, e URLs relativas em `custom_css_code`/`text_login` devem ser normalizadas para `/<slug>/pics/`.
2. **Tela de login (`templates/pages/login.html.twig`):** no GLPI 12 `.rich_text_container` (`text_login`) passou a renderizar **antes** de `.row.justify-content-center` dentro do `<form>`. Para posicionar o logo FIOCRUZ+SUS35 no rodapé do card sem editar Twig, usar Flexbox `order` em `.page-anonymous form[action*="login.php"]` (sem `>` por causa de `strip_tags()`).
3. **Fonte branca no menu principal e Entidade:** `.sidebar`, `.topbar` e `.horizontal-layout .text-muted-menu` usam `--glpi-mainmenu-fg` / `--glpi-mainmenu-fg-muted` (branco) definidos em `:root[data-glpi-theme]` (especificidade maior que `:root`). Sobrescrever em `:root, :root[data-glpi-theme], html, body` e aplicar `var(--tblr-body-color)` diretamente nos links/ícones/dropdowns e `.text-muted-menu`.
4. **`Checking a plugin state is forbidden when plugins execution is suspended`:** após `db:update`, rodar `bin/console plugin:resume_execution` antes de `plugin:install`/`plugin:activate`.
5. **`The web server seems to be misconfigured`:** exige web root em `/public` + encaminhamento para `/public/index.php` (`mod_rewrite` / `try_files`).
6. **`Glpi\Plugin\Hooks::CSRF_COMPLIANT` foi removido na 12.0.3:** usar a chave string `$PLUGIN_HOOKS['csrf_compliant']['<slug>'] = true;` (senão `plugin_init_<slug>()` lança `Undefined constant` e aborta o carregamento de `hook.php`).
7. **Assets de plugins sob `public/`:** arquivo físico fica em `plugins/<slug>/public/js/<arquivo>.js`, mas o registro em `$PLUGIN_HOOKS[Hooks::ADD_JAVASCRIPT]['<slug>'][]` usa `'js/<arquivo>.js'` (sem o prefixo `public/`).
8. **Descrições, ícones e hover/foco dos cards do Catálogo de Serviços são 100% nativos:**
   - Descrições em `glpi_forms_categories.description`; ícones SVG em `files/_pictures/illustrations/` com `custom:<arquivo.svg>` em `glpi_forms_categories.illustration` e `glpi_forms_forms.illustration` (ver `glpi-banco-icones-imagens.md`).
   - Destaque de hover/foco (`Harpya-glpi12-cards-hover`): aplicar em `[data-glpi-service-catalog-items] div.card` e `div.card:has(.service-catalog-description)` (nunca `section.card`) usando `color-mix(in srgb, var(--tblr-primary) 24%, var(--tblr-body-bg))` + borda `var(--tblr-primary)` em `:hover` e `:focus-within` — adapta-se automaticamente à paleta de cada Entidade.
   - Ocultação dos controles *"Classificar por:"* e *"Pesquisar formulários..."* (`Harpya-glpi12-catalogo-controles`): ocultar via CSS (`display: none !important` em `div.d-flex:has([data-breadcrumbs-container]) .ms-auto:has([data-glpi-service-catalog-sort-strategy])` e `.input-icon:has([data-glpi-service-catalog-filter-items])`), mantendo os elementos no DOM para não quebrar o `ServiceCatalogController.js`.
9. **Symlinks no Apache (`conf-enabled/`):** usar `grep -Rn` (com `-R` maiúsculo) ao auditar `/etc/apache2/conf-enabled/` e `/etc/apache2/sites-enabled/`.
10. **Home do Self-Service na Entidade padrão (`/ServiceCatalog?category=<ID>`) e ciclo de `Hooks::POST_INIT`:**
    - `public/js/modules/Forms/ServiceCatalogController.js` lê `?category=<ID>` nativamente e carrega os formulários da categoria via `/ServiceCatalog/Items?category=<ID>` mantendo o *breadcrumb* navegável.
    - No plugin `incqsui` (`1.1.0`), `Hooks::REDEFINE_MENUS` redireciona apenas o item `Home` (`$menu['home']['default']`) na interface `helpdesk` para a categoria correspondente à Entidade padrão do usuário (`glpi_users.entities_id` → `glpi_forms_categories`, mantendo `Catálogo de serviços` em `/ServiceCatalog`), enquanto `Hooks::POST_INIT` redireciona `GET /Helpdesk` e `/front/helpdesk.public.php` (preservando `central` e oferecendo bypass `/Helpdesk?classic_home=1`).
    - **Atenção crítica de arquitetura:** `Hooks::POST_INIT` dispara em `PostBootEvent` **antes** de `HttpKernel::handle()`, onde `RedirectExceptionListener` ainda não está ativo; portanto, **nunca** chamar `Html::redirect()` (que lança `RedirectException`) dentro de `POST_INIT` — usar `header('Location: ' . Html::getPrefixedUrl(...), true, 302); exit;` protegido por guardas de CLI, `headers_sent()`, modo manutenção, método `GET`, AJAX, `mustChangePassword()`, `interface === 'helpdesk'` e `isServiceCatalogEnabled()`.
11. **CSS em páginas anônimas (Tela de Login / Recuperação de senha):** `$PLUGIN_HOOKS[Hooks::ADD_CSS]` só carrega em sessões autenticadas. Para estilizar a tela de login via plugin sem editar Twig, registrar `$PLUGIN_HOOKS[Hooks::ADD_CSS_ANONYMOUS_PAGE]['<slug>'][] = 'css/login-theme.css';` **fora** do bloco `if (Session::getLoginUserID())` no `setup.php` (sem o prefixo `public/`).
12. **Performance e estabilidade do Dashboard GLPI 12 (Apache/WSL2 + Tabler + ECharts):**
    - No GLPI 12.0.3, o modo padrão `GLPI_AJAX_DASHBOARD = 1` dispara `early_cards_script` + 4 lotes paralelos em streaming chunked (`POST /Dashboard/Cards`). Sob Apache `mpm_prefork` + WSL2 (`127.0.0.1`), streams paralelos podem travar por 30s (`card-error` ⚠️). Configurar `define('GLPI_AJAX_DASHBOARD', false);` no arquivo oficial `config/local_define.php` (carregamento em 1 único `POST /ajax/dashboard.php?action=get_cards` JSON) e manter `SetEnv no-gzip 1` em `<Location "/<slug>/Dashboard/Cards">` no Apache caso o streaming seja reativado.
    - Para reestilizar gráficos **ECharts** sem flash de cores antigas nem lentidão, interceptar `window.echarts` de forma síncrona ainda no `<head>` (`Object.defineProperty`) envolvendo `echarts.init` / `setOption` em passagem única (`animationDuration: 300`, `animationDurationUpdate: 0`, ignorando chamadas de hover `toolbox` sem `option.series`) — evitar `MutationObserver` no `document.body` e `backdrop-filter: blur()` em headers fixos.
    - Para remover as linhas duplas com setas ▲▼ da sidebar do Tabler, sobrescrever `overflow-y: scroll` em `.navbar-vertical.navbar-expand-lg` com `overflow-y: auto; scrollbar-width: none` + `::-webkit-scrollbar { display: none }` (preservando `overflow: visible` em `body.navbar-collapsed`) e eliminar bordas duplicadas entre `header.navbar` e `.header-container`.
13. **Ocultação segura de abas/controles da Central e Identidade Visual das Listagens de Chamados (`incqsui` `1.4.0`):**
    - **Armadilha crítica ao forçar a aba `Dashboard` (`Central$0`):** **nunca** chamar `.click()` via JS no `DOMContentLoaded` em `#tabspanel a[data-bs-target^="#tab-Central_0-"]` — scripts no `<head>` executam antes do inline `Ajax::createTabs()` anexar `shown.bs.tab`, marcando a aba como `.active` prematuramente e impedindo o carregamento AJAX (`/ajax/common.tabs.php?_glpi_tab=Central$0`), o que deixa o Dashboard em branco. A solução oficial é server-side em `Hooks::POST_INIT`: chamar `Session::setActiveTab('Central', 'Central$0')` quando `Session::getCurrentInterface() === 'central'`, rota `/front/central.php` (ou `/Central`), sem `?forcetab=` e `\Glpi\Dashboard\Grid::canViewOneDashboard()` for verdadeiro.
    - **Ocultação limpa mantendo o DOM funcional:** ocultar a barra/orelhas de abas da Central (`body.central #tabspanel.nav-tabs:has(a[data-bs-target^="#tab-Central_0-"])` + seletor mobile `#tabspanel-select`, com `border-radius: 14px` nos 4 cantos de `.tab-content`) e os controles internos do Dashboard (`.filters_toolbar`, `.toolbar .filter-dashboard` e `.toolbar .night-mode`) exclusivamente via CSS.
    - **Listagem/Grid de Chamados (`public/css/tickets-search.css`):** harmoniza `.search_page` / `.search-card` / `table.search-results` tanto no Perfil Administrador (`body.central`) quanto no Perfil Usuário (`body.helpdesk`) usando os tokens da Entidade (`--tblr-body-bg`, `--tblr-body-color`, `--tblr-primary`): breadcrumb e botões contextuais (`Kanban global`, `Adicionar`), substituição de `.btn-active-search` (verde), `.btn-active-sort` (salmão) e toggle azul Tabela/Mapa, estilização de colunas via `td[data-searchopt-content-id]` (`1`=Título, `2`=ID, `3`=Prioridade, `7`=Categoria, `12`=Status, `15`/`18`/`19`=Datas), transformação de `.badge_block` em pill arredondado com bolinha colorida, micro-badges circulares em `a.dropdown_tooltip` e paginação `.search-pager`. Sempre incrementar `PLUGIN_INCQSUI_VERSION` ao alterar CSS/JS para cache-busting automático.
14. **Redirecionamento pós-troca para perfil Administrador e Identidade Visual completa do Perfil Usuário (`incqsui` `1.5.0`):**
    - **Troca de perfil para `central` (ex.: Administrador) direto ao Dashboard:** no GLPI 12, `ChangeProfileController` (`POST /Session/ChangeProfile`) redireciona perfis `central` de volta à URL anterior com `?_redirected_from_profile_selector=true` (mantendo o Administrador no `/ServiceCatalog` em vez do Dashboard). Em `Hooks::POST_INIT`, detectar `Session::getCurrentInterface() === 'central'` + `isset($_GET['_redirected_from_profile_selector'])`, forçar `Session::setActiveTab('Central', 'Central$0')` (quando `Grid::canViewOneDashboard()`) e redirecionar (`302`) para `Html::getPrefixedUrl('/front/central.php')` (limpando a query string e evitando qualquer loop).
    - **Tema completo do Perfil Usuário e Catálogo de Serviços (`public/css/helpdesk-home.css`):** unifica o acabamento visual das 4 telas (Login, Perfil Usuário, Admin Dashboard e Chamados) sob `html:not([data-glpi-theme-dark="1"])`: iluminação radial sutil no topo de `body.helpdesk`, divisória degradê sob `header.navbar.topbar .header-container`, menu superior em pílulas com destaque ativo em `.nav-item.active > .nav-link` / `[aria-current="page"]`, avatar arredondado + dropdown `.user-menu` / submenu `Perfis` harmonizado na paleta da Entidade, breadcrumb `ol[data-breadcrumbs-container]` sem cinza frio (com pílula no item atual), cards `[data-glpi-service-catalog-items] div.card` com `border-radius: 14px`, filete superior `3px` `--tblr-primary`, descrições em `--incqs-text-muted`, micro-escala no SVG e seta discreta `→` no hover/foco.
15. **Identidade Visual de todos os Cadastros/Preenchimento de Formulários (`incqsui` `1.6.0` — `public/css/form-renderer.css`):**
    - Todos os formulários nativos do GLPI 12 (`/Form/Render/{id}`) compartilham o wrapper `#forms_form_answers .form-renderer` (`templates/pages/form_renderer.html.twig`).
    - Registrar `css/form-renderer.css` em **ambos** `Hooks::ADD_CSS` (usuários autenticados: Perfil Usuário e Administrador) e `Hooks::ADD_CSS_ANONYMOUS_PAGE` (formulários públicos/anônimos), escopado sob `html:not([data-glpi-theme-dark="1"])` com adaptação automática à paleta de cada Entidade (`--tblr-body-bg`, `--tblr-body-color`, `--tblr-primary`):
      - Cabeçalho `[data-glpi-form-renderer-form-header]` integrado em card creme arredondado (`14px`) com filete superior `4px` `--tblr-primary` e descrição quente (sem cinza frio);
      - Seções `[data-glpi-form-renderer-section]` em cards creme arredondados (`14px`), abas multi-seção harmonizadas e rótulos em negrito;
      - Inputs, Selects, Select2 (incluindo dropdown `.select2-dropdown`), checkboxes e radios com foco na cor primária da Entidade (sem foco azul padrão);
      - Editor Rich Text TinyMCE (`.tox.tox-tinymce`) com barra de ferramentas quente e foco na paleta;
      - Zona de upload (`.fileupload:not(.only-uploaded-files)`) com tracejado suave, botão `::file-selector-button` na paleta da Entidade e micro-badge circular em `a.dropdown_tooltip`;
      - Botões de ação (`[data-glpi-form-renderer-actions]`) e card de confirmação pós-envio (`[data-glpi-form-renderer-success]`).
