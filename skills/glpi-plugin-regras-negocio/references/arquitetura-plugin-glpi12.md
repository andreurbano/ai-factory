# Arquitetura Moderna de Plugins no GLPI 12.0.3+ (PHP 8.3+)

> **Verificação obrigatória:** antes de criar classes/rotas, conferir no código instalado (`/var/www/html/servicedesk_prd/src/Plugin.php` e `src/Glpi/Plugin/Hooks.php`) as assinaturas exatas da versão em uso.

---

## 1. Estrutura de Diretórios Padrão

```text
plugins/<slug>/                     # slug apenas [a-z0-9]+ (ex.: incqsrules)
├── setup.php                       # constantes, plugin_version_<slug>(), plugin_init_<slug>()
├── hook.php                        # plugin_<slug>_install(), plugin_<slug>_uninstall()
├── composer.json                   # dependências próprias (Guzzle/CSV se necessário) + PSR-4
├── src/                            # autoload automático: GlpiPlugin\<SlugCapitalizado>\
│   ├── Profile.php                 # aba de permissões no cadastro de Perfis (ProfileRight)
│   ├── Config.php                  # configurações gerais / feature flags por Entidade
│   ├── RuleDefinition.php          # exemplo de cadastro CRUD (CommonDBTM)
│   ├── Service/
│   │   └── RuleEngineService.php   # lógica de negócio testável e desacoplada de hooks
│   └── Hook/
│       └── TicketHooks.php         # adaptador fino entre $PLUGIN_HOOKS e RuleEngineService
├── front/                          # endpoints de páginas CRUD (listagem e formulário)
│   ├── ruledefinition.php
│   └── ruledefinition.form.php
├── ajax/                           # endpoints JSON (Session::checkLoginUser() + checkRight())
├── templates/                      # Twig acessado via '@<slug>/arquivo.html.twig'
│   └── ruledefinition.form.html.twig
├── public/                         # assets públicos (css/, js/, img/) servidos sob /public
├── locales/                        # traduções gettext (.pot / .po / .mo)
├── tests/                          # testes unitários/funcionais
└── README.md                       # documentação técnica, tabelas, direitos e rollback
```

> **Autoload nativo e convenção de slug/tabelas do GLPI 12:**
> - Em `src/Plugin.php`, o core valida o diretório do plugin com `Plugin::PLUGIN_KEY_PATTERN = '/^[a-z0-9]+$/i'` (underscores `_` são **rejeitados** com `"Invalid plugin directory"` — usar `incqsequip`, nunca `incqs_equip`).
> - O autoloader registra automaticamente `GlpiPlugin\<UcfirstSlug>\` apontando para `plugins/<slug>/src/`. Evite misturar classes soltas em `inc/` em plugins novos.
> - Se o prefixo das tabelas diferir do slug do plugin (ex.: plugin `incqsequip` gerenciando tabelas encurtadas `glpi_plugin_equip_*`), é obrigatório sobrescrever `public static function getTable($classname = null): string` em cada modelo **e** registrar o mapa reverso em `plugin_init_<slug>()` (`$CFG_GLPI['glpiitemtypetables'][$table] = $itemtype`, validando `is_array($CFG_GLPI) || $CFG_GLPI instanceof \ArrayAccess`) para que `getItemTypeForTable()`, histórico (`Log`) e buscas funcionem corretamente.

---

## 2. `setup.php` (PHP 8.3+ / Strict Types)

```php
<?php

declare(strict_types=1);

use Glpi\Plugin\Hooks;
use GlpiPlugin\Incqsrules\Hook\TicketHooks;
use GlpiPlugin\Incqsrules\Profile;
use GlpiPlugin\Incqsrules\RuleDefinition;

define('PLUGIN_INCQSRULES_VERSION', '1.0.0');
define('PLUGIN_INCQSRULES_MIN_GLPI', '12.0.0');
define('PLUGIN_INCQSRULES_MAX_GLPI', '12.0.99');

