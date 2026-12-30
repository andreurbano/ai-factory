---
description: Gera a estrutura completa (scaffold) de um novo plugin PHP 8.3+ para GLPI 12.0.3+ com PSR-4, ProfileRight, configuração por Entidade e Twig.
---

# Objetivo
Criar do zero um **novo plugin próprio para GLPI 12.0.3+** seguindo rigorosamente a skill `glpi-plugin-regras-negocio` e os padrões do ambiente INCQS (Apache `/public` local + container Nginx/Docker `dv-servicedesk` + Gitea).

# Passos Obrigatórios
1. **Validar Nativo vs Plugin:** antes de gerar arquivos, confirmar com base em `glpi-regras-negocio-catalogo.md` se a necessidade não é resolvida nativamente (Administração > Regras, Forms nativo, Fields ou CSS por Entidade).
2. **Coletar/confirmar parâmetros essenciais** (pergunte se o usuário não informou):
   - **Slug do plugin:** apenas letras minúsculas e números, **sem underscore** (`Plugin::PLUGIN_KEY_PATTERN = '/^[a-z0-9]+$/i'`, ex.: `incqsrules`, `incqsequip`).
   - **Nome legível e objetivo de negócio.**
   - **Diretório destino:** padrão `/var/www/html/servicedesk120003/plugins/<slug>` ou diretório `plugins/<slug>` no workspace atual.
   - **Entidades alvo** e **direitos iniciais** (`ProfileRight`).
3. **Conferir assinaturas no GLPI 12 instalado** (`/var/www/html/servicedesk120003/src/`) para `CommonDBTM`, `CommonGLPI`, `ProfileRight`, `Migration` e `Glpi\Plugin\Hooks`.
4. **Gerar o scaffold limpo (PHP 8.3+ com `declare(strict_types=1);`):**
   - `setup.php` (versão `1.0.0`, requisitos GLPI `12.0.0`–`12.0.99` e PHP `8.3+`, `$PLUGIN_HOOKS['csrf_compliant']['<slug>'] = true;` — nunca usar `Hooks::CSRF_COMPLIANT`, removida na 12.0.3 — e registro condicional de hooks/menus; assets em `public/js/` registrados como `'js/...'` sem o prefixo `public/`).
   - `hook.php` (`install` / `uninstall` idempotentes usando `Migration`).
   - `composer.json` (PSR-4 `GlpiPlugin\<SlugCapitalizado>\` → `src/`).
   - `src/Profile.php` (aba de permissões no cadastro de Perfis + `ProfileRight`, com `Profile::install()` 100% idempotente checando `(profiles_id, name)` via `$DB->request()` antes de `$DB->insert()` para suportar `plugin:install --force` sem erro `1062`).
   - `src/Config.php` (configuração/feature flags por Entidade `entities_id` + `is_recursive`; sempre tipar propriedades herdadas `public bool $dohistory` e `public static string $rightname`, e registrar `$CFG_GLPI['glpiitemtypetables'][$table] = $itemtype` caso o prefixo de tabela difira do slug).
   - `templates/` (base Twig com autoescape), `public/` (assets), `.gitignore` e `README.md` (arquitetura, tabelas, permissões, instalação CLI e rollback).
5. **Validar imediatamente:**
   - Rodar `/usr/bin/php8.3 -l` em todos os arquivos `.php` gerados.
   - Entregar os comandos exatos de permissões (`www-data`), `plugin:resume_execution`, `plugin:install`, `plugin:activate` e `cache:clear`.
   - Lembrar de registrar o plugin em `~/ai-factory/knowledge-base/glpi-regras-negocio-catalogo.md`.

# Regras
- Responda sempre em **português do Brasil**; identificadores de código (classes, métodos, tabelas, colunas) em **inglês**.
- Nunca alterar arquivos core do GLPI; nunca hardcodear `/servicedesk_prd/` ou `/servicedesk120003/` em URLs (usar `Html::getPrefixedUrl()` / `$CFG_GLPI['root_doc']`); lembrar que no GLPI 12 `$CFG_GLPI` é `Glpi\Config\ConfigContainer` (`\ArrayAccess`, não `array`); usar `GLPI_LOCAL_I18N_DIR` para overrides de tradução e `Hooks::ADD_CSS_ANONYMOUS_PAGE` / `Hooks::ADD_JAVASCRIPT_ANONYMOUS_PAGE` fora de `Session::getLoginUserID()` para páginas pré-login e `/ReAuth/Prompt`; nunca chamar `Html::redirect()` dentro de `Hooks::POST_INIT` (roda no `PostBootEvent` antes do `HttpKernel`); e nunca gravar credenciais.

# Formato de Saída
- Árvore de arquivos criados com links clicáveis.
- Resultado da checagem de sintaxe PHP 8.3 (`php -l`).
- Comandos exatos para instalar/ativar no ambiente local e próximos passos (ex.: rodar `/nova-regra-plugin-glpi` para adicionar o primeiro cadastro de regra).
