# Padrões de Ambiente, Scripts Bash e Operação GLPI

Fonte única de convenções técnicas consolidadas nos projetos de automação e migração do INCQS/Fiocruz.

## Preferências Gerais

- **Idioma:** responder sempre em **português do Brasil** (incluindo resumos de ferramentas, mensagens de commit e documentação).
- **Documentação viva:** sempre que um script ou artefato novo for criado/alterado, atualizar na mesma entrega:
  1. A lista de execução em lote (`executar_todos.sh`, quando aplicável);
  2. O `README.md` do projeto;
  3. A Skill e a Base de Conhecimento em `~/ai-factory/knowledge-base/` (rodando `./sync-kb.sh`).

## Regras de Ouro — GLPI 10+

1. **Nunca modificar arquivos PHP do core do GLPI** (ex.: `src/*.php`). Preferir `glpi_entities.custom_css_code` (`enable_custom_css = 1`), plugins próprios ou hooks via `$PLUGIN_HOOKS`.
2. **Cache do GLPI (`files/_cache/core/`):** `INSERT`/`UPDATE` SQL direto em `glpi_entities` (CSS ou novas entidades) ou `glpi_plugin_formcreator_categories` **NÃO** invalida o cache PSR-16 (`$GLPI_CACHE`). Sempre:
   - Atualizar `ancestors_cache` (`[0,1]` em entidades; `{"<pai>":<pai>}` em categorias);
   - Zerar `sons_cache = NULL` nos registros pais e no próprio item;
   - Limpar o cache **sem `|| true`**:
     ```bash
     sudo -u "$WEB_USER" php "$GLPI_DIR/bin/console" cache:clear
     sudo rm -rf "$GLPI_DIR/files/_cache/core"
     ```
   - Após criar/alterar entidades, perfis ou direitos, fazer **logout e login** no GLPI para renovar `$_SESSION['glpiactiveentities']`.
3. **URLs de imagens no CSS customizado:** sempre usar URL absoluta com `${GLPI_ROOT_DOC}` (`/$(basename "$GLPI_DIR")` localmente; `""` na raiz `/` em produção/containers). Nunca usar `../pics/...` (quebra em páginas de plugins como Formcreator).

## Padrões Obrigatórios para Scripts Bash (`.sh`)

- Cabeçalho estrito: `set -Eeuo pipefail`, suporte a `DEBUG=1` (`set -x`) e `DRY_RUN=1`, log com timestamp em `logs/` via `exec > >(tee -a "$LOG_FILE") 2>&1` e `trap on_error ERR`.
- **`clear` seguro em shells sem TTY (`TERM=dumb`):** usar sempre `clear 2>/dev/null || true`.
- **Idempotência por nome/`completename`:** nunca usar IDs fixos; resolver entidades e categorias por `completename` ou `name`. Em `glpi_entities`, verificar existência antes do `INSERT` com `COALESCE(MAX(id) + 1, 1)` para evitar `ERROR 1062`.
- **Arquivos PHP temporários (`mktemp`) + `sudo -u www-data`:** `mktemp` cria arquivos `0600` (`root:root`). Sempre executar `chmod 644 "$PHP_TMP"` (e `trap 'rm -f "$PHP_TMP"' EXIT`) antes de rodar `sudo -u "$WEB_USER" -E php "$PHP_TMP"`.
- **Segredos e senhas com `$` no Bash:** jamais versionar senhas em claro (`000-config.sh`, `000.02-CredenciaisLocais.sh`, `000.02-CredenciaisSta.sh`, `config-homologacao.sh`, `config-desenvolvimento.sh`). Versionar apenas arquivos `*.example` com placeholders, manter os reais no `.gitignore` com `chmod 600` e passar senhas MySQL via `MYSQL_PWD`. Quando uma senha contiver `$`, **nunca** usar `VAR="${VAR:-'$senha'}"` (aspas duplas expandem `$` e preservam apóstrofos literais); usar sempre `if [[ -z "${VAR:-}" ]]; then VAR='...'; fi; export VAR`.
- **Túnel SSH e dumps (`mysqldump` MySQL 5.7 → 8.0/8.4):** nunca assumir porta local fixa livre (ex.: `3307` pode estar ocupada por Docker); detectar porta livre dinamicamente, exigir `-o ExitOnForwardFailure=yes`, gerenciar fechamento via ControlMaster (`-M -S`) no `trap EXIT` e gravar dump atômico (`.tmp` → `.sql`). Ao dumpar MySQL 5.7 a partir de cliente MySQL 8, detectar suporte a `--column-statistics=0` via `mysqldump --help`. Em `ALTER TABLE` multi-cláusula, separar obrigatoriamente com vírgulas (`ENGINE=InnoDB, ROW_FORMAT=DYNAMIC, CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci`). Em filtros de prefixo no `INFORMATION_SCHEMA` interpolados em Bash, evitar `LIKE ... ESCAPE '\\'` e usar `LEFT(TABLE_NAME, <len>) = '<prefixo>'`. Na restauração, ignorar arquivos `.sql` de 0 bytes e recriar o banco limpo em `utf8mb4` quando apropriado.
- **ETL de planilhas Excel `.xlsm`/`.xlsx` volumosas:** arquivos com formatação fantasma até `1.048.576` linhas travam `openpyxl` (mesmo `read_only=True`). Preferir parser streaming da biblioteca padrão Python (`zipfile` + `xml.etree.ElementTree.iterparse`, execução `< 1s`), validar datas reais com `datetime.date()` (sanitizando datas impossíveis como `31/09/2022` para `NULL`) e gravar relatório JSON de anomalias.
- **Manipulação de `config/config_db.php`:** evitar regex sobre arquivos potencialmente cheios de blocos comentados; carregar a classe `DB` via PHP para preservar apenas flags booleanas ativas, validar conexão `mysqli` (`127.0.0.1` vs `localhost`), gerar arquivo limpo (`chmod 640`) e manter `glpicrypt.key` em `chmod 600`.
- **Blocos CSS idempotentes:** sempre usar marcador de abertura **e** fechamento (`/* Harpya-<nome> -` … `/* /Harpya-<nome> */`) com prefixo sem ambiguidade de substring entre blocos base e blocos por entidade.
- **Isolamento do repositório Git em scripts executados com `sudo`:** scripts de ambiente local (`000.00` até `006.*`) **nunca** devem gravar arquivos dentro de `$PROJETO_DIR` (ex.: `006.03` copia SVGs/avatares apenas para `$PLUGIN_DST`, mantendo `$PLUGIN_SRC` 100% *read-only* no Git) nem invocar `git`/`gitea`. O orquestrador `000.00-ExecutarTodosScripts.sh` mantém `BLOQUEAR_GIT_GITEA=1` (padrão) com bloqueio de scripts `090.*`/`091.*`/`092.*`/`099.*`, shim `git` bloqueador no `PATH` em tempo de execução e auditoria *read-only* (`git --no-optional-locks`) ANTES × DEPOIS. Toda interação com Git/Gitea deve ocorrer em scripts dedicados sem `sudo` (`090.00`, `090.01`, `090.02`).
- **`DRY_RUN=1` resiliente:** tolerar ausência prévia de diretórios/bancos/templates criados por etapas anteriores (emitindo `[DRY_RUN] Aviso:`) e falta de permissão em `config_db.php`/`files/_log` quando executado sem `sudo`.
- **Validação obrigatória:** rodar `bash -n <script>.sh`, garantir `chmod +x` nos scripts executáveis e testar `DRY_RUN=1 bash <script>.sh` antes de concluir.

