# Migração GLPI 10.0.18 → GLPI 12.0.3

> **Regra obrigatória:** antes de executar em qualquer ambiente, confirmar na documentação oficial do GLPI (`glpi-project.org` / release notes) se o salto `10.0.18 → 12.0.3` é suportado diretamente ou se exige versão intermediária (ex.: última 10.0.x ou 11.0.x) para o seu conjunto de plugins.

---

## 1. Requisitos e Breaking Changes Reais do GLPI 12.0.3

| Área | O que mudou no GLPI 12 | Impacto em Migração e Plugins Próprios |
| :--- | :--- | :--- |
| **PHP e Banco** | PHP **8.3+** obrigatório (8.4/8.5 conforme suporte oficial); MariaDB **10.11+** ou MySQL **8.0+**. | Atualizar runtime antes do upgrade; validar extensões PHP exigidas pelo `bin/console system:check_requirements`. |
| **Formcreator → Forms** | Módulo **Forms** passou a ser **nativo** no core (a partir do GLPI 11). | Formcreator `2.x` é incompatível com GLPI 12 (quebra em métodos removidos como `Plugin::getWebDir()`). Formulários migram para **Administração > Forms**. |
| **Tipagem PHP Estrita** | Classes do core (`CommonGLPI`, `CommonDBTM`) aplicam tipos nativos PHP em parâmetros e retornos; `Session::haveRight()` retorna estritamente `bool`. | Plugins legados sem tipos explícitos em métodos sobrescritos causam `Fatal error` no PHP 8.3+. |
| **Proteção CSRF** | Mecanismo legado de token manual foi substituído/modernizado por validação nativa de headers do navegador. | Formulários customizados e chamadas AJAX que dependem de `_glpi_csrf_token` ou `Session::checkCSRF()` legado precisam de revisão. |
| **Dependências Removidas** | `Guzzle` e `league/csv` não vêm mais empacotados no core. | Plugins que usam essas libs devem declará-las no próprio `composer.json` ou refatorar. |
| **High-Level API v3** | Nova API v3 (`/api.php/v3.0` ou header `GLPI-API-Version`) com schemas tipados e suporte a ativos/campos customizados (v1 e v2 mantidas). | Novos projetos devem usar API v3. Em schemas de ativos customizados na v3, `state` foi renomeado para `status`. Troca da própria senha via API exige `current_password`. |
| **Base de Conhecimento (KB)** | Reescrita com Tiptap; categorias antigas foram substituídas por hierarquia em árvore (artigos pai/filho). | Plugins que leem tabelas antigas de categorias de KB precisam de refatoração; revisar permissões de visibilidade da KB após upgrade. |
| **Segurança SSRF (Saída HTTP)** | Requisições cURL/HTTP originadas pelo GLPI para a rede interna local passam a ser bloqueadas por padrão. | Integrações internas (webhooks, APIs locais) precisam ser explicitamente autorizadas na configuração de segurança do GLPI. |
| **Segurança 12.0.3** | A patch release `12.0.3` corrige vulnerabilidades críticas/altas (credenciais de agentes, acesso indevido a documentos em chamados, escalonamento de privilégio e criação cross-entity). | Mirar sempre na `12.0.3` (ou patch mais recente da série `12.0.x`), nunca em `12.0.0`. |

---

## 2. Fase 1 — Inventário e Planejamento
1. **Inventariar ambiente de origem (`10.0.18`):**
   - Versões exatas de SO, Apache/Nginx, PHP, MySQL/MariaDB, GLPI e todos os plugins (Marketplace e manuais).
   - Entidades, perfis, grupos, usuários, regras de negócio, notificações, crons, integrações (LDAP/AD, e-mail, coletores, APIs).
   - Customizações visuais (`glpi_entities.custom_css_code`, logos, favicons) e arquivos em `files/` e `config/`.
   - Volumetria: tamanho do banco, quantidade de registros nas tabelas críticas (`glpi_tickets`, `glpi_documents`, `glpi_entities`, tabelas `glpi_plugin_formcreator_*` e `glpi_plugin_fields_*`) e tamanho de `files/`.
2. **Checar compatibilidade de plugins:**
   ```bash
   # Inspecionar versão mínima/máxima declarada em cada plugin
   grep -rn -i "glpi.*version\|min.*glpi\|max.*glpi" /caminho/glpi/plugins/*/setup.php
   ```
3. **Definir plano operacional:** janela de manutenção, responsáveis, critérios objetivos de aceite e estratégia de rollback.

---

## 3. Fase 2 — Backup Consistente (BD separado de Arquivos)
Sempre separar backup do banco e backup dos arquivos (preservando chaves de criptografia `glpicrypt.key` em `config/`):

