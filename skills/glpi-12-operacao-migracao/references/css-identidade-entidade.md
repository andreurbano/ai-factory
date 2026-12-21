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
5. **Interfaces completas do GLPI 12 via plugin `incqsui` (`1.8.14`) — Login, `/ReAuth/Prompt`, Perfil Usuário (`body.helpdesk`), Formulários (`#forms_form_answers`), Central/Dashboard (`body.central`), Grids de Chamados e Usuários (`.search_page`), Edição de Chamados e Cadastro de Usuários (`ticket-form.css`), Listas suspensas (`/front/dropdown.php`) e Hubs de ação (`/front/ldap.php`):**
   - **Sidebar sem scrollbar permanente (setas ▲▼) e sem botão `<< Recolher menu`:** sobrescrever `overflow-y: scroll` em `.navbar-vertical.navbar-expand-lg` apenas no desktop (`>= 1200px`, mantendo `overflow: visible` em mobile/tablet `<= 1199.98px` para não cortar `.user-menu` e em `body.navbar-collapsed`); ocultar `.reduce-menu` via CSS.
   - **Cabeçalho superior sem linhas duplas e barra unificada mobile/tablet (`<= 1199.98px`):** zerar `--tblr-navbar-border-width`, aplicar filete superior degradê `3px` + divisória `::after` suave (sem `backdrop-filter: blur()` em headers fixos); em `<= 1199.98px`, unificar `[☰] — Logo centralizado — [Avatar v]` em `body.central` e `body.helpdesk` (restringindo `display: inline-flex` do `.navbar-toggler` a `@media (max-width: 1199.98px)`).
   - **Abas e controles do Dashboard (`admin-dashboard.css` + `admin-dashboard.js`):** ocultar `#tabspanel` da Central, `.filters_toolbar`, `.toolbar .filter-dashboard` e `.toolbar .night-mode` apenas via CSS enquanto `Hooks::POST_INIT` força `Session::setActiveTab('Central', 'Central$0')` no servidor; manter `.tab-content.card:has(.dashboard)` transparente e sem borda, excluindo `.tab-content`, `.search-card`, `.timeline-content`, `:has([data-glpi-service-catalog-items])`, `:has(.dropdowns-list)` e `:has(> .list-group)` na regra genérica `body.central .page-body .card`.
   - **Listagens/Grids de Chamados e Usuários (`tickets-search.css`):** estilizar `.search_page` / `.search-card` / `table.search-results` sob `html:not([data-glpi-theme-dark="1"])` com ocultação exclusiva de `/ Assistência / Chamados`, `+ Adicionar` e `Kanban global` em `Assistência > Chamados`, linhas compactas (~36 px), avatares `26×26px` em `/front/user.php` e `.search-footer .page-infos` sem sobrepor `<<`. **Cuidados críticos:** manter `.table-responsive-lg { overflow: visible !important }` em `>= 992px` (não aplicar `overflow-x: auto` no desktop, pois quebra `thead:first-child th` sticky em `top: 47px` dentro de `.search-container`; restringir `overflow: auto; max-height` + `top: 0` a `<= 991.98px`) e escopar sempre `td[data-searchopt-content-id]` por `form[data-search-itemtype="Ticket"]` vs `form[data-search-itemtype="User"]`.
   - **Edição de Chamados (`/front/ticket.form.php`) e Cadastro de Usuários (`/front/user.form.php` / `preference.php`) (`ticket-form.css`):** estabilizar `.navigationheader` com CSS Grid de 3 colunas (`>= 768px`, corrigindo o bug do core em `<= 1200px`) e 2 linhas (`<= 767.98px`); converter `#tabspanel` em faixa horizontal de pílulas no tablet vertical (`768px–991.98px`, sobrescrevendo `d-md-block` e `min-width: 200px` do `Ajax.php`); substituir o verde `#155210` do `ITILContent` pela paleta da Entidade; unificar canvas de `.itil-right-side` + cards brancos flutuantes nas seções accordion e `.asset` forms com rótulos empilhados (`100%`) e 2 colunas no tablet vertical. **Armadilha crítica:** **nunca** usar `body:has(form[action*="/front/user.form.php"])` como seletor de página (casa com o `<form name="switchlang">` global de `user_header.html.twig` e colapsa o Dashboard) — usar `body:has(#itil-object-container, #navigationheader, .asset #main-form)` e restringir `align-items: flex-start` apenas a `.card-tabs.vertical`.
   - **Perfil Usuário, Catálogo de Serviços (`helpdesk-home.css`) e Cadastros de Formulários (`form-renderer.css`):** barra institucional enxuta de breadcrumb/cabeçalho com filete esquerdo e ícone via SVG `mask`, concatenação `Nome - Descrição` inline via `.form-description:has(*)::before`, ocultar `.page-header` vazio em `main#page:has(#forms_form_answers) > .page-header`, cards responsivos (`3/2/1` colunas com `min-width: 0` e `overflow-wrap: anywhere`, mantendo paridade de especificidade entre desktop e `@media`), Select2 e TinyMCE na paleta da Entidade.
   - **Listas suspensas (`/front/dropdown.php`) e Hubs de ação (`/front/ldap.php`, Regras, Notificações):** `#filter-dropdown` com filete esquerdo `4px`, cards brancos de categoria com filete superior `3px` e micro-badges `30px` (2 colunas no tablet vertical); hubs `.container > .row.justify-content-evenly > [class*="col-"] > .card:has(> .list-group)` centralizados (`max-width: 560px` quando `:only-child`), micro-badges `34px`, seta `›` e hover quente.
   - **Login, `/ReAuth/Prompt`, Recuperação de senha e 2FA (`login-theme.css`):** registrar via `Hooks::ADD_CSS_ANONYMOUS_PAGE` (fora de `Session::getLoginUserID()`), ocultando o botão `Ajuda` e substituindo o logo preto padrão do GLPI via caminho relativo `url("../img/logo_incqs_service_desk_C_pequeno.png")` (100% portátil entre Apache local e Nginx Docker), harmonizando `Confirmação necessária`, alerta `Área sensível` e botões `Cancelar`/`Verificar`.
6. **Portabilidade de URLs entre Apache local e Nginx Docker:**
   - Localmente o ServiceDesk 12 roda em `/servicedesk120003/`; no container `dv-servicedesk` roda na raiz `/`.
   - Ao publicar no ambiente containerizado (`091`), reescrever `/servicedesk120003/pics/` → `/pics/` no `custom_css_code` e `text_login`.
7. **Sanitização (`strip_tags`):** nunca usar `<` ou `>` (inclusive combinador filho `>`) no `custom_css_code` — usar seletores descendentes com espaço.
8. **Invalidação obrigatória de cache:** após atualizar `custom_css_code` no banco, executar `sudo -u www-data /usr/bin/php8.3 "$GLPI_DIR/bin/console" cache:clear` + `rm -rf "$GLPI_DIR/files/_cache/core"` e validar com `Ctrl+F5`.
9. **Segurança:** CSS **nunca** é controle de acesso. Jamais usar `display: none` como barreira de segurança — restringir sempre via Perfil (`ProfileRight`) ou backend PHP.
10. **Matriz de teste visual:** tela de login, barra superior (vertical e horizontal/Helpdesk), sidebar expandida e recolhida, Catálogo de Serviços, listas, chamado, módulo nativo **Forms**, abas do **Fields**, modais, modo escuro e troca dinâmica de Entidade na mesma sessão.
