# Fluxo DevSecOps INCQS — Git, Gitea e Publicação

Convenções de versionamento, branches e publicação para desenvolvimento/homologação no Gitea institucional do INCQS/Fiocruz.

## Repositórios e Credenciais

- **Servidor Git institucional:** `https://gitea.incqs.fiocruz.br/incqs/`
- **Autenticação HTTPS local:** `credential.helper store` configurado no Git; em automações/scripts usar `GIT_TERMINAL_PROMPT=0 git push` para evitar travamento em prompt interativo.
- **Proteção de segredos:** nunca commitar arquivos de credenciais (`000-config.sh` com senhas, `000.02-CredenciaisLocais.sh`, `000.02-CredenciaisDesenvolvimento.sh`, `config-desenvolvimento.sh`, `config-homologacao.sh`) nem backups (`.sql`, `backups/`, `logs/`). Versionar apenas modelos `.example` sem senhas.

## Padrão de Branches Temporárias (DevSecOps INCQS)

- Criar branches temporárias usando os prefixos padronizados:
  - `start/*` — inicialização de repositório/estrutura
  - `feature/*` — novas funcionalidades/migrações (ex.: `feature/glpi-10028-entidades-ad`)
  - `bugfix/*` — correções de erro
  - `hotfix/*` — correções emergenciais em produção
- Commits lógicos, descritivos e em **português do Brasil**, integrados via Pull Request.

## Publicação para Ambiente de Desenvolvimento — Legado GLPI 10 (`090` / `091`)

1. **`090-clonar_atualizar_repo_gitea.sh` (Código 10.0.28):**
   - Reclona `gitea.incqs.fiocruz.br/incqs/servicedesk.git`, sincroniza o GLPI 10.0.28 gerado localmente preservando arquivos de infraestrutura do container e ignorando `config/` e `files/`.
   - Cria branch temporária no padrão DevSecOps, realiza commits lógicos e envia para `origin`.
2. **`091-atualizar_bd_desenvolvimento.sh` (Banco de Dados 10.0.28):**
   - Lê credenciais de `config-desenvolvimento.sh` (criado a partir de `config-desenvolvimento.sh.example`, ignorado no `.gitignore`).
   - Faz backup preventivo do banco destino (`dv-servicedesk` em `dv-db-lnx-v1.incqs.rj:3346`) em `backups/`.
   - Gera dump consistente (`utf8mb4`, `--single-transaction`, routines, triggers) do banco local `servicedesk_prd` e importa no destino.
   - Aplica ajustes pós-importação para ambiente containerizado (docroot `/`): reescreve `/servicedesk_prd/pics/` → `/pics/` em `glpi_entities.custom_css_code` e opcionalmente atualiza `url_base` / `url_base_api` (`DEV_URL_BASE`).

## Publicação para Ambiente de Desenvolvimento — GLPI 12.0.3+ (`090.00` / `090.01` / `090.02` / `091.01`)

Projeto versionado em `https://gitea.incqs.fiocruz.br/incqs/glpi_servicedesk_100028to120003.git` (publicando código em `incqs/servicedesk.git`).

> **Separação estrita entre pipeline local (`root`) e publicação Git/Gitea (usuário comum):**
> O orquestrador `000.00-ExecutarTodosScripts.sh` executa apenas os passos locais (`001.*` → `006.*`) com `BLOQUEAR_GIT_GITEA=1` ativo por padrão (lista de bloqueio para `090.*`/`091.*`/`092.*`/`099.*`, shim `git` bloqueador no `PATH`, `unset GITEA_*` e auditoria *read-only* `git --no-optional-locks` ANTES × DEPOIS). Para publicar no Gitea automaticamente, usar o orquestrador separado **`090.00-PublicarGiteaCompleto.sh`** sem `sudo`.

0. **`090.00-PublicarGiteaCompleto.sh` (Orquestrador unificado de publicação no Gitea — sem `sudo`):**
   - Bloqueia execução como `root`/`sudo` (`EUID == 0`) e valida que a branch de trabalho não seja `main`/`staging`/`production`.
   - Encadeia em um único comando: **`090.01`** (sincronizar código + commit + push na branch temporária) → **`090.02`** (criar Pull Request idempotente na API v1 para `main`) → **`091.01`** (opcional, somente com `ATUALIZAR_BD_DEV=1`).
   - Suporta `DRY_RUN=1`, `EXECUTAR_090_01=0|1`, `EXECUTAR_090_02=0|1`, `ATUALIZAR_BD_DEV=0|1`, `GITEA_BRANCH=...` e `BRANCH_DESTINO=...`.