function plugin_init_incqsrules(): void
{
    global $PLUGIN_HOOKS;

    // ATENÇÃO GLPI 12.0.3+: Hooks::CSRF_COMPLIANT foi removida do enum/classe Hooks;
    // usar sempre a chave string 'csrf_compliant' (como faz o plugin oficial fields).
    $PLUGIN_HOOKS['csrf_compliant']['incqsrules'] = true;

    if (!Plugin::isPluginActive('incqsrules')) {
        return;
    }

    // Hooks de negócio executam mesmo em CLI/API (validar permissões dentro do serviço)
    $PLUGIN_HOOKS[Hooks::PRE_ITEM_ADD]['incqsrules'] = [
        Ticket::class => [TicketHooks::class, 'preItemAdd'],
    ];
    $PLUGIN_HOOKS[Hooks::PRE_ITEM_UPDATE]['incqsrules'] = [
        Ticket::class => [TicketHooks::class, 'preItemUpdate'],
    ];

    // Abas e menus apenas com sessão autenticada
    if (Session::getLoginUserID()) {
        Plugin::registerClass(Profile::class, ['addtabon' => [\Profile::class]]);

        if (Session::haveRight(RuleDefinition::$rightname, READ)) {
            $PLUGIN_HOOKS[Hooks::MENU_TOADD]['incqsrules'] = [
                'config' => RuleDefinition::class,
            ];
        }
    }
}

function plugin_version_incqsrules(): array
{
    return [
        'name'         => 'INCQS Regras de Negócio',
        'version'      => PLUGIN_INCQSRULES_VERSION,
        'author'       => 'SGTI / INCQS Fiocruz',
        'license'      => 'GPLv3+',
        'requirements' => [
            'glpi' => [
                'min' => PLUGIN_INCQSRULES_MIN_GLPI,
                'max' => PLUGIN_INCQSRULES_MAX_GLPI,
            ],
            'php' => [
                'min' => '8.3',
            ],
        ],
    ];
}

function plugin_incqsrules_check_prerequisites(): bool
{
    return version_compare(PHP_VERSION, '8.3.0', '>=');
}

function plugin_incqsrules_check_config(bool $verbose = false): bool
{
    return true;
}
```

---

## 3. `hook.php` com `Migration` Idempotente

```php
<?php

declare(strict_types=1);

use GlpiPlugin\Incqsrules\Profile;
use GlpiPlugin\Incqsrules\RuleDefinition;

function plugin_incqsrules_install(): bool
{
    $migration = new Migration(PLUGIN_INCQSRULES_VERSION);

    RuleDefinition::install($migration);
    Profile::install($migration);

    $migration->executeMigration();

    return true;
}

