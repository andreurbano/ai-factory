# Fluxo DevSecOps INCQS — Git, Gitea e Publicação

Convenções de versionamento, branches e publicação para desenvolvimento/homologação no Gitea institucional do INCQS/Fiocruz.

## Repositórios e Credenciais

- **Servidor Git institucional:** `https://gitea.incqs.fiocruz.br/incqs/`
- **Autenticação HTTPS local:** `credential.helper store` configurado no Git; em automações/scripts usar `GIT_TERMINAL_PROMPT=0 git push` para evitar travamento em prompt interativo.
- **Proteção de segredos:** nunca commitar arquivos de credenciais (`000-config.sh` com senhas, `config-desenvolvimento.sh`, `config-homologacao.sh`) nem backups (`.sql`, `backups/`, `logs/`). Versionar apenas modelos `.example` sem senhas.

## Padrão de Branches Temporárias (DevSecOps INCQS)

- Criar branches temporárias usando os prefixos padronizados:
  - `start/*` — inicialização de repositório/estrutura
  - `feature/*` — novas funcionalidades/migrações (ex.: `feature/glpi-10028-entidades-ad`)
  - `bugfix/*` — correções de erro
  - `hotfix/*` — correções emergenciais em produção
- Commits lógicos, descritivos e em **português do Brasil**, integrados via Pull Request.

## Publicação para Ambiente de Desenvolvimento (Scripts `090` e `091`)

1. **`090-clonar_atualizar_repo_gitea.sh` (Código):**
   - Reclona `gitea.incqs.fiocruz.br/incqs/servicedesk.git`, sincroniza o GLPI 10.0.28 gerado localmente preservando arquivos de infraestrutura do container e ignorando `config/` e `files/`.
   - Cria branch temporária no padrão DevSecOps, realiza commits lógicos e envia para `origin`.
2. **`091-atualizar_bd_desenvolvimento.sh` (Banco de Dados):**
   - Lê credenciais de `config-desenvolvimento.sh` (criado a partir de `config-desenvolvimento.sh.example`, ignorado no `.gitignore`).
   - Faz backup preventivo do banco destino (`dv-servicedesk` em `dv-db-lnx-v1.incqs.rj:3346`) em `backups/`.
   - Gera dump consistente (`utf8mb4`, `--single-transaction`, routines, triggers) do banco local `servicedesk_prd` e importa no destino.
   - Aplica ajustes pós-importação para ambiente containerizado (docroot `/`): reescreve `/servicedesk_prd/pics/` → `/pics/` em `glpi_entities.custom_css_code` e opcionalmente atualiza `url_base` / `url_base_api` (`DEV_URL_BASE`).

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