1. **`090.01-ClonarAtualizarRepoGitea.sh` (Código GLPI 12.0.3 + `inc/downstream.php`):**
   - **Executar sempre sem `sudo`/`root`:** o script bloqueia `EUID == 0` para garantir uso de `~/.gitconfig` (autor correto) e `~/.git-credentials` (autenticação HTTPS no Gitea) sem deixar a pasta como `root:root`.
   - Substitui 100% do código legado GLPI 10 pelo GLPI `12.0.3` (de `/var/www/html/servicedesk120003`) via `rsync --delete` (com `--exclude='.git'` e `--exclude='/inc/downstream.php'`), preservando intacta a infraestrutura Docker/CI (`.gitea`, `Dockerfile` PHP 8.5, `.dockerignore`, `docker-entrypoint.sh`, `nginx/`, `README.md`, `inc/downstream.php`) e ignorando `config/` e `files/`.
   - Preserva `inc/downstream.php` existente em `origin/main` (incluindo `GLPI_TRUSTED_REVERSE_PROXIES = ['REMOTE_ADDR']` e `GLPI_REVERSE_PROXY_HEADERS = ['X-Forwarded-For', 'X-Forwarded-Proto']` do Nginx Proxy Manager) e gera o template completo (`GLPI_CONFIG_DIR`, `GLPI_VAR_DIR`, proxy reverso HTTPS e `GLPI_AJAX_DASHBOARD = false`) apenas caso o arquivo não exista.
   - Sincroniza `plugins/fields`, `plugins/mreporting` (`1.11.1`), `plugins/incqsui/` (`v1.9.15+`, com os 19 SVGs em `illustrations/` e avatares em `avatars/`) e `plugins/incqsequip/` (`v1.1.1+`).
   - **Idempotência de branch DevSecOps:** verifica `refs/remotes/origin/$GITEA_BRANCH` e faz `git switch -c "$GITEA_BRANCH" --track "origin/$GITEA_BRANCH"` (ou `git pull --ff-only` se local), evitando rejeição `non-fast-forward` em reexecuções com `RECLONAR_DO_ZERO=1`.
   - Bloqueia push direto em `main`/`staging`/`production`, valida ausência de segredos, `.git` aninhados e alterações em arquivos de infra protegidos.
2. **`090.02-PromoverBranchPullRequestGitea.sh` (Promoção controlada via Pull Request na API v1 do Gitea):**
   - **Executa sem `sudo`/`root`** (`EUID != 0`), usando `GITEA_TOKEN` (opcional em `000.02-CredenciaisDesenvolvimento.sh`) ou `git credential fill` passado via arquivo temporário `0600` (`curl -K`, removido no `trap EXIT`, zero exposição em `ps`/logs).
   - **Hierarquia estrita:** permite apenas `start/*|feature/*|bugfix/*|hotfix/* → main`, `main → staging` (padrão) e `staging → production`, bloqueando saltos inválidos (ex.: `main → production`).
   - Faz `git fetch --prune origin`, lista commits pendentes e `diff --shortstat`, verifica idempotência via `GET /api/v1/repos/<owner>/<repo>/pulls?state=open` (evita PR duplicado) e cria o PR via `POST /api/v1/repos/<owner>/<repo>/pulls` sem nunca fazer merge automático.
   - **Homologação (`main → staging`):** ao aprovar o PR, **NÃO marcar "Excluir Branch"** (`main` é branch principal protegida!); o merge dispara `.gitea/workflows/staging.yml` (Build Docker + **Scan Trivy `HIGH,CRITICAL`** com `--exit-code 1` + Push Harbor + Deploy no host de Homologação). Suporta `DRY_RUN=1` e `BRANCH_ORIGEM`/`BRANCH_DESTINO`.
