---
description: Cria um novo script numerado e idempotente para GLPI 10.0.28 ou 12.0.3+ seguindo as Regras de Ouro do ambiente INCQS (ServiceDesk / Ajuda Harpya).
---

# Objetivo
Criar um novo script `.sh` de operação, migração ou customização do GLPI seguindo integralmente a skill correspondente (**`glpi-12-operacao-migracao`** para `GLPI 12.0.3+` ou **`glpi-10-018`** para legado `10.0.18`/`10.0.28`) e a Base de Conhecimento (`references/kb/`).

# Passos Obrigatórios
1. Identifique o projeto alvo no workspace atual e carregue a Base de Conhecimento correspondente:
   - **GLPI 12.0.3+ (`glpi_servicedesk_100028to120003` ou projetos 12+):** `glpi-12-servicedesk-conventions.md`, `glpi-banco-icones-imagens.md`, `padroes-ambiente-e-scripts.md` e `devsecops-incqs-gitea.md`.
   - **GLPI 10.0.18 / 10.0.28 (`glpi_servicedesk_100005to100028` ou `ajuda_harpya`):** `glpi-servicedesk-conventions.md`, `glpi-ajudaharpya-conventions.md`, `padroes-ambiente-e-scripts.md` e `devsecops-incqs-gitea.md`.
2. Inspecione scripts vizinhos no workspace para seguir exatamente o mesmo padrão de numeração, biblioteca comum (`000.01`/`000.03` ou `000-config.sh`) e logs.
3. Escreva o script cumprindo rigorosamente as **Regras de Ouro**:
   - `set -Eeuo pipefail`, suporte a `DRY_RUN=1` e `DEBUG=1`, `clear 2>/dev/null || true` e `trap` de erro/limpeza.
   - **Idempotência total:** resolver IDs por nome/`completename`; reexecução não pode duplicar registros nem falhar.
   - **PHP CLI nativo do GLPI** (`php8.3` no GLPI 12+; `php8.1` no 10.x): arquivos `mktemp /tmp/glpi_*.php` com `chmod 644` antes de `sudo -u www-data` e remoção no `trap EXIT`. Em containers Docker rodando `bin/console` como `root` (ex.: `docker-entrypoint.sh`), passar obrigatoriamente `--allow-superuser` e, ao regenerar classes do plugin Fields em volumes persistentes, remover `files/_plugins/fields/{inc,front}/*.php` **antes** de chamar `plugins:fields:regenerate_files`.
   - **Específicos do GLPI 12.0.3+:** usar `plugin:resume_execution` antes de comandos de plugin pós-`db:update`, respeitar `/public` obrigatório e usar módulo nativo **Forms** (nunca Formcreator 2.x). Scripts locais executados com `sudo` (`000.00` até `006.*`) **nunca** podem gravar em `$PROJETO_DIR` (ex.: `$PLUGIN_SRC` permanece *read-only*) nem tocar em Git/Gitea (`000.00` impõe `BLOQUEAR_GIT_GITEA=1` com shim `git` no `PATH` e auditoria `--no-optional-locks`). Em scripts de publicação/promoção Gitea (`090.00`/`090.01`/`090.02`), **bloquear execução como `root`/`sudo`** (preservar `~/.gitconfig` e `~/.git-credentials`), usar `--exclude='.git'` e `--exclude='/inc/downstream.php'` no `rsync`, verificar `refs/remotes/origin/<branch>` com `--track` (evitando `non-fast-forward` em reexecuções), preservar `inc/downstream.php` existente (com proxy reverso HTTPS `GLPI_TRUSTED_REVERSE_PROXIES`/`GLPI_REVERSE_PROXY_HEADERS` + volumes + `GLPI_AJAX_DASHBOARD=false`) sem tocar no core e, em promoções via API v1 (`090.02*`), impor a hierarquia DevSecOps (`branch temporária → main → staging → production`), checar PRs abertos (idempotência), autenticar via `curl -K` com arquivo `0600` (removido no `trap EXIT`) e nunca fazer merge automático em branches protegidas; em scripts de banco dev (`091.*`), reescrever prefixos locais (`/servicedesk120003/pics/`, etc.) → `/pics/` em **ambas** `glpi_entities.custom_css_code` e `glpi_configs.text_login`.
   - Nunca modificar código core do GLPI; nunca gravar senhas em claro no script (usar `MYSQL_PWD`, `000-config.sh.example`/`000.02-Credenciais*.sh.example` + `.gitignore` + `chmod 600`; quando a senha contiver `$`, usar `if [[ -z "${VAR:-}" ]]; then VAR='...'; fi; export VAR` em vez de `"${VAR:-'$...'}"`; em `config_db.php` usar geração limpa via PHP + `chmod 640` e `glpicrypt.key` `chmod 600`). Em dumps/conversões MySQL 5.7 → 8.0/8.4, detectar `--column-statistics=0`, usar vírgulas entre cláusulas de `ALTER TABLE` e usar `LEFT(TABLE_NAME, len)` em vez de `LIKE ... ESCAPE '\\'`. Em ETLs de `.xlsm`/`.xlsx` grandes, usar streaming XML (`zipfile` + `ET.iterparse`) com validação de datas via `datetime.date()`.
   - Em `DRY_RUN=1`, tolerar ausência prévia de diretórios/templates/banco criados por passos anteriores e falta de permissão em `files/_log`/`config_db.php` sem `sudo`.
4. Valide o script com `bash -n <script>.sh`, `chmod +x <script>.sh` e, quando aplicável, `DRY_RUN=1 bash <script>.sh`.
5. Atualize o orquestrador (`000.00-ExecutarTodosScripts.sh` ou `executar_todos.sh`), o `README.md` do projeto e, havendo nova convenção, a KB em `~/ai-factory/knowledge-base/`.

# Regras
- Responda sempre em **português do Brasil**.
- Se o usuário não forneceu algum campo obrigatório (versão alvo, Entidade, parâmetros ou número sequencial), pergunte antes de assumir valores.

# Formato de Saída
- Arquivo(s) criado(s)/atualizado(s) com links clicáveis.
- Resultado da checagem de sintaxe (`bash -n`) e simulação (`DRY_RUN=1`).
- Próximos passos (execução, verificação no banco/HTTP e versionamento DevSecOps).
