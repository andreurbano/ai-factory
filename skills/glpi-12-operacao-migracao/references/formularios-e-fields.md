# Formulários (Formcreator → Forms Nativo) e Plugin Fields (GLPI 12.0.3+)

---

## 1. Regra de Ouro da Transição de Formulários

| Ambiente | Tecnologia de Formulários | Como Atuar |
| :--- | :--- | :--- |
| **GLPI 10.0.28 (Legado)** | Plugin **Formcreator** (`2.13.x`) | Apenas manutenção do ambiente legado (`glpi-10-018`) e preparação de dados para migração. |
| **Migração (`10.0.28 → 12.0.3+`)** | Comando nativo `bin/console migration:formcreator_plugin_to_core` | Executar **somente após** instalar e ativar o **Fields 1.25.1+** e rodar `plugin:resume_execution`. |
| **GLPI 12.0.3+ (Padrão Atual)** | Módulo Nativo **Forms** (`Administração > Forms`) | **Todo novo formulário no GLPI 12+ deve ser criado no módulo nativo Forms.** Não instalar Formcreator `2.x` no GLPI 12. |

> **Alerta obrigatório:** sempre que o usuário pedir um novo formulário no GLPI 12 citando "Formcreator", orientar explicitamente o uso do módulo nativo **Forms**.

---

## 2. Boas Práticas de Modelagem no Módulo Nativo Forms

1. **Identificação padronizada:** prefixar ou categorizar por Entidade/Departamento (`CRA`, `LABMET`, `CiBio`, `SGT`, `SGTI`, `ATPI`).
2. **Escopo e controle de acesso:** definir Entidade dona, `is_recursive`, políticas de acesso (Perfis, Grupos, Usuários ou Acesso Direto) e validadores.
3. **Um formulário por processo:** evitar formulários gigantes com árvores condicionais profundas difíceis de manter.
4. **Destinos (Destinations):** configurar corretamente Chamado/Mudança/Problema (título dinâmico, conteúdo, categoria ITIL, tipo, urgência, grupo atribuído e mapeamento para campos do Fields).
5. **Diagnóstico estruturado:** se um formulário não aparece para um usuário, checar nesta ordem:
   1. Ativo e publicado?
   2. Entidade ativa e herança (`is_recursive`)?
   3. Controle de acesso (Perfis/Grupos/Usuários)?
   4. Condições de exibição?
   5. Cache (`bin/console cache:clear`) e logs (`php-errors.log` / `sql-errors.log`) — nunca mascarar erro de permissão com CSS ou SQL manual.
6. **Descrições e Ícones Nativos no Catálogo de Serviços (`glpi_forms_categories` e `glpi_forms_forms`):**
   - **Descrição abaixo do título do card:** o template nativo `service_catalog_item.html.twig` renderiza `glpi_forms_categories.description` (e `glpi_forms_forms.description`). Após migrar do Formcreator, preencher `glpi_forms_categories.description` a partir de `glpi_entities.comment` (com fallback para `glpi_plugin_formcreator_categories.comment`).
   - **Ícones SVG customizados (`Glpi\UI\IllustrationManager`):** colocar arquivos SVG `100×100` em `files/_pictures/illustrations/<arquivo>.svg` (`www-data:www-data`, `644`) e gravar `custom:<arquivo>.svg` na coluna `illustration`. Consultar o banco de ícones por temas em [glpi-banco-icones-imagens.md](./kb/glpi-banco-icones-imagens.md) ou usar `/novo-icone-glpi` para criar novos ícones padronizados.

---

## 3. Plugin Fields (`1.25.1+`) no GLPI 12.0.3+

O **Fields** permanece como plugin oficial ativo no GLPI 12 para blocos/abas de campos extras em Chamados, Ativos, Usuários e Entidades.

### Boas Práticas Operacionais
- **Tabelas dinâmicas:** sempre inventariar via `SHOW TABLES LIKE 'glpi_plugin_fields_%'` (nunca presumir nomes de tabela).
- **Tipo de dado definitivo:** alterar o tipo de um campo com dados em produção acarreta risco de perda de dados.
- **Permissões por Perfil e Entidade:** configurar leitura/escrita por Perfil em cada container e respeitar `entities_id` / `is_recursive`.
- **Arquivos gerados (`files/_plugins/fields/`):** preservar nas migrações e manter dono `www-data:www-data`; ao atualizar o plugin via `plugin:install fields --force`, o próprio `plugin_fields_install()` limpa classes obsoletas em `files/_plugins/fields/inc/*.class.php` e regenera as classes compatíveis com GLPI 12.
- **Volume persistente em container Docker (`/mnt/media-files/cra2/files/_plugins/fields/`):** classes geradas anteriormente pelo GLPI 10 sobrevivem no volume sem type-hint `bool` em `$can_be_translated`, disparando `PHP Fatal error: Type of PluginFields*Dropdown::$can_be_translated must be bool (as in class CommonTreeDropdown)` antes mesmo da tela de login. No `docker-entrypoint.sh`, **sempre** remover `files/_plugins/fields/{inc,front}/*.php` **antes** de acionar o console (evitando Fatal Error no autoload) e executar `php /var/www/html/bin/console plugins:fields:regenerate_files --no-interaction --allow-superuser` seguido de limpeza de `_cache/` e `chown`/`chmod` para `appuser:appgroup`.
- **Integração com plugins próprios:** quando uma regra de negócio ultrapassar o mapeamento nativo entre **Forms** e **Fields**, implementar via plugin próprio seguindo a skill `glpi-plugin-regras-negocio`.
