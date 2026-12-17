# Personalização da Identidade Visual por Entidade com CSS (GLPI 12.0.3+)

> **Princípio arquitetural:** usar primeiro o mecanismo nativo `glpi_entities.custom_css_code`; evoluir para plugin próprio somente se houver necessidade de painel administrativo de temas/upload de assets por departamento (nesse caso, usar a skill `glpi-plugin-regras-negocio`).

---

## 1. Mecanismo Nativo por Entidade (`custom_css_code`)

- **Interface:** `Administração > Entidades > [Entidade] > Personalização de UI`.
- **Banco:** colunas `enable_custom_css` (`1` próprio, `-2` herdar do pai) e `custom_css_code` na tabela `glpi_entities`.
- **Páginas anônimas (login):** aplicam o CSS da **Entidade raiz (`id = 0`, `FIOCRUZ`)**.
- **Framework CSS:** **Tabler UI** — priorizar tokens `:root` (`--tblr-primary`, `--tblr-body-bg`, `--tblr-body-color`, `--tblr-card-bg`, etc.).

### Paletas Oficiais das Entidades INCQS

| Entidade | Fundo / Menu | Texto | Primária (Hover) | Card → Hover |
| :--- | :--- | :--- | :--- | :--- |
| **CRA** | `#f4ebd7` | `#76320d` | `#fec95c` (`#e5b553`) | `#fbf6ec` → `#f2e5c8` |
| **LABMET** | `#f7ecec` | `#742c38` | `#cc3121` (`#a92619`) | `#fcf7f7` → `#f1dada` |
| **CiBio** | `#ebf4f5` | `#182e53` | `#00858c` (`#006b71`) | `#f5fafa` → `#d9ecee` |
| **SGT** | `#efeaf6` | `#3d2a63` | `#7a62a8` (`#654e92`) | `#f8f5fc` → `#e4dcf2` |
| **SGTI** | `#edf5ef` | `#264e3a` | `#6ca078` (`#538760`) | `#f6fbf7` → `#dcece0` |
| **ATPI** | `#f7eef2` | `#7a284e` | `#d07c96` (`#7a284e`) | `#fcf7f9` → `#f1dce4` |

---

## 2. Cuidados Específicos do GLPI 12.0.3+ (Validados em Produção Local)

1. **`pics/` mudou para `public/pics/`:** logos, imagens customizadas e `favicon.ico` devem residir em `<GLPI_DIR>/public/pics/`. Normalizar URLs relativas (`url("pics/...` e `src="pics/...` em `glpi_configs.text_login`) para caminhos absolutos `/<slug>/pics/` para não quebrarem em rotas aninhadas (`/front/login.php`).
2. **Contraste da fonte no menu principal e Entidade (`Harpya-glpi12-menu-contraste`):**
   - No GLPI 12, `.sidebar`, `.topbar` e `.horizontal-layout .text-muted-menu` usam `--glpi-mainmenu-fg` / `--glpi-mainmenu-fg-muted` (branco por padrão), definidos em `:root[data-glpi-theme]` (especificidade maior que `:root`).
   - Sempre sobrescrever em `:root, :root[data-glpi-theme], html, body` e aplicar `var(--tblr-body-color)` diretamente nos links/ícones de `.sidebar #navbar-menu`, `.topbar #navbar-menu`, dropdowns (inclusive `body.navbar-collapsed`) e em `.horizontal-layout .text-muted-menu` / `[data-testid="current-entity"]`.
3. **Posição do `text_login` na tela de login (`Harpya-login-sus35-posicao`):**
   - Em `templates/pages/login.html.twig` do GLPI 12, `.rich_text_container` vem **antes** de `.row.justify-content-center` dentro do `<form>`.
   - Para posicionar o logo FIOCRUZ + SUS 35 anos no rodapé do card sem editar Twig, aplicar `display: flex; flex-direction: column` em `.page-anonymous form[action*="login.php"]` com `order: 1` em `.row.justify-content-center` e `order: 2` em `.rich_text_container`.
4. **Cards e barra superior do Catálogo de Serviços (`Harpya-glpi12-cards-hover` e `Harpya-glpi12-catalogo-controles`):**
   - No módulo nativo **Forms** do GLPI 12, os cards de Entidades/Categorias e Formulários usam `[data-glpi-service-catalog-items] div.card` e `div.card:has(.service-catalog-description)` (substituindo `.plugin_formcreator_formTile` da v10).
   - Aplicar fundo pastel suave em repouso e destaque em `:hover` / `:focus-within` usando `color-mix(in srgb, var(--tblr-primary) 24%, var(--tblr-body-bg))` + borda `var(--tblr-primary)`, garantindo adaptação automática à paleta de cada Entidade.
   - Para ocultar *"Classificar por:"* e *"Pesquisar formulários..."* sem quebrar o `ServiceCatalogController.js`, usar `display: none !important` em `div.d-flex:has([data-breadcrumbs-container]) .ms-auto:has([data-glpi-service-catalog-sort-strategy])` e `.input-icon:has([data-glpi-service-catalog-filter-items])` (mantendo os elementos no DOM e preservando o *breadcrumb*).
