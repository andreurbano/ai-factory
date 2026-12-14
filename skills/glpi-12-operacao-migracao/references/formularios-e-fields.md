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

---

## 3. Plugin Fields (`1.25.1+`) no GLPI 12.0.3+

O **Fields** permanece como plugin oficial ativo no GLPI 12 para blocos/abas de campos extras em Chamados, Ativos, Usuários e Entidades.

### Boas Práticas Operacionais
- **Tabelas dinâmicas:** sempre inventariar via `SHOW TABLES LIKE 'glpi_plugin_fields_%'` (nunca presumir nomes de tabela).
- **Tipo de dado definitivo:** alterar o tipo de um campo com dados em produção acarreta risco de perda de dados.
- **Permissões por Perfil e Entidade:** configurar leitura/escrita por Perfil em cada container e respeitar `entities_id` / `is_recursive`.
- **Arquivos gerados (`files/_plugins/fields/`):** preservar nas migrações e manter dono `www-data:www-data`; ao atualizar o plugin via `plugin:install fields --force`, o próprio `plugin_fields_install()` limpa classes obsoletas em `files/_plugins/fields/inc/*.class.php` e regenera as classes compatíveis com GLPI 12.
- **Integração com plugins próprios:** quando uma regra de negócio ultrapassar o mapeamento nativo entre **Forms** e **Fields**, implementar via plugin próprio seguindo a skill `glpi-plugin-regras-negocio`.