## Regras Adicionais — GLPI 12.0.3+ (PHP 8.3+)

1. **Roteamento `/public` obrigatório:** no GLPI 12, o servidor web **deve** apontar estritamente para `<GLPI_DIR>/public` e encaminhar todas as requisições não-arquivo para `/public/index.php` (caso contrário o GLPI bloqueia com `index.html` de erro de configuração).
   - **Apache local (subdiretório `/servicedesk_prd`):** usar arquivo dedicado em `/etc/apache2/conf-available/glpi12-<dir>.conf` com `Alias "/<dir>" "<GLPI_DIR>/public"`, `<Directory "<GLPI_DIR>"> Require all denied`, `<Directory "<GLPI_DIR>/public">` com `RewriteEngine On`, `RewriteBase /<dir>/`, repasse de `HTTP:Authorization` e `RewriteRule ^(.*)$ index.php [QSA,L]` (sem alterar `000-default.conf`).
   - **VirtualHost dedicado ou Nginx/Docker:** `DocumentRoot`/`root` apontando diretamente para `<GLPI_DIR>/public` com `RewriteBase /` (ou `try_files $uri /index.php$is_args$args`).
2. **Suspensão automática de plugins pós-`db:update`:** ao atualizar o banco (`bin/console db:update`), o GLPI 12 define `plugins_execution_mode = suspended_by_update`. Antes de rodar `plugin:install`, `plugin:activate` ou migrações dependentes de plugins, executar obrigatoriamente:
   ```bash
   sudo -u www-data /usr/bin/php8.3 "$GLPI_DIR/bin/console" plugin:resume_execution --no-interaction
   ```
3. **Ordem de plugins na migração 10.0.28 → 12.0.3+:** atualizar/ativar **Fields (`1.25.1+`) primeiro** (preservando `files/_plugins/fields/`) e só depois executar a migração nativa `bin/console migration:formcreator_plugin_to_core` (para preservar perguntas de formulários vinculadas ao Fields).
4. **Cálculo de tamanho de documentos pós-upgrade:** executar `bin/console migration:compute_documents_size --no-interaction` após o upgrade 10 → 12 quando o `db:update` reportar documentos sem tamanho registrado.
5. **Zero modificação no core e templates Twig do GLPI 12:** customizações visuais vão em `glpi_entities.custom_css_code` e novas regras de negócio/telas vão em **plugins próprios PSR-4** (`plugins/<slug>/`).
6. **Assets `pics/` em `public/pics/`:** no GLPI 12 não existe pasta `pics/` na raiz — logos, imagens e `favicon.ico` devem ir em `<GLPI_DIR>/public/pics/`, e ilustrações customizadas de Forms/Categorias vão em `files/_pictures/illustrations/` (`custom:<arquivo.svg>`).
7. **Dumps atômicos e symlinks Apache:** gerar dumps SQL em arquivo temporário `.part` e mover para `.sql` só após validar `Dump completed` (evita arquivos 0 byte em falha); usar `grep -Rn` (com `-R` maiúsculo) para auditar symlinks em `/etc/apache2/{conf,sites}-enabled/`.
8. **Plugins GLPI 12.0.3+:** não usar `Glpi\Plugin\Hooks::CSRF_COMPLIANT` (constante removida — usar chave string `'csrf_compliant'`), registrar assets de `plugins/<slug>/public/js/<arquivo>.js` sem o prefixo `public/` (`'js/<arquivo>.js'`), respeitar `PLUGIN_KEY_PATTERN = '/^[a-z0-9]+$/i'` (sem `_`), declarar `public bool $dohistory` e `public static string $rightname` nas subclasses de `CommonDBTM`/`CommonGLPI`, e implementar `Profile::install()` idempotente via `$DB->request()` antes de `$DB->insert()` (evitando `1062 Duplicate entry` em `plugin:install --force`).
