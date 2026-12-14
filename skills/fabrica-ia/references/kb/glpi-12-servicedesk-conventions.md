# GLPI 12.0.3+ (ServiceDesk INCQS) — Convenções e Pipeline de Migração

Convenções oficiais da série **GLPI 12.0.3 e superiores** no ambiente **ServiceDesk INCQS**, dando continuidade ao projeto `glpi_servicedesk_100005to100028` (10.0.5 → 10.0.28) por meio do projeto `glpi_servicedesk_100028to120003` (10.0.28 → 12.0.3).

## 1. Projetos da Trilha de Evolução

| Projeto | Pasta no Workspace | Escopo |
| :--- | :--- | :--- |
| **Legado 10.0.28** | `glpi_servicedesk_100005to100028` | Upgrade 10.0.5 → 10.0.28, entidades, Formcreator 2.x, CSS pastel, LDAP/AD e publicação `090`/`091` (atendido pela skill `glpi-10-018`). |
| **Migração 12.0.3+** | `glpi_servicedesk_100028to120003` | Upgrade in-place 10.0.28 → 12.0.3, PHP 8.3, Apache `/public`, Fields 1.25.1+, migração Formcreator → módulo nativo **Forms** e validação (atendido pela skill `glpi-12-operacao-migracao`). |
| **Plugins Próprios 12+** | `plugins/<slug>/` (em `/var/www/html/servicedesk_prd/plugins/` ou repos próprios) | Desenvolvimento de plugins PHP 8.3+ (PSR-4 + Twig + `CommonDBTM`) para cadastros e regras de negócio não nativas (atendido pela skill `glpi-plugin-regras-negocio`). |

## 2. Stack Confirmada (GLPI 12.0.3+)

| Componente | Ambiente Local (Dev) | Ambiente Container (Dev/Homolog INCQS) |
| :--- | :--- | :--- |
| **GLPI** | `12.0.3` (`/var/www/html/servicedesk_prd`) | `12.0.3+` (`/var/www/html`) |
| **PHP** | `PHP 8.3` (`/usr/bin/php8.3` + `libapache2-mod-php8.3`) | `PHP 8.3+` (imagem Harbor INCQS) |
| **Web Server** | Apache `2.4.52` com `Alias /servicedesk_prd -> .../public` (`conf-available/glpi12-servicedesk_prd.conf`) | Nginx servindo `root /var/www/html/public` na raiz `/` |
| **Banco de Dados** | MySQL `8.0.46` (`127.0.0.1:3306`, DB `servicedesk_prd`) | MySQL `8.4.11` (`dv-db-lnx-v1.incqs.rj:3346`, DB `` `dv-servicedesk` ``) |
| **Formulários** | Módulo nativo **Forms** (`Administração > Forms`, `glpi_forms_forms`) | Módulo nativo **Forms** |
| **Campos Extras** | Plugin **Fields `1.25.1+`** (compatível com GLPI `12.0.0`–`12.0.99`) | Plugin **Fields `1.25.1+`** |

## 3. Árvore de Entidades e Identidade Visual INCQS

A estrutura hierárquica herdada da 10.0.28 permanece válida no GLPI 12.0.3+:

- `FIOCRUZ` (id `0`, raiz — aplica CSS nas páginas anônimas/login)
  - `INCQS` (id `1`)
    - `CRA` (Central de Recebimento de Amostras — paleta âmbar/bege `#f4ebd7` / `#fec95c`)
    - `LABMET` (Laboratório de Metrologia — paleta rosé/vinho `#f7ecec` / `#cc3121`)
    - `CiBio` (Comissão Interna de Biossegurança — paleta ciano/marinho `#ebf4f5` / `#00858c`)
    - `SGT` (Serviço de Gestão do Trabalho — paleta violeta/ameixa `#efeaf6` / `#7a62a8`)
    - `SGTI` (Serviço de Gestão de TI — paleta verde-sálvia `#edf5ef` / `#6ca078`)
    - `ATPI` (Assistência Técnica de Projetos Institucionais — paleta rosa-antigo `#f7eef2` / `#d07c96`)

