---
description: Modela e implementa um novo cadastro CRUD de regra de negócio customizada (CommonDBTM + Migration + Twig + Hook/Serviço) em um plugin GLPI 12.0.3+.
---

# Objetivo
Guiar o desenho e a implementação completa de um **cadastro de regra de negócio não existente no GLPI padrão** dentro de um plugin GLPI `12.0.3+`, seguindo a skill `glpi-plugin-regras-negocio`.

# Passos Obrigatórios
1. **Filtro Nativo vs Plugin:** validar explicitamente por que **Administração > Regras**, **Forms nativo** ou **Plugin Fields** não resolvem o caso.
2. **Desenho antes do código (apresentar e confirmar se houver ambiguidade):**
   - **Plugin alvo** (`plugins/<slug>/`) e **código estável da regra** (`rule_code`).
   - **Escopo Multi-Entidade:** quais Entidades (`CRA`, `LABMET`, `CiBio`, `SGT`, `SGTI`, `ATPI` ou raiz), política de herança (`is_recursive`) e precedência.
   - **Atores e Direitos (`ProfileRight`):** quem consulta, quem cadastra/altera, quem sofre o efeito.
   - **Modelo de Dados:** tabela `glpi_plugin_<slug>_*` com `entities_id`, `is_recursive`, `is_active`, `parameters` (JSON validado) e colunas específicas; relação 1:N (`CommonDBChild`) se houver critérios/faixas múltiplas.
   - **Gatilho e Ação:** `PRE_ITEM_ADD`, `ITEM_ADD`, `PRE_ITEM_UPDATE`, `ITEM_UPDATE`, `CronTask` ou integração Forms/Fields; estratégia de bloqueio (`$item->input = false`) ou efeito colateral idempotente.
3. **Conferir assinaturas no core GLPI 12 instalado** antes de gerar código PHP 8.3+ estrito.
4. **Implementar de forma completa e segura:**
   - `Migration` idempotente (`tableExists`/`fieldExists`) integrada ao `hook.php`.
   - Classe `CommonDBTM` com tipagem estrita PHP 8.3 (`public static string $rightname`, `public bool $dohistory = true`), mapa reverso `$CFG_GLPI['glpiitemtypetables'][$table] = $itemtype` (caso o prefixo de tabela difira do slug), `prepareInputForAdd`/`Update` (validando JSON com `json_validate()`), `rawSearchOptions()` (sem re-adicionar `'id' => '86'`, já registrado pelo `parent::rawSearchOptions()`) e `showForm()` usando Twig (`@<slug>/*.html.twig`, com `{% set no_header = no_header|default(not item.isNewItem() and not _get._in_modal|default(false)) %}` antes de incluir `components/form/header.html.twig`).
   - Endpoints `front/*.php` e `front/*.form.php` protegidos por `Session::checkRight()` e `$item->check(...)` (anti-IDOR).
   - Serviço de domínio (`src/Service/`) + adaptador fino de hook (`src/Hook/`) registrado em `setup.php`.
5. **Validar e documentar:**
   - Executar `/usr/bin/php8.3 -l` em todos os arquivos `.php` alterados.
   - Entregar a **matriz de testes obrigatórios** (entidade ativa, entidade sem regra, herança `is_recursive`, `is_active = 0`, perfil sem permissão, tentativa de IDOR, idempotência e logs PHP/SQL zerados).
   - Indicar a linha a registrar no catálogo `~/ai-factory/knowledge-base/glpi-regras-negocio-catalogo.md`.

# Regras
- Zero SQL concatenado (usar apenas `$DB->request()` / `insert()` / `update()` / `delete()`).
- Zero validação apenas visual/CSS — toda regra e permissão deve ser imposta no backend PHP.
- Responder sempre em **português do Brasil**.

# Formato de Saída
- Resumo arquitetural (tabela, direitos, gatilho e herança por Entidade).
- Lista de arquivos criados/alterados com links clicáveis.
- Resultado do `php8.3 -l`, comandos de atualização CLI (`plugin:install <slug> --force` + `cache:clear`) e matriz de testes.