```bash
# 1. Backup lógico consistente do banco
mysqldump --single-transaction --routines --triggers --hex-blob \
  -u USUARIO -p BANCO > glpi_10018_backup_$(date +%F_%H%M).sql

# 2. Backup dos diretórios críticos e configurações do servidor web/PHP
tar czf glpi_10018_arquivos_$(date +%F_%H%M).tar.gz config files plugins marketplace
```
- Validar que o dump não está vazio/truncado e restaurar **primeiro em ambiente de Staging/Homologação** idêntico à produção.

---

## 4. Fase 3 — Ordem Obrigatória de Migração (Staging primeiro!)

A ordem dos plugins evita perda de vínculos entre formulários e campos customizados:

1. **Preparação ainda no GLPI `10.0.18` (em staging):**
   - Atualizar **Formcreator** para no mínimo **`2.13.10`** antes do upgrade do core (normaliza o schema das tabelas para leitura pela rotina de migração).
   - Exportar todos os formulários do Formcreator em JSON como backup lógico adicional.
   - Documentar todos os containers, campos e vínculos do **Fields** e inventariar suas tabelas reais (`SHOW TABLES LIKE 'glpi_plugin_fields_%'`).
   - Se usar **Generic Objects**, planejar a migração dele antes de Fields e Formcreator.
2. **Manutenção e Atualização de Runtime:**
   - Colocar o GLPI em modo de manutenção (`php bin/console maintenance:enable`).
   - Desativar plugins sem versão compatível confirmada para o GLPI 12.
   - Garantir PHP `8.3+` e extensões exigidas no servidor destino.
3. **Atualização do Core GLPI (`10.0.18 → 12.0.3`):**
   - Substituir o código do core preservando `config/`, `files/` (incluindo `files/_plugins/fields/`) e instalando apenas plugins compatíveis com a `12.0.3`.
   - Remover a pasta antiga do Formcreator `2.x` antes de subir o GLPI 12.
   - Executar via CLI:
     ```bash
     php bin/console system:check_requirements
     php bin/console database:update --no-interaction
     php bin/console database:check_schema_integrity
     ```
   - Validar charset (`utf8mb4`), collation, engine (`InnoDB`), índices, chaves estrangeiras e `AUTO_INCREMENT`.
4. **Migração dos Plugins na Ordem Correta:**
   1. **Fields primeiro:** instalar/atualizar o plugin **Fields** para versão compatível com GLPI 12 (`>= 1.23.0` / `1.24.6+` ou release oficial 12.0.x), copiar `files/_plugins/fields/` se aplicável e validar que containers/dados foram preservados.
   2. **Formcreator → Módulo Nativo Forms:** executar a migração dos formulários para o módulo nativo **Forms** (usando a rotina nativa CLI do GLPI ou o pacote transitório **Formcreator `3.0.0` Migration Tool**, conforme exigido pelo estado das tabelas legadas).
   3. **Limpeza pós-migração:** após validar todos os formulários em **Administração > Forms**, **desinstalar/remover** o pacote transitório `Formcreator 3.0.0`.
   4. **Plugins próprios:** portar e ativar um por vez, testando logs a cada ativação.
5. **Reabilitar serviço:** `php bin/console maintenance:disable` após validar logs.

---

## 5. Fase 4 — Reconciliação e Validação Pós-Migração
- **Contagens antes vs depois:** comparar total de entidades, usuários, perfis, chamados, anexos (`glpi_documents`), containers/registros do Fields e quantidade de formulários migrados.
- **Integridade de arquivos:** abrir anexos antigos em chamados para confirmar que `files/` e permissões de leitura estão íntegros.
- **Logs obrigatórios:** revisar `files/_log/php-errors.log`, `files/_log/sql-errors.log`, `files/_log/migration_to_*.log` e logs do Apache/Nginx/PHP-FPM.
- **Testes funcionais ponta a ponta:**
  - Login local e LDAP/AD, troca de Entidade e troca de Perfil.
  - Submissão de formulários migrados no módulo nativo **Forms** → geração do chamado/destino → preenchimento correto dos campos do **Fields**.
  - Regras de negócio nativas, notificações, tarefas automáticas (`cron`) e integrações de API.
  - Identidade visual (CSS e logos) em múltiplas Entidades e no modo claro/escuro.

---

## 6. Estratégia de Rollback
- Em caso de falha crítica fora da tolerância da janela:
  1. Ativar modo de manutenção / parar serviço web.
  2. Restaurar o dump SQL da `10.0.18` em banco limpo.
  3. Restaurar o tarball de `config/`, `files/`, `plugins/` e o código do GLPI `10.0.18` (e versão de PHP compatível).
  4. Manter o snapshot/ambiente `10.0.18` preservado em modo somente leitura durante todo o período de observação pós-virada.