> **Atenção no GLPI 12:** seletores CSS específicos do antigo Formcreator (`#plugin_formcreator_*`, `.plugin_formcreator_formTile`) deixam de ter efeito nos formulários migrados para o módulo nativo **Forms**. Ajustes visuais para o catálogo/formulários nativos devem ser validados no DevTools da 12.0.3+ sobre classes Tabler / `glpi-form`.

## 4. Pipeline de Migração (`glpi_servicedesk_100028to120003`)

| Script | Responsabilidade |
| :--- | :--- |
| `000.00-ExecutarTodosScripts.sh` | Orquestrador sequencial (`SCRIPTS="..."` permite retomar etapas pontuais; `DRY_RUN=1` simula). |
| `000.01-DeclararVariaveisGlobais.sh` | Variáveis globais, versões, URLs e hashes SHA-256 oficiais. |
| `000.02-CredenciaisLocais.sh` | Credenciais MySQL locais (`chmod 600`, fora do Git; modelo em `.example`). |
| `000.03-FuncoesComuns.sh` | Biblioteca compartilhada (`glpi_console`, manutenção, `retomar_execucao_plugins`, permissões, SHA-256). |
| `001.01` / `001.02` / `001.03` | Inventário pré-migração, backup SQL consistente (`mysqldump`) e backup de arquivos/Apache/PHP. |
| `002.01-BaixarPacotesOficiais.sh` | Download e verificação SHA-256 (GLPI 12.0.3, Formcreator 2.13.10, Fields 1.25.1, Migration Tool). |
| `003.01-PrepararPluginsNaVersao10.sh` | Manutenção, dump isolado de Formcreator/Fields, higienização de duplicatas e desativação de plugins legados. |
| `004.01-InstalarConfigurarPhp83.sh` | Instalação/configuração do PHP 8.3 (CLI + Apache), mantendo PHP 8.1 disponível para rollback. |
| `005.01-AtualizarCoreParaGlpi12.sh` | Isola 10.0.28 em `servicedesk_prd_old_10.0.28`, extrai 12.0.3, preserva `config/`, `files/`, `pics/` e roda `db:update`. |
| `005.02-ConfigurarApachePublicGlpi12.sh` | Configura Apache `/public` obrigatório (`conf-available/glpi12-servicedesk_prd.conf` e `sites-available/servicedesk-glpi.conf`). |
| `006.01-InstalarAtualizarPluginFields.sh` | Retoma execução de plugins (`plugin:resume_execution`), instala (`--force`) e ativa Fields `1.25.1`. |
| `006.02-MigrarFormcreatorParaFormsNativo.sh` | Executa `migration:formcreator_plugin_to_core` nativo do GLPI 12 e reconcilia contagens em `glpi_forms_forms`. |
| `007.01-ValidarPosMigracao.sh` | Desativa manutenção, valida `system:status`, banco, plugins, rota HTTP `/public` e logs PHP/SQL. |
| `099.01-RollbackParaVersao10.sh` | Contingência completa (`CONFIRMAR_ROLLBACK=SIM`): restaura banco, pasta 10.0.28, conf Apache e PHP 8.1. |

## 5. Gotchas Reais Validados na 12.0.3

1. **`Checking a plugin state is forbidden when plugins execution is suspended`:** após `db:update`, o GLPI 12 suspende plugins (`plugins_execution_mode = suspended_by_update`). Sempre rodar `bin/console plugin:resume_execution` antes de `plugin:install`/`plugin:activate`.
2. **`The web server seems to be misconfigured`:** ocorre quando o Apache/Nginx serve a raiz do GLPI em vez de `/public` ou não encaminha rotas para `/public/index.php` via `mod_rewrite`/`try_files`.
3. **Comandos CLI de migração nativos na 12.0.3:** `migration:formcreator_plugin_to_core` já vem embutido no core (`src/Glpi/Console/Migration/FormCreatorPluginToCoreCommand.php`), dispensando na prática o pacote transitório Formcreator 3.0.x.
4. **Plugins legados removidos/isolados na 12.0.3:** `formcreator` (substituído pelo módulo nativo Forms), `gappessentials` e `mreporting` (aguardar versões oficialmente compatíveis com GLPI 12 antes de reintroduzir).
5. **Segurança SSRF e API v3:** chamadas HTTP de saída para a rede interna precisam de liberação explícita na configuração de segurança do GLPI 12; novas integrações devem usar a High-Level API v3 (`/api.php/v3.0`).
