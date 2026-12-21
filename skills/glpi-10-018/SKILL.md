---
name: glpi-10-018
description: 'Skill GLPI 10+ para os ambientes ajuda_harpya e servicedesk — GLPI 10.0.18 (ajuda_harpya) / 10.0.05→10.0.28 (servicedesk) + Formcreator 2.13.10 + Plugin Fields 1.21.21, MySQL 8.0.46/8.4.11, Apache 2.4.52 / Nginx+Docker PHP 8.3, PHP 8.1.2. USE QUANDO: editar/criar scripts .sh de atualização e customização do GLPI; criar/alterar/excluir perfis, grupos, categorias, dashboards; configurar direitos (glpi_profilerights, profiles_users); trabalhar com FormCreator e Plugin Fields (containers, campos, hooks); ocultar campos/botões via CSS customizado (glpi_entities.custom_css_code); importar avatares (files/_pictures); trocar favicon; sincronizar LDAP/AD (glpi_authldaps, ldap:synchronize_users, sync_field samaccountname); publicar para homologação (scripts 90/91) ou desenvolvimento/Gitea seguindo o fluxo DevSecOps INCQS (scripts 090/091, branches temporárias, PRs, dv-servicedesk); debugar cache de CSS, notificationtargets, displaypreferences, regras de negócio. NÃO USE para: modificar código core do GLPI (proibido por decisão do usuário); outras aplicações PHP fora do GLPI.'
argument-hint: 'Pergunte sobre GLPI 10+, scripts de atualização, perfis, Formcreator, Plugin Fields ou homologação'
---

# GLPI 10+ (ajuda_harpya e servicedesk) — Convenções e Procedimentos

Skill de conhecimento acumulado dos projetos `glpi_ajudaharpya_009010to100018`
e `glpi_servicedesk_100005to100028`. Mantida na Fábrica de IA (`~/ai-factory/skills/glpi-10-018/`)
com base de conhecimento sincronizada a partir de `~/ai-factory/knowledge-base/`.

## Projetos atendidos

1. **glpi_ajudaharpya_009010to100018** — GLPI 9.0.10 → 10.0.18 (detalhes em
   [Convenções ajuda_harpya](./references/kb/glpi-ajudaharpya-conventions.md)).
2. **glpi_servicedesk_100005to100028** — GLPI 10.0.05 → 10.0.28 em instância
   local isolada (`/var/www/html/servicedesk100028`, BD `servicedesk100028`,
   `000-config.sh.example` + `.gitignore`, lote de 40 scripts `001`..`025.4`
   incluindo `008-favicon.sh`), com padrão modular por entidade (`.1` entidade →
   `.2` categoria → `.3` formulários → `.4` identidade visual em paleta pastel)
   para **LABMET (`021.x`)**, **CiBio (`022.x`)**, **SGT (`023.x`)**,
   **SGTI (`024.x`)** e **ATPI (`025.x`)**, além da publicação DevSecOps INCQS
   (`090`/`091`). Detalhes em
   [Convenções GLPI servicedesk](./references/kb/glpi-servicedesk-conventions.md).
   As convenções de perfis/grupos/ids da ajuda_harpya **NÃO** valem
   automaticamente para o servicedesk — conferir no BD antes de reutilizar.

## Stack de referência

| Componente | Versão |
|------------|--------|
| GLPI | 10.0.18 (ajuda_harpya) / 10.0.28 (servicedesk) |
| Plugin Formcreator | 2.13.10 |
| Plugin Fields | 1.21.21 |
| MySQL | 8.0.46 / 8.4.11 |
| Web / PHP | Apache 2.4.52 + PHP 8.1.2 / Nginx + Docker PHP 8.3 |

## Quando usar

- Criar/editar scripts `NN-nome.sh` de migração ou customização.
- Mexer em perfis (`glpi_profiles`), entidades, grupos, categorias, dashboards, direitos.
- Trabalhar com FormCreator (formulários, questões, alvos) e Plugin Fields
  (containers DOM/tab, campos, visibilidade por perfil).
- Personalizar interface via CSS customizado da Entidade (não tocar no core).
- Publicar dev → homologação (scripts `90`/`91`) ou Gitea/Desenvolvimento (`090`/`091`).
- Depurar comportamento de cache, hooks de plugin ou polimorfismo
  (`itemtype='Profile'/'Group'`).

## Regras de ouro (IMPORTANTE)

1. **NÃO modificar arquivos .php do CORE do GLPI** (ex.: `src/Entity.php`,
   templates). O usuário recusa essa solução porque dificulta o upgrade.
   Preferir: CSS customizado da Entidade, plugins próprios, hooks registrados
   via `$PLUGIN_HOOKS` no `setup.php` do plugin.
2. **Cache do GLPI (`$GLPI_CACHE` em `files/_cache/core/`)**: tanto
   `Entity::getUsedConfig` (`custom_css_code`) quanto `getSonsOf` (árvore de
   entidades `glpi_entities` e categorias `glpi_plugin_formcreator_categories`)
   são cacheados em `files/_cache/core/`. `INSERT`/`UPDATE` SQL direto **NÃO
   invalida** esse cache. Além de atualizar `ancestors_cache` e zerar
   `sons_cache = NULL` nos pais, forçar limpeza com
   `sudo -u www-data php bin/console cache:clear` e `sudo rm -rf files/_cache/core`
   (sem `|| true`). Para CSS, verificar com `curl`; para novas entidades,
   refazer login para atualizar `$_SESSION['glpiactiveentities']`.
3. **Idempotência, segurança e portabilidade nos scripts**: resolver IDs por
   **NOME / `completename`** (nunca id fixo), usar marcadores CSS de abertura e
   fechamento (`/* Harpya-... */` e `/* /Harpya-... */`), manter `000-config.sh`
   e `config-desenvolvimento.sh` fora do Git (`*.example` + `.gitignore` +
   `chmod 600`), usar `clear 2>/dev/null || true`, `MYSQL_PWD`, `chmod 644` em
   arquivos PHP `mktemp` antes de `sudo -u www-data -E php`, porta livre +
   `ExitOnForwardFailure=yes` em túneis SSH (`001`) e geração limpa de
   `config_db.php` via PHP (`004`, `chmod 640`, `glpicrypt.key` `chmod 600`).
4. **Mudança de direito/perfil/entidade exige novo login** do usuário para valer.
5. **Perfil com `glpi_profiles.interface='helpdesk'`** não vê abas da interface
   central (ex.: aba Histórico), mesmo com o direito concedido.
6. **Comunicação e documentação**: responder sempre em **português do Brasil** e
   manter `executar_todos.sh`, `README.md` e a base de conhecimento em
   `~/ai-factory/knowledge-base/` atualizados sempre que scripts ou convenções
   forem criados/alterados.

## Base de Conhecimento (Referências Detalhadas)

Antes de alterar qualquer script ou query, leia a seção correspondente na base
consolidada sincronizada em `references/kb/`:

- [Convenções GLPI servicedesk](./references/kb/glpi-servicedesk-conventions.md)
- [Convenções GLPI ajuda_harpya](./references/kb/glpi-ajudaharpya-conventions.md)
- [Padrões de Ambiente e Scripts](./references/kb/padroes-ambiente-e-scripts.md)
- [Fluxo DevSecOps INCQS (Gitea / 090 / 091)](./references/kb/devsecops-incqs-gitea.md)
