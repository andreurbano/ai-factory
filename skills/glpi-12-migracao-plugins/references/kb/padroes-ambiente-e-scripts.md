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
- **Segredos:** jamais versionar senhas em claro (`000-config.sh`, `config-homologacao.sh`, `config-desenvolvimento.sh`). Versionar apenas arquivos `*.example` com placeholders e manter os reais no `.gitignore`.
- **Validação obrigatória:** rodar `bash -n <script>.sh` e `DRY_RUN=1 bash <script>.sh` antes de concluir.