3. **`091.01-AtualizarBdDesenvolvimento.sh` (Banco `dv-servicedesk` + Processos 1 e 2):**
   - Lê credenciais de `000.02-CredenciaisDesenvolvimento.sh` (modelo em `.example`, com fallback para `config-desenvolvimento.sh` ou `DEV_CONFIG_FILE`).
   - Gera backup preventivo de `dv-servicedesk` em `backups/sql/`, exporta `servicedesk120003` (`utf8mb4`, removendo `DEFINER=...`), limpa views/tabelas no destino e importa.
   - **Processo 1 (docroot `/` Nginx):** reescreve todos os prefixos locais (`/servicedesk120003/pics/`, `/servicedesk100028/pics/`, `/servicedesk_prd/pics/` e caminhos relativos/legados) → `/pics/` em **`glpi_entities.custom_css_code`** e **`glpi_configs.text_login`**, atualiza `url_base`/`url_base_api` (`DEV_URL_BASE`) e falha se restar qualquer ocorrência local.
   - **Processo 2 (19 ícones SVG):** copia `img/illustrations/incqs-*.svg` para `${DEV_FILES_DIR}/_pictures/illustrations/` quando montado localmente ou via SSH (`DEV_SSH_HOST`); em containers sem acesso direto ao volume, o próprio plugin **`incqsui v1.7.1+`** auto-provisiona os 19 SVGs no volume `/mnt/media-files/cra2/files/_pictures/illustrations/` na primeira inicialização (aproveitando `chown appuser:appgroup` / `chmod 775` e limpeza de `_cache/{core,templates,translations}` executados pelo `docker-entrypoint.sh`).
   - **Gotcha crítico de volume persistente (Plugin Fields + `incqsui` no `docker-entrypoint.sh`):** classes PHP dinâmicas geradas pelo plugin **Fields** em `/mnt/media-files/cra2/files/_plugins/fields/{inc,front}/*.php` sobrevivem no volume persistente entre upgrades (GLPI 10 → GLPI 12 / PHP 8.5) declarando `$can_be_translated` sem type-hint `bool`, disparando `PHP Fatal error: Type of PluginFields*Dropdown::$can_be_translated must be bool (as in class CommonTreeDropdown)` antes mesmo da tela de login. Além disso, deploys com bump de versão do `incqsui` (ex.: `1.7.1` → `1.9.0`) deixam `glpi_plugins.state = 6 (NOTUPDATED)` até rodar `plugin:install` + `plugin:activate`. Por isso o `docker-entrypoint.sh` executa, em ordem: (1) limpa `_cache/{core,templates,translations}`, (2) apaga `_plugins/fields/{inc,front}/*.php` **antes** do autoload do console e executa `php /var/www/html/bin/console plugins:fields:regenerate_files --no-interaction --allow-superuser`, (3) executa `plugin:install incqsui --force --no-interaction --allow-superuser` + `plugin:activate incqsui --no-interaction --allow-superuser`, (4) limpa novamente `_cache/{core,templates,translations}` e (5) aplica `chown -R appuser:appgroup` / `chmod -R 775`. Lembrar que `bin/console` no GLPI 12 exige `--allow-superuser` quando chamado como `root`.
   - Suporta `DRY_RUN=1` (valida conectividade sem alterar nada) e `SOMENTE_AJUSTES_POS=1` (executa apenas Processos 1 e 2 + validações GLPI 12).

## Publicação de Plugins Próprios (GLPI 12.0.3+) no Fluxo DevSecOps INCQS

1. **Empacotamento e portabilidade:**
   - Plugins próprios vivem em `plugins/<slug>/` (nunca em `marketplace/` para código interno versionado no Git).
   - Nunca incluir `.git/` aninhado, `config/`, `files/` ou credenciais dentro do plugin sincronizado para `incqs/servicedesk.git`.
   - Assets públicos do plugin ficam em `plugins/<slug>/public/` e URLs devem ser resolvidas dinamicamente pelas APIs/rotas do GLPI 12 (nunca hardcodear `/servicedesk_prd/`), garantindo funcionamento idêntico no **Apache local (subdiretório)** e no **Nginx/Docker (`dv-servicedesk`, docroot `/`)**.
2. **Qualidade antes do PR:**
   - Executar sintaxe PHP (`php8.3 -l`), revisão `/auditar-plugin-glpi` + `/code-review`, testes multi-entidade e conferência de `files/_log/php-errors.log` e `files/_log/sql-errors.log` zerados.
3. **Promoção e rastreabilidade:**
   - Seguir obrigatoriamente `feature/*` (ou `bugfix/*` / `hotfix/*`) → Pull Request para `main` (dispara deploy automático em `dv-servicedesk`) → `staging` → `production`, excluindo a branch após o merge.
   - Após o commit/push, utilizar `/ciclo-sysaid` (ou `/lancar-tarefas`) para registrar as tarefas e horas no `MonitorDeTarefas`, Teams e SYSAID.