function plugin_incqsrules_uninstall(): bool
{
    $migration = new Migration(PLUGIN_INCQSRULES_VERSION);

    RuleDefinition::uninstall($migration);
    Profile::uninstall($migration);

    $migration->executeMigration();

    return true;
}
```

### Regras para Migrations em Plugins
- Verificar sempre `$DB->tableExists($table)` e `$DB->fieldExists($table, $field)` antes de criar/alterar.
- Usar engine `InnoDB`, `utf8mb4` e colunas unsigned `int unsigned` consistentes com o schema do GLPI 12 (`$default_charset = DBConnection::getDefaultCharset()`, `$default_collation = DBConnection::getDefaultCollation()`, `$default_key_sign = DBConnection::getDefaultPrimaryKeySignOption()`).
- Registrar chaves estrangeiras/índices para `entities_id`, `is_recursive`, `is_active` e códigos únicos (`rule_code`).
- Nunca executar `DROP TABLE` sem que esteja explicitamente dentro de `uninstall()` e documentado no `README.md` do plugin.

---

## 4. Cuidados de Portabilidade (Local Apache vs Docker Nginx)
- **Assets sob `public/`:** colocar CSS/JS/imagens do plugin em `plugins/<slug>/public/` (ex.: `plugins/incqsui/public/js/user-header.js`), **mas registrar no hook SEM o prefixo `public/`**:
  ```php
  $PLUGIN_HOOKS[Hooks::ADD_JAVASCRIPT]['incqsui'][] = 'js/user-header.js';
  ```
  O roteador do GLPI 12 resolve automaticamente `/plugins/<slug>/js/...` para `plugins/<slug>/public/js/...` tanto no Apache local (`/servicedesk120003/`) quanto no Nginx/Docker (`/`). Jamais hardcodear `/servicedesk120003/plugins/...`.
- **Dependências:** `Guzzle` e `league/csv` foram removidos do core no GLPI 12; se necessários, declarar no `composer.json` do plugin e incluir `vendor/autoload.php` com cuidado para não colidir com o autoloader do core.
- **CLI de gerenciamento no GLPI 12:**
  ```bash
  sudo -u www-data /usr/bin/php8.3 /var/www/html/servicedesk120003/bin/console plugin:resume_execution --no-interaction
  sudo -u www-data /usr/bin/php8.3 /var/www/html/servicedesk120003/bin/console plugin:install <slug> --force --no-interaction
  sudo -u www-data /usr/bin/php8.3 /var/www/html/servicedesk120003/bin/console plugin:activate <slug> --no-interaction
  ```

---

## 5. Redirecionamento e Menu no Self-Service (`Hooks::POST_INIT` + `Hooks::REDEFINE_MENUS`)

Padrão validado em produção local no plugin `incqsui` (`1.1.0`) para customizar a página inicial e a navegação da interface simplificada (`helpdesk`) sem tocar em nenhum controller ou template Twig do core:

1. **Ordem real de execução no Kernel do GLPI 12 (`src/Glpi/Kernel/ListenersPriority.php`):**
   - `InitializeDbConnection` (`190`) → `LoadLegacyConfiguration` (`170`) → `SessionStart` (`130`) → `InitializePlugins` (`90`, que dispara `Hooks::POST_INIT`) → `HttpKernel::handle()` (onde atuam `PluginsRouterListener`, controllers e `RedirectExceptionListener`).
2. **Armadilha crítica do `Html::redirect()` dentro de `Hooks::POST_INIT`:**
   - No GLPI 12, `Html::redirect()` lança `Glpi\Exception\RedirectException`, que só é convertida em HTTP `302` pelo `RedirectExceptionListener` **durante** `HttpKernel::handle()`.
   - Como `POST_INIT` roda ainda no `PostBootEvent`, chamar `Html::redirect()` ali pode gerar exceção não tratada. Para redirecionamento server-side em `POST_INIT`, usar `header('Location: ' . Html::getPrefixedUrl($route), true, 302); exit;` **sempre** com todas as guardas:
     - `PHP_SAPI !== 'cli'` e `!headers_sent()`
     - `empty($CFG_GLPI['maintenance_mode'])`
     - `$_SERVER['REQUEST_METHOD'] === 'GET'` e não-AJAX (`X-Requested-With !== xmlhttprequest`)
     - `Session::getLoginUserID()` e `Session::getCurrentInterface() === 'helpdesk'` (nunca afetar `central`)
     - `!Session::mustChangePassword()` e respeito a parâmetros especiais (`?classic_home=1`, `active_entity`, `is_recursive`)
     - Match exato do caminho relativo ao `$CFG_GLPI['root_doc']` (ex.: `/Helpdesk` e `/front/helpdesk.public.php`, ignorando `/Helpdesk/Search` e `/Helpdesk/Translation/...`)
     - `Entity::isServiceCatalogEnabled()` antes de enviar para `/ServiceCatalog`
3. **Resolução nativa do Catálogo de Serviços (`?category=<ID>`):**
   - `public/js/modules/Forms/ServiceCatalogController.js` lê automaticamente `?category=<ID>` da query string e carrega `/ServiceCatalog/Items?category=<ID>` com *breadcrumb* completo.
   - Redefinir `$menu['home']['default'] = '/ServiceCatalog?category=' . $cat_id` em `Hooks::REDEFINE_MENUS` (somente em `helpdesk`) mantendo `$menu['create_ticket']['default'] = '/ServiceCatalog'`, e sincronizar a classe `.active` / `aria-current="page"` via JS quando o usuário navega entre a Entidade padrão e outras categorias.

---

## 6. Páginas Anônimas (`Hooks::ADD_CSS_ANONYMOUS_PAGE`), Abas no Servidor, ECharts Zero-Flash e CSS Modular

Padrões validados no plugin `incqsui` (`1.7.0`) para evoluir a identidade visual e fluxos de navegação sem editar Twig nem penalizar performance:

1. **CSS/JS em páginas anônimas (Login, Recuperação de Senha e Formulários Públicos):**
   - `Hooks::ADD_CSS` / `Hooks::ADD_JAVASCRIPT` **não** são carregados antes da autenticação (`PluginExtension::getPluginsCssFiles(true)` usa `Hooks::ADD_CSS_ANONYMOUS_PAGE`).
   - Registrar `$PLUGIN_HOOKS[Hooks::ADD_CSS_ANONYMOUS_PAGE]['<slug>'][] = 'css/login-theme.css';` **fora** do bloco `if (Session::getLoginUserID())` no `setup.php` (sem o prefixo `public/`). Folhas usadas tanto em sessões autenticadas quanto anônimas (ex.: `css/form-renderer.css` para formulários públicos `/Form/Render/{id}`) devem ser registradas em **ambos** `Hooks::ADD_CSS` e `Hooks::ADD_CSS_ANONYMOUS_PAGE`.
2. **Reestilização Zero-Flash de ECharts no Dashboard (`public/js/admin-dashboard.js`) via `Proxy`:**
   - **Armadilha crítica Webpack:** no GLPI 12, `public/lib/echarts.js` expõe `echarts.init` via getter *read-only* (`Object.defineProperty(exports, key, { get })`); atribuir `echartsObj.init = ...` falha em `strict mode`. Envolver o módulo com **`new Proxy(echartsObj, { get })`** (sem mutar o objeto original) dentro da armadilha síncrona `Object.defineProperty(window, 'echarts', { get, set })` no `<head>`.
   - **Nunca** usar `MutationObserver` em `document.body` (dispara a cada tick de `animateNumbers()`) nem polling `setInterval` após `DOMContentLoaded` (causa flash de cores antigas e reanimação dupla).
   - Decorar `option` na primeira chamada `instance.setOption(option)` **somente quando `option.series` estiver presente** (ignorando chamadas leves de hover `{ toolbox: { show } }`), aplicando **paleta multicolorida editorial de 10 cores liderada pela Entidade ativa** em `bar`, `pie`/`donut` (preservando fatia vazia de semi-donut `half`) e `line`/`area`, com `animationDuration: 320`, `animationDurationUpdate: 0` e cache único de `getComputedStyle`.
3. **Estabilidade do Dashboard sob Apache/WSL2:**
   - O modo `GLPI_AJAX_DASHBOARD = 1` dispara `early_cards_script` + 4 streams paralelos (`POST /Dashboard/Cards`). Em ambientes onde o streaming chunked paralelo trava por 30s (`card-error`), definir `define('GLPI_AJAX_DASHBOARD', false);` no arquivo oficial `config/local_define.php` (carregamento único via `POST /ajax/dashboard.php?action=get_cards`) e manter `SetEnv no-gzip 1` em `<Location "/<slug>/Dashboard/Cards">` no Apache.
4. **Aba ativa da `Central` no servidor (`Session::setActiveTab`) — nunca clicar abas no `DOMContentLoaded`:**
   - Scripts registrados em `Hooks::ADD_JAVASCRIPT` carregam no `<head>`, executando seu `DOMContentLoaded` **antes** do script inline gerado por `Ajax::createTabs()` anexar o listener `shown.bs.tab`. Disparar `dashTab.click()` nesse momento marca a aba como `.active` prematuramente e impede o `GET /ajax/common.tabs.php?_glpi_tab=Central$0`, deixando o painel em branco.
   - Sempre forçar a aba ativa no servidor dentro de `Hooks::POST_INIT` (`Session::setActiveTab('Central', 'Central$0')` quando `GET /front/central.php` ou `/Central`, `interface === 'central'`, `!isset($_GET['forcetab'])` e `\Glpi\Dashboard\Grid::canViewOneDashboard()`).
5. **Redirecionamento pós-troca de perfil para `central` (`_redirected_from_profile_selector`):**
   - Ao selecionar um perfil da interface padrão (ex.: **Administrador**) no seletor do cabeçalho, `ChangeProfileController` retorna à URL anterior com `?_redirected_from_profile_selector=true`. Interceptar esse parâmetro em `Hooks::POST_INIT` quando `Session::getCurrentInterface() === 'central'`, forçar `Session::setActiveTab('Central', 'Central$0')` (se `Grid::canViewOneDashboard()`) e redirecionar (`302`) para `Html::getPrefixedUrl('/front/central.php')` (URL limpa, sem loop).
6. **Modularidade de CSS e cache-busting:**
   - Separar folhas CSS por contexto em `public/css/` (`login-theme.css`, `global-surfaces.css`, `helpdesk-home.css`, `form-renderer.css`, `admin-dashboard.css`, `tickets-search.css`, `ticket-form.css`, `mreporting.css`) e incrementar `PLUGIN_<SLUG>_VERSION` em `setup.php` a cada alteração de asset para garantir invalidação automática de cache no navegador.

---

## 7. Sobrescrita Oficial de Traduções (`GLPI_LOCAL_I18N_DIR`), JS Anônimo e `$CFG_GLPI` como `ConfigContainer`

Padrões validados no plugin `incqsui` (`1.9.4`–`1.9.8`) para customizar textos, títulos de aba e comportamento pré-login sem tocar em nenhum arquivo core ou `.po/.mo`:

1. **`$CFG_GLPI` é `Glpi\Config\ConfigContainer` (`implements \ArrayAccess`), NÃO `array`:**
   - No GLPI 12 (`src/Glpi/Config/ConfigContainer.php`), `is_array($CFG_GLPI)` retorna **`false`**. Qualquer código de plugin que cheque `if (is_array($CFG_GLPI))` antes de ler/gravar `$CFG_GLPI['app_name']` (ou outra chave) falhará silenciosamente.
   - Sempre escrever:
     ```php
     if (is_array($CFG_GLPI) || $CFG_GLPI instanceof \ArrayAccess) {
         $CFG_GLPI['app_name'] = 'ServiceDesk';
     }
     ```
   - Definir `app_name` em `plugin_init_<slug>()` e `Hooks::POST_INIT` atualiza automaticamente `<title>` (`templates/layout/parts/head.html.twig`), o rodapé automático de notificações (`NotificationTemplate.php`) e o emissor TOTP/2FA (`TOTPManager.php`).
2. **Sobrescrita oficial de traduções via `GLPI_LOCAL_I18N_DIR` (`files/_locales/`):**
   - `Session::loadLanguage()` e `Plugin::loadLang()` carregam automaticamente arquivos PHP (`Laminas\I18n\Translator\Loader\PhpArray`) em `GLPI_LOCAL_I18N_DIR/core_*/<lang>.php` (para o domínio `glpi`) e `GLPI_LOCAL_I18N_DIR/<plugin>_*/<lang>.php` (para domínios de plugins) **após** o `.mo` oficial, mesclando chaves via `array_replace` sem precisar de `msgfmt` e preservando a `pluralRule` do `.mo`.
   - Suporta strings simples (`'Home' => 'Início'`) e plurais (`'GLPI Object' => ['Objeto do ServiceDesk', 'Objetos do ServiceDesk', 'Objetos do ServiceDesk']`).
   - Ao auto-provisionar esses arquivos no volume persistente (em `install()` e no fast-path de 1 `stat()` em `POST_INIT`), invalidar o cache de traduções com `(new \Glpi\Cache\CacheManager())->getTranslationsCacheInstance()->clear()` e, em requisições web (`PHP_SAPI !== 'cli'`), chamar `Session::loadLanguage('', true)` para efeito imediato na primeira requisição; remover os arquivos e limpar o cache em `uninstall()`.
3. **JavaScript em páginas anônimas (`Hooks::ADD_JAVASCRIPT_ANONYMOUS_PAGE`):**
   - `page_card_notlogged.html.twig` (usado em Login, `/ReAuth/Prompt`, Recuperação de senha e 2FA) carrega scripts via `get_plugins_js_scripts_files(true)`.
   - Registrar `$PLUGIN_HOOKS[Hooks::ADD_JAVASCRIPT_ANONYMOUS_PAGE]['<slug>'][] = 'js/login-theme.js';` **fora** de `if (Session::getLoginUserID())` para garantir execução tanto antes do login quanto em `/ReAuth/Prompt` (onde o usuário já possui sessão ativa).