5. **Interfaces Perfil Usuário (`body.helpdesk`), Cadastros de Formulários (`#forms_form_answers`), Administrador (`body.central`), Listagem de Chamados (`.search_page`) e Tela de Login (`body.welcome-anonymous`) via plugin `incqsui` (`1.7.0`):**
   - **Sidebar sem scrollbar permanente (setas ▲▼):** o Tabler aplica `overflow-y: scroll` em `.navbar-vertical.navbar-expand-lg`; sobrescrever com `overflow-y: auto; scrollbar-width: none` + `::-webkit-scrollbar { display: none }` (mantendo `overflow: visible` em `body.navbar-collapsed`) e usar elevação suave no lugar de bordas duplas.
   - **Cabeçalho superior sem linhas duplas e sem lag:** zerar `--tblr-navbar-border-width`, borda/sombra de `header.navbar` e `.header-container`, aplicando uma única divisória `::after` com degradê suave (evitar `backdrop-filter: blur()` em headers `sticky-lg-top`).
   - **Abas e controles do Dashboard:** ocultar a barra/orelhas de abas da `Central` (`body.central #tabspanel.nav-tabs:has(a[data-bs-target^="#tab-Central_0-"])` + seletor mobile `#tabspanel-select`, ajustando `.card-tabs.horizontal > .tab-content` para `border-radius: 14px`) e os controles internos `.filters_toolbar`, `.toolbar .filter-dashboard` e `.toolbar .night-mode` apenas via CSS mantendo o DOM intacto, enquanto `Hooks::POST_INIT` garante `Session::setActiveTab('Central', 'Central$0')` no servidor.
   - **Listagem/Grid de Chamados (`tickets-search.css`):** estilizar `.search_page` / `.search-card` / `table.search-results` (tanto em `body.central` quanto em `body.helpdesk`) sob `html:not([data-glpi-theme-dark="1"])`: breadcrumb e botões contextuais (`ul.navbar-nav a.btn-ghost-secondary` / `a.btn-primary`), `.search-header` (substituindo `.btn-active-search`, `.btn-active-sort` e toggle `.btn-check:checked + label.btn-pill`), colunas por `td[data-searchopt-content-id]` (`1`=Título, `2`=ID, `3`=Prioridade, `7`=Categoria, `12`=Status, `15`/`18`/`19`=Datas), transformação de `.badge_block` em pill arredondado com indicador circular (`> span:first-child` 9px `border-radius: 50%`), micro-badges circulares em `a.dropdown_tooltip` e paginação `.search-pager`.
   - **Perfil Usuário e Catálogo de Serviços (`helpdesk-home.css`):** aplicar iluminação radial sutil no topo de `body.helpdesk`, divisória degradê sob `header.navbar.topbar .header-container`, pílulas com destaque ativo em `#navbar-menu .nav-item.active > .nav-link` / `[aria-current="page"]`, avatar arredondado (`10px`) e dropdown `.user-menu` / submenu `Perfis` harmonizados na paleta, breadcrumb `ol[data-breadcrumbs-container]` sem cinza frio (pílula no item atual), cards `[data-glpi-service-catalog-items] div.card` com `border-radius: 14px`, filete superior `3px` `--tblr-primary`, descrições em `--incqs-text-muted` (substituindo `.text-secondary`), micro-escala no ícone e seta `→` no hover/foco.
   - **Cadastros/Preenchimento de Formulários (`form-renderer.css`):** estilizar `#forms_form_answers` (registrado em `Hooks::ADD_CSS` e `Hooks::ADD_CSS_ANONYMOUS_PAGE` para cobrir formulários autenticados e públicos): cabeçalho `[data-glpi-form-renderer-form-header]` em card creme `14px` com filete superior `4px` `--tblr-primary` concatenando `Nome - Descrição` inline (`h1.form-title` `1.4rem` negrito + `.form-description:has(*)::before { content: " - "; }` e `.form-description` `0.92rem` sem negrito, preservando `glpi_forms_forms.name` limpo nos cards do Catálogo), seções `[data-glpi-form-renderer-section]` em cards creme `14px`, inputs/Select2/`.select2-dropdown`/checkboxes/radios e TinyMCE (`.tox.tox-tinymce`) com foco na cor primária da Entidade, zona `.fileupload` sem azul padrão (`::file-selector-button` + micro-badge `a.dropdown_tooltip`), botões `[data-glpi-form-renderer-actions]` e tela de confirmação `[data-glpi-form-renderer-success]`.
   - **KPIs (`big-number`), Gráficos (`g-chart`) e Login (`login-theme.css`):** usar sempre `html:not([data-glpi-theme-dark="1"])` e `:not(.theme-dark)` com tokens `--tblr-body-bg`, `--tblr-body-color` e `--tblr-primary`, registrando CSS de páginas anônimas via `Hooks::ADD_CSS_ANONYMOUS_PAGE` (fora de `Session::getLoginUserID()`).
6. **Portabilidade de URLs entre Apache local e Nginx Docker:**
   - Localmente o ServiceDesk 12 roda em `/servicedesk120003/`; no container `dv-servicedesk` roda na raiz `/`.
   - Ao publicar no ambiente containerizado (`091`), reescrever `/servicedesk120003/pics/` → `/pics/` no `custom_css_code` e `text_login`.
7. **Sanitização (`strip_tags`):** nunca usar `<` ou `>` (inclusive combinador filho `>`) no `custom_css_code` — usar seletores descendentes com espaço.
8. **Invalidação obrigatória de cache:** após atualizar `custom_css_code` no banco, executar `sudo -u www-data /usr/bin/php8.3 "$GLPI_DIR/bin/console" cache:clear` + `rm -rf "$GLPI_DIR/files/_cache/core"` e validar com `Ctrl+F5`.
9. **Segurança:** CSS **nunca** é controle de acesso. Jamais usar `display: none` como barreira de segurança — restringir sempre via Perfil (`ProfileRight`) ou backend PHP.
10. **Matriz de teste visual:** tela de login, barra superior (vertical e horizontal/Helpdesk), sidebar expandida e recolhida, Catálogo de Serviços, listas, chamado, módulo nativo **Forms**, abas do **Fields**, modais, modo escuro e troca dinâmica de Entidade na mesma sessão.
