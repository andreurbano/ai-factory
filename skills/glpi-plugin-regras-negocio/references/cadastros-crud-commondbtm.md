# Cadastros CRUD de Regras de Negócio no GLPI 12 (`CommonDBTM`)

Este guia padroniza a criação de **telas administrativas de cadastro de regras de negócio** que não existem no GLPI padrão, integrando-se nativamente à busca, ações em massa, histórico de auditoria, multi-entidade e perfis de acesso do GLPI 12.0.3+.

---

## 1. Modelo de Tabela Multi-Entidade para Regras de Negócio

Toda entidade de cadastro de regra deve seguir esta estrutura mínima:

```sql
-- Exemplo ilustrativo (sempre criar via Migration em PHP, nunca SQL manual solto)
CREATE TABLE `glpi_plugin_incqsrules_ruledefinitions` (
    `id` int unsigned NOT NULL AUTO_INCREMENT,
    `entities_id` int unsigned NOT NULL DEFAULT '0',
    `is_recursive` tinyint NOT NULL DEFAULT '0',
    `name` varchar(255) NOT NULL DEFAULT '',
    `rule_code` varchar(100) NOT NULL DEFAULT '',
    `description` text,
    `target_itemtype` varchar(100) NOT NULL DEFAULT 'Ticket',
    `parameters` longtext COMMENT 'JSON validado de parâmetros da regra',
    `priority` int NOT NULL DEFAULT '100',
    `is_active` tinyint NOT NULL DEFAULT '1',
    `is_deleted` tinyint NOT NULL DEFAULT '0',
    `date_creation` timestamp NULL DEFAULT NULL,
    `date_mod` timestamp NULL DEFAULT NULL,
    PRIMARY KEY (`id`),
    UNIQUE KEY `unicity_entity_code` (`entities_id`, `rule_code`),
    KEY `entities_id` (`entities_id`),
    KEY `is_recursive` (`is_recursive`),
    KEY `is_active` (`is_active`),
    KEY `is_deleted` (`is_deleted`),
    KEY `target_itemtype` (`target_itemtype`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci ROW_FORMAT=DYNAMIC;
```

---

## 2. Anatomia da Classe `CommonDBTM` (PHP 8.3+)

Pontos obrigatórios ao criar uma classe de cadastro (ex.: `src/RuleDefinition.php`):

1. **Direito próprio (`$rightname`) e histórico (`$dohistory`) com tipagem estrita PHP 8.3 / GLPI 12:**
   ```php
   // OBRIGATÓRIO tipar exatamente como CommonGLPI::$rightname (string) e CommonDBTM::$dohistory (bool)
   public static string $rightname = 'plugin_incqsrules_rule';
   public bool $dohistory = true; // registra toda alteração automaticamente em glpi_logs
   ```
   *(Declarações sem tipo causam `PHP Fatal error: Compile Error` ao instalar/carregar o plugin no GLPI 12.0.3+.)*
2. **Atribuição de Entidade e Herança:**
   - Habilitar `$this->isEntityAssign()` (herdando `CommonDBTM` com coluna `entities_id` e `is_recursive`).
   - Ao buscar regras aplicáveis para um item na Entidade `$entity_id`, usar `getEntitiesRestrictCriteria(self::getTable(), 'entities_id', $entity_id, true)` (o quarto parâmetro `true` inclui regras marcadas como `is_recursive = 1` nas Entidades ancestrais, respeitando a árvore `FIOCRUZ > INCQS > Departamento`).
3. **Validação de entrada (`prepareInputForAdd` / `prepareInputForUpdate`):**
   - Validar obrigatoriedade (`name`, `rule_code`), formato (`^[a-z0-9_.-]+$`), JSON válido em `parameters` (via `json_validate()` nativo do PHP 8.3!) e unicidade.
   - Rejeitar entrada inválida retornando `false` + `Session::addMessageAfterRedirect(..., false, ERROR)`.
