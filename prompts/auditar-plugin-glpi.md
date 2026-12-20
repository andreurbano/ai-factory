---
description: Executa auditoria técnica e de segurança especializada em plugins GLPI 12.0.3+ (PHP 8.3+, permissões, anti-IDOR, SQL, hooks, migrations e portabilidade INCQS).
---

# Objetivo
Realizar uma auditoria rigorosa em um plugin próprio de **GLPI 12.0.3+** (complementar ao `/code-review`), validando compatibilidade real com PHP `8.3+`, segurança server-side, isolamento multi-entidade e aderência ao ambiente INCQS (Apache `/public` local + Docker/Nginx `dv-servicedesk`).

# Passos Obrigatórios
1. Identifique o diretório do plugin (ou diff Git atual) e inspecione `setup.php`, `hook.php`, `composer.json`, `src/`, `front/`, `ajax/`, `templates/` e `public/`.
2. Execute (quando acessível no workspace) verificação de sintaxe com `/usr/bin/php8.3 -l` em todos os arquivos `.php` (exceto `vendor/`).
3. Audite obrigatoriamente os **8 eixos críticos do GLPI 12.0.3+**:
   - **Compatibilidade GLPI 12 & PHP 8.3+:** `declare(strict_types=1);`, tipagem estrita em overrides de `CommonGLPI`/`CommonDBTM`, `Session::haveRight()` tratado como `bool`, zero uso de libs removidas do core (`Guzzle`, `league/csv`) sem `composer.json` próprio, zero alteração em arquivos do core.
   - **Autenticação e Autorização (Server-Side):** toda página `front/`, ação POST e endpoint `ajax/` chama `Session::checkLoginUser()` e `Session::checkRight()` / `$item->check()`.
   - **Isolamento Multi-Entidade (Anti-IDOR):** consultas e mutações respeitam `entities_id`, `is_recursive` (`getEntitiesRestrictCriteria`) e `Session::haveAccessToEntity()`.
   - **Banco de Dados e Anti-SQLi:** zero SQL concatenado (uso exclusivo da query builder `$DB->request()` / `insert()` / `update()` / `delete()`); `Migration` idempotente (`tableExists`/`fieldExists`) e `uninstall()` limpo.
   - **XSS e CSRF:** saída em Twig com autoescape, sem `{# raw #}` / `|raw` inseguro, chave string `$PLUGIN_HOOKS['csrf_compliant']['<slug>'] = true;` (sinalizar como **Crítico** qualquer uso de `Hooks::CSRF_COMPLIANT`, pois foi removida na 12.0.3 e aborta o `Plugin::load()`), sem gambiarras legadas de `_glpi_csrf_token`.
   - **Hooks e Idempotência:** prevenção contra loop infinito em `ITEM_UPDATE`/`ITEM_ADD`, tratamento seguro quando `$item->input === false`, tolerância se o plugin `fields` estiver inativo, feature flag `is_active` por Entidade; em `Hooks::POST_INIT`, sinalizar como **Crítico** qualquer chamada a `Html::redirect()`/`RedirectException` (pois `PostBootEvent` roda antes de `HttpKernel::handle()`) e exigir guardas de CLI, AJAX, manutenção, `mustChangePassword()`, `interface` (`helpdesk` vs `central`) rota relativa ao `$CFG_GLPI['root_doc']` (`Html::getPrefixedUrl()`) e garantia de ausência de loop em redirects (ex.: consumir `_redirected_from_profile_selector` levando a URL limpa `/front/central.php`).
   - **Portabilidade INCQS (`/public` + Docker/Nginx + Performance e Responsividade Frontend):** assets físicos em `public/` registrados nos hooks `Hooks::ADD_JAVASCRIPT`/`Hooks::ADD_CSS` (e `Hooks::ADD_CSS_ANONYMOUS_PAGE` **fora** de `Session::getLoginUserID()` quando o alvo incluir Tela de Login ou formulários públicos) **sem** o prefixo `public/` (`'js/...'`, `'css/...'`), nenhuma URL hardcoded com `/servicedesk_prd/` ou `/servicedesk120003/`, evitar `MutationObserver` pesado em `document.body`, `backdrop-filter: blur()` em headers fixos (preferir `Proxy` síncrono em `window.echarts` em passagem única com `ResizeObserver` desconectado em `isDisposed()`/`!isConnected` e `axisLabel.hideOverlap` — sinalizar como **Crítico/Importante** qualquer reatribuição direta `echarts.init = ...`, pois `public/lib/echarts.js` no GLPI 12 expõe getters *read-only* do Webpack), garantir `min-width: 0` + `overflow-wrap: anywhere` em cards flex, ordenação lógica responsiva em grids, `overflow: visible` em barras superiores mobile/tablet (`<= 1199.98px`, nunca deixando `overflow-x: hidden` cortar `.user-menu` nem `display: inline-flex` do `.navbar-toggler` vazar no desktop `>= 1200px`), paridade de especificidade CSS entre base e `@media` responsivos e ausência de `.page-header` vazio/espaços duplicados em `page_without_tabs.html.twig`, exclusão de `.tab-content` e `[data-glpi-service-catalog-items]` em regras genéricas `body.central .card` (evitando recriar caixa externa no Dashboard ou bloquear hover do Catálogo) e interceptação de `setOption({ toolbox })` sem `option.series` no ECharts, evitar cliques JS prematuros em abas `#tabspanel` no `DOMContentLoaded` (forçar abas no servidor com `Session::setActiveTab()` em `Hooks::POST_INIT`), incrementar `PLUGIN_<SLUG>_VERSION` ao alterar assets CSS/JS ou arquivos auto-provisionados; caso o plugin auto-provisione assets para `GLPI_PICTURE_DIR`, exigir diretório fonte fixo, `basename()`, checagem `is_writable()`, fast-path por marcador de versão (1 `stat()` por request) e zero impacto se o volume estiver read-only; sem `.git` aninhado, sem `chmod 777` e sem credenciais/PII em código ou logs.
   - **Integrações & SSRF:** chamadas HTTP externas com timeout, validação TLS e documentação de liberações SSRF quando apontarem para rede interna.

# Regras
- Responda sempre em **português do Brasil**.
- Seja objetivo e direto: cite arquivo e linha exata (`[arquivo.php](file:///...#L10-L20)`) para cada achado.
- Nunca afirme que rodou testes ou verificações que não foram efetivamente executados.

# Formato de Saída
1. **Veredito:** `APROVADO`, `APROVADO COM RESSALVAS` ou `BLOQUEADO PARA MERGE`.
2. **Achados por Severidade:**
   - 🔴 **Crítico / Bloqueante** (segurança, quebra fatal PHP 8.3/GLPI 12, vazamento cross-entity/segredo)
   - 🟠 **Importante** (idempotência, performance, migrations, portabilidade Apache/Docker)
   - 🟡 **Sugestão de Melhoria** (clareza, testes, manutenibilidade)
3. **Checklist de Comandos de Verificação Final** (`php -l`, ciclo CLI `install/activate`, logs `php-errors.log`/`sql-errors.log`).
