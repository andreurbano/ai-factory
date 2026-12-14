# Migração GLPI 10.0.28 → GLPI 12.0.3+ e Manutenção de Upgrades

> **Regra obrigatória:** antes de qualquer upgrade ou patch (`12.0.3 → 12.0.x`), validar requisitos via `bin/console system:check_requirements`, conferir release notes oficiais e executar ensaio completo em ambiente local/homologação com backup validado.

---

## 1. Requisitos e Breaking Changes Reais do GLPI 12.0.3+

| Área | O que mudou no GLPI 12 | Impacto Operacional no ServiceDesk INCQS |
| :--- | :--- | :--- |
| **PHP e Banco** | PHP **8.3+** obrigatório (`8.3`–`8.5`); MySQL **8.0+** / MariaDB **10.11+**. | Atualizar runtime (`004.01-InstalarConfigurarPhp83.sh`) antes de extrair o core 12; preservar PHP 8.1 para rollback. |
| **Web root `/public` obrigatório** | Servir a raiz do GLPI bloqueia acesso exibindo `index.html` (`The web server seems to be misconfigured`). | Apache local usa `conf-available/glpi12-servicedesk_prd.conf` (`Alias` + `RewriteBase /servicedesk_prd/` + bloqueio da raiz); Nginx Docker aponta `root /var/www/html/public`. |
| **Suspensão de plugins pós-`db:update`** | Ao detectar upgrade obrigatório, o GLPI 12 grava `plugins_execution_mode = suspended_by_update` em `glpi_configs`. | Qualquer `plugin:install`/`plugin:activate` falha até executar `bin/console plugin:resume_execution --no-interaction`. |
| **Formcreator → Forms nativo** | Módulo **Forms** é nativo no core (`glpi_forms_forms`); Formcreator `2.x` quebra no GLPI 12. | Migrar com o comando nativo `bin/console migration:formcreator_plugin_to_core` (embutido no core 12.0.3); todo novo formulário nasce em **Administração > Forms**. |
| **Tipagem PHP Estrita** | `CommonGLPI`/`CommonDBTM` impõem tipos nativos PHP; `Session::haveRight()` retorna `bool`. | Plugins legados incompatíveis (`gappessentials`, `mreporting`, `formcreator 2.x`) devem ser isolados antes do upgrade. |
| **Dependências Removidas** | `Guzzle` e `league/csv` removidos do core. | Plugins próprios que precisem dessas libs devem empacotá-las no próprio `composer.json`. |
| **CSRF e SSRF** | CSRF modernizado via headers do navegador; saídas HTTP/cURL do GLPI para rede local bloqueadas por padrão (SSRF). | Liberar explicitamente destinos internos autorizados na configuração de segurança do GLPI 12 quando houver integrações/webhooks locais. |
| **High-Level API v3** | API v3 (`/api.php/v3.0` + header `GLPI-API-Version`) adicionada ao lado das v1/v2. | Usar API v3 para novas integrações; troca da própria senha exige `current_password`. |
| **Base de Conhecimento (KB)** | Reescrita com Tiptap; categorias convertidas em hierarquia em árvore de artigos. | Revisar visibilidade/permissões da KB após o upgrade. |
| **Tamanho de documentos** | O `db:update` sinaliza documentos sem tamanho salvo no banco. | Executar `bin/console migration:compute_documents_size --no-interaction` após o upgrade. |

---

## 2. Ordem Obrigatória da Migração (`glpi_servicedesk_100028to120003`)

1. **Inventário e Backups (`001.01`, `001.02`, `001.03`):**
   - Contagens baseline (`glpi_entities`, `glpi_users`, `glpi_profiles`, `glpi_tickets`, `glpi_documents`, `glpi_plugin_formcreator_*`, `glpi_plugin_fields_*`).
   - Dump SQL consistente (`mysqldump --single-transaction --routines --triggers --hex-blob --no-tablespaces`) + tarball de `config/`, `files/`, `plugins/`, `marketplace/` e `/etc/apache2` + `/etc/php`.
2. **Download com SHA-256 (`002.01`):** validar integridade dos pacotes oficiais (GLPI `12.0.3`, Fields `1.25.1`, etc.).
3. **Preparação na 10.0.28 (`003.01`):**
   - `maintenance:enable`, dump isolado das tabelas de Formcreator e Fields, remoção de duplicatas entre `plugins/` e `marketplace/` e desativação de plugins legados incompatíveis (sem desinstalar — preservando dados no BD).
4. **Runtime PHP 8.3 (`004.01`):** instalar extensões obrigatórias (`curl`, `gd`, `intl`, `ldap`, `mbstring`, `mysql`, `xml`, `zip`, `bz2`, `bcmath`, `opcache`, `apcu`), alternar CLI + Apache.
5. **Upgrade do Core (`005.01`):**
   - Isolar `10.0.28` em `servicedesk_prd_old_10.0.28`, extrair `12.0.3`, preservar `config/` (`config_db.php`, `glpicrypt.key`), `files/` e `pics/` (no-clobber + favicon), sem copiar plugins legados.
   - Rodar `system:check_requirements`, `db:update --no-interaction`, `database:check_schema_integrity` e `cache:clear`.
6. **Servidor Web `/public` (`005.02`):** configurar Apache `Alias /servicedesk_prd -> .../public` (ou VirtualHost/Nginx `/public`), validar `apache2ctl configtest` e checar HTTP.
7. **Plugin Fields Primeiro (`006.01`):**
   - Extrair Fields `1.25.1+`, preservar `files/_plugins/fields/`, rodar `plugin:resume_execution`, `plugin:install fields --force --no-interaction` e `plugin:activate fields --no-interaction`.
8. **Formcreator → Forms Nativo (`006.02`):**
   - Garantir `plugin:resume_execution` ativo (para o hook do Fields migrar perguntas de campos extras) e executar `migration:formcreator_plugin_to_core --no-interaction`.
   - Reconciliar `glpi_plugin_formcreator_forms` vs `glpi_forms_forms`.
9. **Validação e Reabertura (`007.01`):**
   - `maintenance:disable`, `cache:clear`, `system:status`, reconciliação de contagens, teste HTTP sem página de erro `/index.html`, inspeção de `php-errors.log` e `sql-errors.log`.

---

## 3. Patches Futuros na Série 12 (`12.0.3 → 12.0.x`)

1. Backup SQL + arquivos + manutenção ativa (`maintenance:enable`).
2. Substituir core preservando `config/`, `files/`, `pics/` e plugins compatíveis em `plugins/`.
3. Rodar `system:check_requirements` → `db:update --no-interaction` → `plugin:resume_execution` → `database:check_schema_integrity` → `cache:clear`.
4. Validar plugins próprios (ciclo de boot + logs) e `maintenance:disable`.

---

## 4. Estratégia de Rollback (`099.01-RollbackParaVersao10.sh`)

Em caso de falha crítica:
1. Parar Apache (`service apache2 stop`).
2. Recriar banco limpo e restaurar `ultimo_backup_pre_glpi12.sql` (verificando SHA-256).
3. Restaurar `servicedesk_prd_old_10.0.28` (ou tarball de arquivos) e ajustar permissões `www-data`.
4. Desabilitar `glpi12-servicedesk_prd` (`a2disconf`), reverter PHP `8.3 → 8.1`, desativar manutenção e iniciar Apache.