4. **Renderização com Twig (`showForm`):**
   - Usar `TemplateRenderer::getInstance()->display('@incqsrules/ruledefinition.form.html.twig', [...])`, herdando `@glpi/generic_show_form.html.twig` ou blocos oficiais de `components/form/fields_macros.html.twig`.
   - **Armadilha crítica do `components/form/header.html.twig`:** em templates Twig customizados de plugins que chamam `{{ include('components/form/header.html.twig') }}` (quando `showForm()` passa `'in_twig' => true` em `initForm()`), definir obrigatoriamente **antes do `include`**:
     ```twig
     {% set no_header = no_header|default(not item.isNewItem() and not _get._in_modal|default(false)) %}
     ```
     Sem essa linha, em registros existentes (`!isNewItem()`) o `header.html.twig` renderiza um segundo cabeçalho `h2` duplicado **e** avalia `open_form = false`, fazendo o `<form id="main-form">` desaparecer da página (botões *Salvar/Excluir* param de submeter!).
   - Conferir sempre as assinaturas exatas em `src/CommonDBTM.php` do GLPI 12.0.3 antes de sobrescrever `showForm(int $ID, array $options = [])`.
5. **Busca nativa (`rawSearchOptions()`):**
   - Expor colunas essenciais (`id`, `name`, `rule_code`, `target_itemtype`, `priority`, `is_active`, `entities_id`, `is_recursive`, `date_mod`) com IDs únicos e estáveis (evitando colisão com IDs reservados do core).
   - **Armadilha de chave duplicada `'86'`:** no GLPI 12, `CommonDBTM::rawSearchOptions()` já registra automaticamente `'id' => 86` (`is_recursive`) quando a tabela possui a coluna. Subclasses que fazem `$tab = parent::rawSearchOptions()` **não** devem re-adicionar `'id' => '86'` (dispara `User Warning: Duplicate key '86'`).
   - Permite filtros salvos, exportação CSV/PDF e `MassiveAction` nativamente sem código extra.
6. **Abas integradas (`getTabNameForItem` / `displayTabContentForItem`):**
   - Anexar aba administrativa em `Entity` (para ver/configurar regras daquele departamento) e em `Profile` (para permissões do plugin).

---

## 3. Direitos por Perfil (`src/Profile.php` + `ProfileRight`)

1. Em `Profile::install()` (**idempotente para `plugin:install --force`**):
   - **Armadilha crítica do GLPI 12:** `ProfileRight::addProfileRights()` **não** é idempotente quando o plugin é reinstalado com `bin/console plugin:install <slug> --force` e lança `MySQL statement error: Duplicate entry '<profile>-<right>' for key 'glpi_profilerights.unicity' (1062)`.
   - Sempre percorrer os perfis existentes e checar `(profiles_id, name)` via `$DB->request(['FROM' => 'glpi_profilerights', 'WHERE' => ['profiles_id' => $pid, 'name' => $right]])` antes de executar `$DB->insert()`, concedendo `ALLSTANDARDRIGHT` apenas ao perfil Super-Admin (`id = 4` ou perfis explicitamente solicitados) e `0` aos demais (*deny by default*).
2. Em `Profile::uninstall()`:
   - Remover todos os direitos registrados via `ProfileRight::deleteProfileRights([RuleDefinition::$rightname])`.
3. Nos endpoints `front/` e `ajax/`:
   - `front/ruledefinition.php`: chamar `Session::checkRight(RuleDefinition::$rightname, READ);` antes de `Search::show(RuleDefinition::class)`.
   - `front/ruledefinition.form.php`: usar `$item->check($id, READ)` / `$item->check(-1, CREATE, $_POST)` / `$item->check($id, UPDATE, $_POST)` / `$item->check($id, PURGE, $_POST)` — o método `CommonDBTM::check()` valida **simultaneamente** o direito no Perfil e o acesso à Entidade (prevenção nativa contra **IDOR**).
   - Nunca ler `$_REQUEST` cru; usar `$_GET`/`$_POST` tipados e sanitizados.

---

## 4. Cadastro com Relacionamento 1:N (Regras com Condições e Ações)

Quando uma regra possuir múltiplos critérios ou faixas (ex.: alçadas de aprovação por valor/categoria/grupo):
- Criar tabela pai (`glpi_plugin_<slug>_ruledefinitions`) estendendo `CommonDBTM` e tabela filha (`glpi_plugin_<slug>_ruleconditions` / `ruleactions`) estendendo `CommonDBChild` (`public static $itemtype = RuleDefinition::class; public static $items_id = 'plugin_<slug>_ruledefinitions_id';`).
- `CommonDBChild` propaga automaticamente histórico (`Log`), checagem de permissão da entidade pai e limpeza em cascata (`cleanDBonPurge()`).
