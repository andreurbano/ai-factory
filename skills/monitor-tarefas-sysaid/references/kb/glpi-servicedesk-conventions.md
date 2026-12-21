# GLPI (servicedesk) — Convenções do projeto glpi_servicedesk_100005to100028

Projeto de migração GLPI do servicedesk: **10.0.05 → 10.0.28**.
Pasta do workspace: `glpi_servicedesk_100005to100028`.

## Stack

- Versão origem (produção): GLPI 10.0.5.
- Versão alvo: **10.0.28** (confirmado; `000-config.sh` tem
  `GLPI_VERSION_ALVO="10.0.28"`). Upgrade direto 10.0.05 → 10.0.28.
- Web server local: Apache, usuário `www-data` (`GLPI_WEB_USER`).

## Ambientes

- **Produção**: SSH `andre.urbano@servicedesk.incqs.fiocruz.br` porta 8932;
  MySQL `dblnx-a-v3.incqs.fiocruz.br:3306`, user/db `servicedesk`.
- **Desenvolvimento (Container Docker + Gitea Action)**:
  - URL: `https://dv-servicedesk.incqs.fiocruz.br/`
  - Repositório Gitea da aplicação: `https://gitea.incqs.fiocruz.br/incqs/servicedesk.git`
    (clone local em `/home/urbano/dev/sources/php/glpi/servicedesk`).
  - Banco de dados: `dv-db-lnx-v1.incqs.rj:3346` (MySQL `8.4.11`), database
    `` `dv-servicedesk` `` (com hífen — sempre usar crases no SQL), usuário
    `andre.urbano` (grants em `` `dv-servicedesk`.* ``, sem `DROP DATABASE`,
    `SUPER` nem `PROCESS`).
  - Container (`Dockerfile` + `nginx/nginx.conf` + `docker-entrypoint.sh`):
    PHP 8.3 (imagem Harbor INCQS), Nginx servindo `root /var/www/html/public`
    na raiz `/` (porta `8080`), volumes persistentes em `/mnt/media-files/cra2`
    (`inc/based_config.php` aponta `GLPI_CONFIG_DIR` e `GLPI_VAR_DIR` para
    `/mnt/media-files/cra2/config` e `/mnt/media-files/cra2/files`).
- **Local (instância isolada 10.0.28)**: MySQL user `andre`, db `servicedesk100028` (`NOME_DB_LOCAL`).
- **GLPI local**: `/var/www/html/servicedesk100028` (`GLPI_DIR_LOCAL`) — isolado para coexistir lado a lado com o GLPI 12.0.3 em `/var/www/html/servicedesk120003` (e sem sobrescrever `/var/www/html/servicedesk_prd`).
- **Arquivos produção (SFTP)**: `/mnt/WWW/cra2` (`GLPI_REMOTE_DIR`).
- **Chave de criptografia**: `/mnt/FILES/cra2/config/glpicrypt.key`
  (`GLPI_CRYPT_KEY_SOURCE`), com fallback local em `004-upgrade_glpi.sh` para
  `/var/www/html/servicedesk_prd_old_10.0.28/config/glpicrypt.key` e
  `/var/www/html/servicedesk_prd/config/glpicrypt.key`.

## Segredos

- Credenciais de produção/local ficam em `000-config.sh` (`chmod 600`, **não versionado** e listado no `.gitignore`), criado a partir do modelo versionado sem senhas **`000-config.sh.example`** (`cp -n 000-config.sh.example 000-config.sh && chmod 600 000-config.sh`).
- Credenciais do banco de desenvolvimento (`DEV_DB_*`) e parâmetros do Gitea
  ficam em `config-desenvolvimento.sh` (`chmod 600`, ignorado no `.gitignore`),
  com modelo versionado sem senhas em `config-desenvolvimento.sh.example`.
- ⚠️ Senhas que iniciam com `#` não devem ser escritas sem cuidado em arquivos
  `.cnf` do MySQL (risco de interpretação como comentário); preferir passar via
  variável de ambiente `MYSQL_PWD` (não aparece em `ps` nem em logs).

## Scripts (ordem de execução)

| Script | Função |
|--------|--------|
| `000-config.sh` / `000-config.sh.example` | Variáveis globais + segredos (`000-config.sh` ignorado no `.gitignore`, `chmod 600`; `.example` versionado sem senhas) |
| `001-bkp_bd_servicedesk_prd.sh` | Backup produção: seleciona porta local livre para túnel SSH (`ExitOnForwardFailure=yes`, ControlMaster `-M -S`), executa `mysqldump` com `MYSQL_PWD` em `.tmp` e move atomicamente para `.sql` se não-vazio |
| `002-restaura_bd_servicedesk_prd.sh` | Seleciona o backup `.sql` mais recente **não-vazio**, recria o banco local limpo em `utf8mb4` (`DROP DATABASE IF EXISTS` + `CREATE DATABASE`, via `RECRIAR_BANCO=1`) e restaura com `MYSQL_PWD` |
| `003-sftp_download_glpi.sh` | lftp mirror: código (`GLPI_REMOTE_DIR`) + avatares `/mnt/FILES/cra2/files/_pictures` → `GLPI_DIR_LOCAL` (respeitando `GLPI_WEB_USER`) |
| `004-upgrade_glpi.sh` | Upgrade `10.0.5 → 10.0.28`: baixa GLPI, ativa/desativa modo manutenção (`maintenance:enable`/`disable`), migra config/files/plugins/pics, testa `127.0.0.1`/`localhost` via PHP `mysqli`, gera `config/config_db.php` limpo preservando flags booleanas ativas (`chmod 640`), garante `glpicrypt.key` (`chmod 600`), executa `db:update` e reativa plugins |
| `005-identidade_visual_login.sh` | Logo da tela de login (custom CSS da entidade raiz id 0) |
| `006-cores_identidade_visual.sh` | Cores da identidade visual (custom CSS em todas as entidades; fundo do app e do login `#f4ebd7`) |
| `007-logo_menu.sh` | Logo do menu/sidebar (URL absoluta `GLPI_ROOT_DOC`) |
| `008-favicon.sh` | Favicon (`img/favicon.ico` → `pics/favicon.ico`, idempotente) |
| `009-menu_usuario.sh` | Identidade visual do menu do usuário (`.user-menu .dropdown-menu`, fundo `#f4ebd7` + fonte cinza-escuro `#1e293b`) |
| `010-ocultar_menus.sh` | Oculta elementos da interface (busca global `form[role=search]`, link Home do breadcrumb `header.navbar .breadcrumb > li:first-child`, `.trigger-fuzzy`, coluna Categorias `#plugin_formcreator_wizard_categories`, ordenação `.plugin_formcreator_sort`, cards 'Meus 5 últimos formulários' `#plugin_formcreator_lastForms`, título do formulário `#plugin_formcreator_form > h1`, cabeçalho do formulário `#plugin_formcreator_form > .form_header`, `ticket.form.php`, `reminder.php`, `rssfeed.php`, todas as abas do central.php via `.nav-tabs li:has(...)`) |
| `011-importa_avatares.sh` | Importa avatares (`img/avatares/` → `files/_pictures/<sub>/<id>_<hex>.<ext>` + `_min`; ext `png`/`jpg`, thumbnail máx 500px via PHP GD; mapeia email→login→parte local do email) |
| `012-sincroniza_ldap_ad.sh` | Sincronização LDAP/AD: garante `glpi_authldaps` (UPSERT por `host`), fixa `sync_field=samaccountname`, consolida duplicatas LDAP e, por padrão, importa todos os novos (`--only-create-new`) + sincroniza existentes (`--only-update-existing`); limpeza de bulk OFF por padrão (`CLEAN_BULK_IMPORTS=0`) |
| `013-renomeia_perfis.sh` | Renomeia perfis em `glpi_profiles` (por nome, idempotente): `Usuário do CRA` → `Usuário` e `Administrador do CRA` → `Administrador` |
| `014-troca_logo_login.sh` | Troca o logo da caixa de login: copia `img/logos_fiocruz_sus35.png` → `pics/logos/logos-fiocruz-sus35.png`, atualiza `glpi_configs.text_login` (`context='core'`, `name='text_login'`) com o logo FIOCRUZ + SUS 35 anos e injeta CSS na entidade raiz (id 0) para exibir o logo **abaixo do botão Entrar** (não ao lado dos campos); limpa cache |
| `015-titulo_autenticacao.sh` | Título da aba do navegador: troca o sufixo `GLPI` por `ServiceDesk` no `<title>` de `templates/layout/parts/head.html.twig` (no 10.0.28 o sufixo é hardcoded no Twig, sem config em `glpi_configs`); limpa o cache de templates Twig (`files/_cache/templates`) |
| `016-tooltip_logo_login.sh` | Tooltip do logo da tela de login: troca o `title="GLPI"` do `<span class="glpi-logo">` em `templates/layout/page_card_notlogged.html.twig` por `Serviço de apoio a usuários para suporte e resolução de problemas.` (o 005 troca só a imagem via CSS); limpa o cache de templates Twig |
| `017-copyright_login.sh` | Copyright do rodapé da tela de login: troca o texto de `Html::getCopyrightMessage(false)` (renderizado via `{{ copyright_message|raw }}` em `templates/pages/login.html.twig`) por `Copyright(C) 2022-2026 - Serviço de Gestão de Tecnologia da Informação do INCQS`, sem tocar no PHP core; limpa o cache de templates Twig |
| `018-ocultar_titulo_login.sh` | Oculta o título "Faça login na sua conta" do card de login (`.page-anonymous .card-header`) via custom CSS na entidade raiz (id 0); limpa o cache |
| `019-logo_menu_entidades.sh` | Logo do menu por entidade: CRA → `logo_incqs_menor_cra_1782px.png`, CiBio → `logo_incqs_menor_cibio_1782px.png` e LABMET → `logo_incqs_menor_labmet_1782px.png` (`.sidebar .navbar-brand .glpi-logo` via custom CSS de cada entidade, resolvida por nome); copia imagens para `pics/logos/` |
| `020-atribuir_categoria_formularios_cra.sh` | Atribui a categoria `INCQS > CRA` (resolvida por `completename`) a TODOS os formulários com `plugin_formcreator_categories_id` vazio/em branco (NULL ou 0) ou apontando para categoria inexistente |
| `021.1-cria_entidade_labmet.sh` | Cria a entidade LABMET como sub-entidade de INCQS (nível 3, idempotente por `entities_id` + `name`), invalida `sons_cache` dos ancestrais (`0`, `1`) e da própria entidade e limpa `cache:clear` + `files/_cache/core` |
| `021.2-cria_categoria_labmet.sh` | Cria a categoria `LABMET` (`LABMET - Laboratório de Metrologia`) como filha de `INCQS` no FormCreator (`knowbase=0`), grava `ancestors_cache` (`{"12":12}`), invalida `sons_cache` do pai e limpa `cache:clear` + `files/_cache/core` |
| `021.3-cria_formularios_labmet.sh` | Clona os 7 formulários `FIOCRUZ > INCQS > CRA` → `FIOCRUZ > INCQS > LABMET` via `PluginFormcreatorForm::duplicate`, resolvendo entidades e categoria (`INCQS > LABMET`) por `completename`, renomeando para `Formulário LABMET 1..7`, aplicando descrição padrão (`blabla blabla bla blabla blabla blabla bla blabla`, inclusive atualizando existentes na categoria) e preservando cabeçalho; executa PHP como `www-data` (`chmod 644` no tmp) e limpa cache |
| `021.4-identidade_visual_labmet.sh` | Identidade visual própria da entidade `LABMET` (`FIOCRUZ > INCQS > LABMET`, renomeado de `021.4-copia_identidade_visual_labmet.sh`) em paleta pastel rosé/vinho baseada no logo `img/logo_incqs_menor_labmet_1782px.png` (`180×75`): fundo `#f7ecec`, texto/menu `#742c38`, primária/Enviar `#cc3121` (hover `#a92619`), cards `#fcf7f7` com hover/foco `#f1dada` + borda `#cc3121`, cabeçalho de seção `#eed3d5`, ocultação de menus (`010`), logo recolhido e limpeza de cache |
| `022.1-cria_entidade_cibio.sh` | Cria ou atualiza a entidade `CiBio` (`CiBio - Comissão Interna de Biossegurança`) como sub-entidade de `FIOCRUZ > INCQS` (resolvido por `completename`), invalida `sons_cache` dos ancestrais e limpa `cache:clear` + `files/_cache/core` |
| `022.2-cria_categoria_cibio.sh` | Cria a categoria `CiBio` (`CiBio - Comissão Interna de Biossegurança`) como filha de `INCQS` no FormCreator (`knowbase=0`), grava `ancestors_cache`, invalida `sons_cache` do pai e limpa cache |
| `022.3-cria_formularios_cibio.sh` | Clona os 7 formulários `FIOCRUZ > INCQS > CRA` → `FIOCRUZ > INCQS > CiBio` via `PluginFormcreatorForm::duplicate`, renomeando para `Formulário CiBio 1..7`, aplicando descrição (`blabla blabla bla blabla blabla blabla bla blabla`) e categoria `INCQS > CiBio`; executa PHP como `www-data` (`chmod 644`) e limpa cache |
| `022.4-identidade_visual_cibio.sh` | Identidade visual própria da entidade `CiBio` (`FIOCRUZ > INCQS > CiBio`, renomeado de `022.4-copia_identidade_visual_cibio.sh`) em paleta pastel ciano/azul-marinho baseada no logo `img/logo_incqs_menor_cibio_1782px.png`: fundo `#ebf4f5`, texto/menu `#182e53`, primária/Enviar `#00858c` (hover `#006b71`), cards `#f5fafa` com hover/foco `#d9ecee` + borda `#00858c`, cabeçalho de seção `#cde6e8`, ocultação de menus (`010`), logo expandido (`180×79`) + mesmo logo em versão retina recolhida (`logo_incqs_menor_cibio_recolhido.png`, `192×84` Lanczos exibida em `64×28`) e limpeza de cache |
| `023.1-cria_entidade_sgt.sh` | Cria ou atualiza a entidade `SGT` (`Entidade SGT - Serviço de Gestão do Trabalho`) como sub-entidade de `FIOCRUZ > INCQS` (resolvido por `completename`), invalida `sons_cache` dos ancestrais e limpa `cache:clear` + `files/_cache/core` |
| `023.2-cria_categoria_sgt.sh` | Cria a categoria `SGT` (`Categoria SGT - Serviço de Gestão do Trabalho`) como filha de `INCQS` no FormCreator (`knowbase=0`), grava `ancestors_cache`, invalida `sons_cache` do pai e limpa `cache:clear` + `files/_cache/core` |
| `023.3-cria_formularios_sgt.sh` | Clona os 7 formulários `FIOCRUZ > INCQS > LABMET` (`Formulário LABMET 1..7`) → `FIOCRUZ > INCQS > SGT` via `PluginFormcreatorForm::duplicate`, renomeando para `Formulário SGT 1..7` e aplicando categoria `INCQS > SGT` (herdando descrição/cabeçalho do LABMET); resolve entidades/categoria por `completename`, executa PHP como `www-data` (`chmod 644`) e limpa cache |
| `023.4-identidade_visual_sgt.sh` | Identidade visual própria da entidade `SGT` (`FIOCRUZ > INCQS > SGT`) em paleta pastel violeta/ameixa baseada no logo `img/logo_incqs_menor_sgt_violeta_1782px.png` (`180×79`): fundo `#efeaf6`, texto/menu `#3d2a63`, primária/Enviar `#7a62a8` (hover `#654e92`), cards `#f8f5fc` com hover/foco `#e4dcf2` + borda `#7a62a8`, cabeçalho de seção `#ddd4ee`, ocultação de menus (`010`), logo recolhido e limpeza de cache |
| `024.1-cria_entidade_sgti.sh` | Cria ou atualiza a entidade `SGTI` (`Entidade SGTI - Serviço de Gestão de Tecnologia da Informação`) como sub-entidade de `FIOCRUZ > INCQS` (resolvido por `completename`), invalida `sons_cache` dos ancestrais e limpa `cache:clear` + `files/_cache/core` |
| `024.2-cria_categoria_sgti.sh` | Cria ou atualiza a categoria `SGTI` (`Categoria SGTI - Serviço de Gestão de Tecnologia da Informação`) como filha de `INCQS` no FormCreator (`knowbase=0`), grava `ancestors_cache`, invalida `sons_cache` do pai e da própria categoria e limpa `cache:clear` + `files/_cache/core` |
| `024.3-cria_formularios_sgti.sh` | Clona os 7 formulários `FIOCRUZ > INCQS > LABMET` (`Formulário LABMET 1..7`) → `FIOCRUZ > INCQS > SGTI` via `PluginFormcreatorForm::duplicate`, renomeando para `Formulário SGTI 1..7` e aplicando categoria `INCQS > SGTI` (herdando descrição/cabeçalho do LABMET); resolve entidades/categoria por `completename`, executa PHP como `www-data` (`chmod 644`) e limpa cache |
| `024.4-identidade_visual_sgti.sh` | Identidade visual própria da entidade `SGTI` (`FIOCRUZ > INCQS > SGTI`) em paleta pastel verde-sálvia/floresta baseada no logo `img/logo_incqs_menor_sgti_verde_1782px.png` (`180×79`): fundo `#edf5ef`, texto/menu `#264e3a`, primária/Enviar `#6ca078` (hover `#538760`), cards `#f6fbf7` com hover/foco `#dcece0` + borda `#6ca078`, cabeçalho de seção `#d4e7d9`, ocultação de menus (`010`), logo recolhido e limpeza de cache |
| `025.1-cria_entidade_atpi.sh` | Cria ou atualiza a entidade `ATPI` (`Entidade ATPI - Assistência Técnica de Projetos Institucionais`) como sub-entidade de `FIOCRUZ > INCQS` (resolvido por `completename`), invalida `sons_cache` dos ancestrais e limpa `cache:clear` + `files/_cache/core` |
| `025.2-cria_categoria_atpi.sh` | Cria ou atualiza a categoria `ATPI` (`Categoria ATPI - Assistência Técnica de Projetos Institucionais`) como filha de `INCQS` no FormCreator (`knowbase=0`), grava `ancestors_cache`, invalida `sons_cache` do pai e da própria categoria e limpa `cache:clear` + `files/_cache/core` |
| `025.3-cria_formularios_atpi.sh` | Clona os 7 formulários `FIOCRUZ > INCQS > LABMET` (`Formulário LABMET 1..7`) → `FIOCRUZ > INCQS > ATPI` via `PluginFormcreatorForm::duplicate`, renomeando para `Formulário ATPI 1..7` e aplicando categoria `INCQS > ATPI` (herdando descrição/cabeçalho do LABMET); resolve entidades/categoria por `completename`, executa PHP como `www-data` (`chmod 644`) e limpa cache |
| `025.4-identidade_visual_atpi.sh` | Identidade visual própria da entidade `ATPI` (`FIOCRUZ > INCQS > ATPI`) em paleta pastel rosa-antigo/vinho-ameixa baseada no logo `img/logo_incqs_menor_atpi_rosa_1782px.png` (`180×79`): fundo `#f7eef2`, texto/menu `#7a284e`, primária/Enviar `#d07c96` (hover `#7a284e`), cards `#fcf7f9` com hover/foco `#f1dce4` + borda `#d07c96`, cabeçalho de seção `#eed3de`, ocultação de menus (`010`), logo recolhido e limpeza de cache |
| `999-cria_categoria_formulario.sh` | Utilitário genérico (ex-`023`): cria categoria do FormCreator filha de `INCQS` (parametrizável; padrão `CiBio`); knowbase nenhuma; idempotente por pai + nome; invalida `sons_cache` do pai |
| `999-clonar_formularios.sh` | Utilitário genérico (ex-`024`): clona formulários entre entidades via `PluginFormcreatorForm::duplicate` (parametrizável: origem/destino, SRC_NAMES/DST_NAMES, SET_CATEGORIA/SET_DESCRICAO/SET_CABECALHO) |
| `090-clonar_atualizar_repo_gitea.sh` | Publicação no Gitea (Fluxo DevSecOps INCQS): remove e reclona do zero `https://gitea.incqs.fiocruz.br/incqs/servicedesk.git` em `/home/urbano/dev/sources/php/glpi/servicedesk`, cria branch temporária validada (`start/*`, `feature/*`, `bugfix/*`, `hotfix/*`; padrão `feature/glpi-10028-entidades-ad`), sincroniza `GLPI_DIR_LOCAL` preservando infra de container e ignorando `config/` e `files/`, cria commits lógicos e faz push |
| `091-atualizar_bd_desenvolvimento.sh` | Atualização do banco de desenvolvimento (`dv-servicedesk` em `dv-db-lnx-v1.incqs.rj:3346`, credenciais em `config-desenvolvimento.sh` não versionado): backup preventivo em `backups/`, dump `utf8mb4` de `NOME_DB_LOCAL`, limpeza de views/tabelas (sem `DROP DATABASE`), importação, reescrita dinâmica de `LOCAL_ROOT_DOC_PREFIX` (`/$(basename "$GLPI_DIR_LOCAL")/pics/`) → `/pics/` no `custom_css_code` e validações finais |
| `executar_todos.sh` | Executa os **40 scripts** em lote (`001` até `025.4`, incluindo `008-favicon.sh`), valida existência de `000-config.sh`, usa `clear 2>/dev/null \|\| true` e repassa `DRY_RUN`/`DEBUG` (funciona em `DRY_RUN=1` mesmo em ambiente zerado ou sem `sudo`) |
| `090-clonar_atualizar_repo_gitea.sh` | Publicação DevSecOps INCQS (código): reclona `gitea.incqs.fiocruz.br/incqs/servicedesk.git`, sincroniza o GLPI 10.0.28 local preservando infraestrutura de container e ignorando `config/` e `files/`, cria branch temporária (`feature/*`), commita e faz push |
| `091-atualizar_bd_desenvolvimento.sh` | Publicação DevSecOps INCQS (banco): faz backup preventivo em `backups/`, gera dump `utf8mb4` do `servicedesk_prd`, importa no destino `dv-servicedesk` (`dv-db-lnx-v1.incqs.rj:3346`), reescreve `/servicedesk_prd/pics/` → `/pics/` no `custom_css_code` e opcionalmente atualiza `url_base`/`url_base_api` |
| `config-desenvolvimento.sh.example` | Modelo versionado (sem senhas) para criar `config-desenvolvimento.sh` (ignorado no `.gitignore`) usado pelos scripts `090`/`091` |
| `README.md` | Documentação do projeto (descrição de cada arquivo) |

## Documentação (README.md)

- Existe `README.md` na raiz do projeto. REGRA DO USUÁRIO: **toda vez que um
  arquivo for incluído/criado no projeto, atualizar o `README.md`** (listar e
  descrever a função de cada arquivo).
- `executar_todos.sh` executa os scripts `001`–`025.4` em lote (lista `SCRIPTS`,
  ordem fixa, log centralizado em `logs/executar_todos_*.log`, repassa
  `DRY_RUN`/`DEBUG` aos filhos). REGRA: **todo script novo deve ser adicionado à
  lista `SCRIPTS` do `executar_todos.sh`** (e ao README).
- README tem seções fixas a manter: **Tabelas**, **Organograma** (entidades
  FIOCRUZ id0 > INCQS id1 > CRA / CiBio / LABMET / SGT / SGTI / ATPI; perfis
  1/4/9/10/11), **Gráficos** (dashboards `glpi_dashboards_dashboards`: Central,
  Ativos, Assistência, Painel de pequenos chamados, Assistance requests counts,
  Central de Amostras) e **Processos** (formulários `glpi_plugin_formcreator_forms`
  + categorias). Atualizar essas seções sempre que scripts/regras de negócio mudarem.

## Gotchas

- `001` e porta `3307`: containers Docker locais podem ocupar a porta `3307`; sem `-o ExitOnForwardFailure=yes`, o `ssh -L` falha silenciosamente e o `mysqldump` conecta no MySQL errado (`Access denied ...@172.18.0.1`). O `001` agora detecta automaticamente porta livre (`3307..3507`), exige `ExitOnForwardFailure=yes`, fecha via ControlMaster no `trap EXIT` e grava dump atômico (`.tmp` → `.sql`).
- `002` sem recriação do banco: importar dump `10.0.5` sobre um banco já migrado para `10.0.28` deixa tabelas órfãs de versões intermediárias. O `002` recria o banco limpo em `utf8mb4` (`RECRIAR_BANCO=1`) e ignora dumps de 0 bytes.
- `003` usa `mirror --delete` (destrutivo no destino local) — sempre respeita `GLPI_DIR_LOCAL` (nunca hardcoded `/var/www/html/servicedesk_prd`).
- `004` e `config_db.php`: o `config_db.php` vindo da produção (~2 KB) possui blocos comentados antes das propriedades ativas — nunca usar regex simples (pode alterar um comentário e deixar a propriedade ativa errada). O `004` inspeciona a classe `DB` via PHP para preservar apenas flags booleanas ativas, detecta `127.0.0.1` vs `localhost` via `mysqli`, gera um `config_db.php` limpo (`chmod 640`) e garante `glpicrypt.key` (`chmod 600`, com fallback local).
- `004` e modo manutenção no GLPI 10: o comando CLI nativo é `maintenance:enable` / `maintenance:disable` (sem prefixo `glpi:`).
- `DRY_RUN=1` em instância nova/sem `sudo`: todos os scripts `004`..`025.4` toleram ausência prévia de `$GLPI_DIR`, `pics/logos`, templates Twig ou banco/entidades ainda não criados em `DRY_RUN=1` (emitindo `[DRY_RUN] Aviso:`), e `021.3`..`025.3` também checam permissão de leitura em `config_db.php` e escrita em `files/_log` antes de acionar PHP sem `sudo`.
- As convenções de perfis/grupos/ids da skill `glpi-10-018` são da **ajuda_harpya**
  e NÃO valem automaticamente aqui; conferir no BD `servicedesk` antes de
  reutilizar queries/customizações.
- **Cache de árvore (`sons_cache` + `ancestors_cache` + `files/_cache/core/`):**
  `INSERT` SQL direto em `glpi_entities` ou `glpi_plugin_formcreator_categories`
  NÃO limpa `$GLPI_CACHE` (`files/_cache/core/`). Sem invalidar `sons_cache = NULL`
  nos pais, preencher `ancestors_cache` (`[0,1]` em entidades; `{"<pai>":<pai>}`
  em categorias) **e** limpar `cache:clear` + `rm -rf files/_cache/core` (sem `|| true`),
  `getSonsOf('glpi_entities', 0)` e `$_SESSION['glpiactiveentities']` ficam presos
  no cache antigo e a nova entidade/categoria não aparece nos campos da interface
  do GLPI. Após limpar o cache, o usuário precisa fazer logout/login para renovar
  `$_SESSION['glpiactiveentities']`.
- **`mktemp` + `sudo -u www-data php`:** `mktemp` cria arquivos `0600` (`root:root`).
  Sempre aplicar `chmod 644 "$PHP_TMP"` antes de chamar `sudo -u "$WEB_USER" -E php "$PHP_TMP"`,
  senão o PHP falha com `Could not open input file`.
- **`clear` com `set -Eeuo pipefail`:** em shells não-interativos (`TERM=dumb`),
  `clear` sai com código 1 e aborta o script. Usar `clear 2>/dev/null || true`.
- **Preferência do usuário:** sempre responder em **português do Brasil**.
- **Git / Gitea:** remoto `https://gitea.incqs.fiocruz.br/incqs/glpi_servicedesk_100005to100028.git` com `credential.helper store` já configurado; usar `GIT_TERMINAL_PROMPT=0 git push` para nunca travar em prompt.

## Identidade visual do login (script 005)

- Logo da tela de login = elemento `<span class="glpi-logo">` em
  `templates/layout/page_card_notlogged.html.twig`. Regra compilada
  (`css_compiled/css_palettes_*.min.css`):
  `.page-anonymous .glpi-logo { --logo: url(../pics/logos/logo-GLPI-250-black.png); content: var(--logo); width:200px; height:110px; }`.
- **Páginas anônimas (login) aplicam o custom CSS da ENTIDADE RAIZ (id 0)**
  porque `FrontEndAssetsExtension::customCss()` usa `glpiactive_entity` se
  existir, senão `Entity id 0`. Então a troca do logo vai em
  `glpi_entities.custom_css_code` com `enable_custom_css=1` na entidade id 0
  (FIOCRUZ no servicedesk).
- O `{{ custom_css() }}` é injetado inline no `<head>` DEPOIS dos `<link>` de
  CSS; URLs relativas no CSS inline resolvem contra a URL da página
  (`/servicedesk_prd/`), então use `url("pics/logos/...")` (relativo, sem barra
  inicial) — `url("/pics/...")` quebraria em instalação com subdiretório.
- Substituição validada (funciona): desativar o conteúdo padrão e usar background:
  `.page-anonymous .glpi-logo { display:inline-block!important; content:none!important; background:transparent url("pics/logos/logo_incqs_service_desk_C_pequeno.png") no-repeat center!important; background-size:contain!important; width:300px!important; height:170px!important; }`
  (logo paisagem 891×505; ajustar width/height conforme a proporção da imagem).
- Imagem do logo: copiar para `GLPI_PATH/pics/logos/` (público via ProxyRouter
  `/pics/...`). O `004` preserva a pasta `pics/` no upgrade com `cp -rpn`
  (no-clobber): adiciona os arquivos customizados (logo do login) sem sobrescrever
  os assets core da nova versão. O `pics/favicon.ico` (que colide com o core) é
  tratado à parte: se o favicon antigo difere do novo (`cmp -s`), é copiado por
  cima — preservando o favicon personalizado.
- `strip_tags()` é aplicado ao `custom_css_code` na saída — evitar `<` e `>` no CSS.
- Limpeza de cache: o comando do console é **`cache:clear`** (alias
  `system:clear_cache`; NÃO existe `glpi:cache:clear`). Rodar como
  `sudo -u www-data php bin/console cache:clear` + apagar `files/_cache/core`.

## Logo FIOCRUZ + SUS 35 anos na caixa de login (script 014)

- No GLPI 10.0.28 o "Texto na caixa de login" (`glpi_configs.text_login`,
  `context='core'`) é renderizado em `templates/pages/login.html.twig` num
  **painel lateral direito** (`.col-auto.px-2.text-center`, ao lado de
  `.col-md-5` que tem o formulário), e não abaixo do formulário.
- `right_panel` (`index.php`) fica true quando `text_login` não é vazio (ou
  `use_public_faq`, ou hook `DISPLAY_LOGIN`).
- Para o logo FIOCRUZ + SUS 35 anos aparecer **abaixo do botão Entrar** (como na
  versão antiga), o script 014 injeta CSS na entidade raiz (id 0) que empilha as
  colunas do formulário:
  `.page-anonymous form > .row.justify-content-center { flex-direction: column !important; align-items: center !important; }`
  com o formulário (`.col-md-5`) em `width:100%; max-width:20rem` (campos/botão
  Entrar reduzidos e centralizados) e o painel do logo (`.col-auto`) em
  `width:100%; max-width:340px`; o `<img>` usa
  `.page-anonymous .rich_text_container img { display:block; margin:0 auto; max-width:340px; width:100%; height:auto }`.
- O card branco do login (`.page-anonymous .card.card-md`) é reduzido para
  `max-width:30rem` (o template usa `card_bg_width` → `.container-tight` com
  `style="max-width:60rem"`, então o card por padrão estica até 60rem), com
  `margin-left/right:auto` para centralizar.
- Imagem: `img/logos_fiocruz_sus35.png` → `pics/logos/logos-fiocruz-sus35.png`
  (FIOCRUZ + SUS 35 ANOS, sem o INCQS). O `text_login` fica `<hr>` + `<img alt=...>`.
- Marcador de idempotência do CSS: `Harpya-login-sus35-posicao` (abertura
  `/* Harpya-login-sus35-posicao` / fechamento `/* /Harpya-login-sus35-posicao */`),
  mesmo padrão CONCAT/SUBSTRING_INDEX dos scripts 006/010, aplicado só na entidade
  raiz (`WHERE id = 0`).

## Título da aba do navegador (script 015)

- O `<title>` da página é montado em `templates/layout/parts/head.html.twig`
  como `<title>{{ title }} - GLPI</title>` — o sufixo **`GLPI` é hardcoded no Twig**
  (não existe config em `glpi_configs` para isso no 10.0.28).
- `Html::nullHeader()`/`Html::includeHeader()` passam só `title` (ex.: "Autenticação"
  na tela de login); o sufixo vem fixo do template.
- Solução aplicada: `sed -i 's|<title>{{ title }} - GLPI</title>|<title>{{ title }} - ServiceDesk</title>|'`
  no template (idempotente). Afeta TODAS as páginas (sufixo global), não só o login.
- Cache: o `<title>` é montado pelo Twig, então limpar `files/_cache/templates`
  (ou `bin/console cache:clear`).
- ⚠️ O `004-upgrade_glpi.sh` extrai o pacote oficial por cima (reescreve o template),
  então a troca é **reaplicada dentro do 004** logo após a extração (junto do favicon).

## Tooltip do logo da tela de login (script 016)

- O logotipo da tela de login é o `<span class="glpi-logo mb-4" title="GLPI"></span>`
  em `templates/layout/page_card_notlogged.html.twig` — o **`title="GLPI"` é
  hardcoded no Twig** (tooltip exibido ao passar o mouse sobre o logo).
- O script 005 troca apenas a IMAGEM (via custom CSS `background` no `.glpi-logo`),
  mantendo o `title="GLPI"` original — por isso o tooltip ainda mostrava "GLPI".
- Solução aplicada: `sed -i 's|title="GLPI"|title="Serviço de apoio a usuários para suporte e resolução de problemas."|'`
  no template (idempotente; só existe 1 ocorrência de `title="GLPI"` em `templates/`).
- Cache: limpar `files/_cache/templates` (ou `bin/console cache:clear`).
- ⚠️ O `004-upgrade_glpi.sh` reescreve o template; a troca é **reaplicada dentro do 004**.

## Copyright do rodapé da tela de login (script 017)

- O texto do rodapé da tela de login é montado em PHP por
  `Html::getCopyrightMessage(false)` (core `src/Html.php`) e renderizado no
  `{% block footer_block %}` de `templates/pages/login.html.twig` via
  `{{ copyright_message|raw }}` — **não é config, vem do PHP core**.
- Regra de ouro: **não modificar o PHP core** — a solução é trocar o template
  Twig `templates/pages/login.html.twig` (o footer_block), não o `src/Html.php`.
- Solução aplicada: substituir `{{ copyright_message|raw }}` por
  `<span class="copyright">Copyright(C) 2022-2026 - Serviço de Gestão de Tecnologia da Informação do INCQS</span>`
  (idempotente; `{{ copyright_message|raw }}` só aparece 1 vez no template).
  ⚠️ Usar `#` como delimitador do sed (o padrão contém `|` do filtro Twig `raw`).
- Isso afeta SÓ o login (o `index.php` passa `copyright_message` sem versão).
  O rodapé autenticado (`getCopyrightMessage(true)`, com versão) não é alterado.
- Cache: limpar `files/_cache/templates` (ou `bin/console cache:clear`).
- ⚠️ O `004-upgrade_glpi.sh` reescreve o template; a troca é **reaplicada dentro do 004**.

## Oculta o título do card de login (script 018)

- O título "Faça login na sua conta" é o `<h2>` dentro de
  `<div class="card-header mb-4">` no `content_block` de `templates/pages/login.html.twig`
  (`{{ __('Login to your account') }}`).
- Como é apenas OCULTAR um elemento, usa **custom CSS** (regra de ouro), não patch de template:
  `.page-anonymous .card-header { display: none !important; }`
- Aplicado na **entidade raiz (id 0)** (`WHERE id = 0`) porque páginas anônimas
  usam o custom CSS da entidade raiz (mesmo padrão do 014).
- `.page-anonymous .card-header` só existe no login (o `password_form.html.twig`
  usa `<h2 class="card-title">`, então NÃO é afetado).
- Marcador de idempotência: `Harpya-ocultar-titulo-login` (mesmo CONCAT/SUBSTRING_INDEX
  dos scripts 006/010/014).
- Sobrevive ao upgrade automaticamente (CSS fica no BD `glpi_entities`; NÃO precisa
  reaplicar no `004`).

## Logo do menu por entidade (script 019)

- Customização de UI por entidade (Administração → Entidades → Customização de UI → Opções de UI):
  cada entidade tem o próprio `glpi_entities.custom_css_code` (o `customCss()` usa o CSS da entidade ATIVA).
- Logo do menu = `.sidebar .navbar-brand .glpi-logo` (mesmo seletor do 007). O 007 aplica o logo base
  (INCQS) em TODAS as entidades; o 019 adiciona um bloco específico em CRA (id 2), CiBio (id 7) e
  LABMET (nova entidade), **resolvidas por NOME** (`WHERE name = 'CRA'` / `'CiBio'` / `'LABMET'`).
- ⚠️ O bloco da entidade deve ser **APPENDADO** (CONCAT no fim), não prependido, para vir DEPOIS do
  bloco `Harpya-logo-menu` do 007 e assim sobrescrevê-lo (mesma especificidade → vence o último).
- Imagens (versões "menor", banners largos): `img/logo_incqs_menor_cra_1782px.png` (1782×782),
  `img/logo_incqs_menor_cibio_1782px.png` (1782×782) e `img/logo_incqs_menor_labmet_1782px.png`
  (1782×742) → `pics/logos/`. Caixa CSS `180×79` (CRA/CiBio) e `180×75` (LABMET), `background-size: contain`.
- A entidade LABMET é criada pelo **021.1** (checa existência antes do INSERT — `WHERE NOT EXISTS` com `MAX(id)+1` gera linha mesmo sem match e causa ERROR 1062; nível 3, `ancestors_cache='[0,1]'`, invalida `sons_cache` de `0`/`1`/`LABMET` e limpa `cache:clear` + `files/_cache/core`).
- As entidades **CiBio (`022.1`)**, **SGT (`023.1`)**, **SGTI (`024.1`)** e **ATPI (`025.1`)** seguem o mesmo padrão aprimorado: resolvem `FIOCRUZ > INCQS` por `completename`, criam ou atualizam comentário/caches de forma idempotente, invalidam `sons_cache` dos ancestrais (`0`, `1`) e limpam `cache:clear` + `files/_cache/core`.
- Marcadores de idempotência: `Harpya-logo-menu-cra`, `Harpya-logo-menu-labmet`, `Harpya-logo-menu-cibio`, `Harpya-logo-menu-sgt`, `Harpya-logo-menu-sgti` e `Harpya-logo-menu-atpi`.
- Estado recolhido (`body.navbar-collapsed`): por padrão usa `servicedesk_logo_menu_recolhido.png` (`60×39`); na **CiBio (`022.4`)** usa a própria imagem da CiBio em versão retina 3× (`logo_incqs_menor_cibio_recolhido.png`, `192×84` via `ffmpeg` Lanczos exibida em `64×28` com padding zero na `.navbar-brand`).

## Identidade visual própria por entidade (scripts 021.4 a 025.4)

Cada entidade filha de `FIOCRUZ > INCQS` possui script `.4` próprio (gravando `enable_custom_css = 1` + `custom_css_code` completo em `glpi_entities`, resolvido por `completename`), mantendo o padrão de cores pastéis, todas as regras de ocultação de menus (`010`), cards com fundo pastel + hover/foco destacado, URLs absolutas com `${GLPI_ROOT_DOC}` e limpeza de cache (`cache:clear` + `rm -rf files/_cache/core`):

| Script | Entidade | Logo (`img/`) | Box | Fundo / Menu | Texto | Primária / Enviar (hover) | Card → Hover/Foco | Cabeçalho seção |
|---|---|---|---|---|---|---|---|---|
| `006`+`019` | **CRA** | `logo_incqs_menor_cra_1782px.png` | `180×79` | `#f4ebd7` | `#76320d` | `#fec95c` (`#e5b553`) | `#fbf6ec` → `#f2e5c8` | `#ffe3a6` |
| `021.4` | **LABMET** | `logo_incqs_menor_labmet_1782px.png` | `180×75` | `#f7ecec` | `#742c38` | `#cc3121` (`#a92619`) | `#fcf7f7` → `#f1dada` | `#eed3d5` |
| `022.4` | **CiBio** | `logo_incqs_menor_cibio_1782px.png` (+ recolhido `192×84` → `64×28`) | `180×79` | `#ebf4f5` | `#182e53` | `#00858c` (`#006b71`) | `#f5fafa` → `#d9ecee` | `#cde6e8` |
| `023.4` | **SGT** | `logo_incqs_menor_sgt_violeta_1782px.png` | `180×79` | `#efeaf6` | `#3d2a63` | `#7a62a8` (`#654e92`) | `#f8f5fc` → `#e4dcf2` | `#ddd4ee` |
| `024.4` | **SGTI** | `logo_incqs_menor_sgti_verde_1782px.png` | `180×79` | `#edf5ef` | `#264e3a` | `#6ca078` (`#538760`) | `#f6fbf7` → `#dcece0` | `#d4e7d9` |
| `025.4` | **ATPI** | `logo_incqs_menor_atpi_rosa_1782px.png` | `180×79` | `#f7eef2` | `#7a284e` | `#d07c96` (`#7a284e`) | `#fcf7f9` → `#f1dce4` | `#eed3de` |

- No lote, a sequência modular por entidade segue o padrão: `.1` (entidade) → `.2` (categoria) → `.3` (formulários) → `.4` (identidade visual) — `021.1`–`021.4` (LABMET), `022.1`–`022.4` (CiBio), `023.1`–`023.4` (SGT), `024.1`–`024.4` (SGTI), `025.1`–`025.4` (ATPI).

## Favicon (script 008)

- Favicon servido via `/pics/favicon.ico` (`asset_path('/pics/favicon.ico')` no
  `head.html.twig`), resolvido para `GLPI_ROOT/pics/favicon.ico`.
- Favicon do Service Desk extraído da produção (`https://servicedesk.incqs.fiocruz.br/pics/favicon.ico`):
  é um **PNG 16×16 (544 bytes) servido como `.ico`** (o navegador detecta o conteúdo).
  Salvo em `img/favicon.ico` e copiado para `pics/favicon.ico` via
  `sudo install -m 644 -o www-data -g www-data` (idempotente por `cmp -s`; backup
  em `backups/favicon.ico.<ts>.orig`).
- Não precisa `cache:clear` (é arquivo estático); re-executar após upgrade do GLPI
  (o `004` preserva `pics/favicon.ico` só se for diferente do core via `cmp` + `cp`).

## Sincronização LDAP/AD (script 012)

- Diretório LDAP de produção: `glpi_authldaps` id=1 — name `DC-HQ-02.incqs.rj`,
  host `10.121.30.183`, port `389`, basedn `DC=incqs,DC=rj`,
  rootdn `si.sistemas@incqs.rj` (`use_bind=1`), `login_field=samaccountname`,
  `is_default=1`, `is_active=1`. A senha do bind fica em `rootdn_passwd`
  **criptografada pelo GLPI** (chave `glpicrypt.key`) — nunca gravar em claro.
- ⚠️ `sync_field` estava **vazio** na produção. Sem ele, o GLPI casa usuários
  só por `user_dn` e o `ldap:synchronize_users` **importa todo o AD em massa**
  (no projeto 10.0.18 criou ~1043 contas). Sempre fixar `sync_field=samaccountname`
  ANTES de sincronizar.
- CLI: `sudo -u www-data php bin/console ldap:synchronize_users -n --only-update-existing`
  (atualiza só existentes). `--only-create-new` importa só novos. SEM opções,
  importa todo o diretório. `-n` evita o prompt "Deseja continuar?".
- Usuário LDAP tem `authtype=3` e `password=''` (autenticação validada no AD,
  não localmente) — senha vazia é normal.
- Script 012 também: consolida duplicatas LDAP de usuários locais (mesmo `name`,
  id maior) e, por padrão, importa todos os novos usuários do AD
  (`--only-create-new`) + sincroniza existentes (`--only-update-existing`).
  A limpeza de bulk imports (`CLEAN_BULK_IMPORTS=1`, opt-in) remove usuários
  sem atividade (criação ≥ cutoff, sem login, sem referências em
  tickets/problems/changes/groups/documents).

## Idempotência dos blocos de custom CSS (scripts 005/006/007/009/010/014/018/019)

- **Todos** os scripts gravam blocos CSS delimitados por marcador de ABERTURA
  (`/* Harpya-<nome>`) e FECHAMENTO (`/* /Harpya-<nome> */`), removendo apenas o
  próprio bloco em reexecuções sem truncar blocos vizinhos.
- Remoção robusta sem regex: `CONCAT(SUBSTRING_INDEX(css, '/* Harpya-<nome>', 1),
  SUBSTRING_INDEX(css, '/* /Harpya-<nome> */', -1))`.
- `005` (`/* Harpya-login-logo` … `/* /Harpya-login-logo */`) e `007`
  (`/* Harpya-logo-menu -` … `/* /Harpya-logo-menu */`, com espaço-hífen para
  não colidir com `Harpya-logo-menu-cra/cibio/labmet/sgt/sgti/atpi`) possuem
  migração automática de blocos legados sem marcador de fechamento.

## Cores da identidade visual (script 006)

- Paleta da produção (extraída do `:root` do servicedesk.incqs.fiocruz.br):
  `--tblr-primary:#fec95c` (âmbar), `--tblr-secondary:#606f91`,
  `--tblr-body-bg:#f4ebd7`, `--tblr-body-color:#76320d` (marrom),
  `--tblr-card-bg:#ffffff`, `--tblr-dark:#1e293b`, `--tblr-info:#80abe4`,
  `--input-bg:#fdfdfd`, `--header-fg:#206bc4`.
- Menu/sidebar/topbar: fundo `#f4ebd7` (bege) e texto `#76320d`. Seletores do
  GLPI 10.0.28: `.sidebar` (aside) e `header.navbar` (layout vertical). Botões
  ghost/outline dentro deles em `#76320d`. Botão primário: texto `#1e293b`
  (contraste sobre o âmbar).
- Header sem borda/sombra: `header.navbar { box-shadow: none !important; }`
  remove a sombra `.shadow-sm` e a borda inferior `.navbar-light` (inset `0 -1px 0 0`).
- Sidebar com borda direita: `.sidebar > .container-fluid { border-right: 1px solid rgba(98, 105, 118, 0.24) !important; }`
  (mesmo tipo de borda do botão Enviar `button.btn`).
- Header com borda inferior: `header.navbar > .container-fluid { border-bottom: 1px solid rgba(98, 105, 118, 0.24) !important; }`
  (mesmo tipo de borda do botão Enviar).
- Cards do catálogo (Formcreator): `.plugin_formcreator_formTile { background-color: #fbf6ec !important; }`
  (tom bem mais claro que o corpo) e `.plugin_formcreator_formTile:hover { background-color: #f2e5c8 !important; }`
  (bege um pouco mais escuro, mantém o feedback). Sobrescreve o inline `style="background-color: #f3f6f4"`
  e o hover padrão `#EEEEEE`.
- Cabeçalho de seção do formulário (Formcreator): `#plugin_formcreator_form .card-header { background-color: #ffe3a6 !important; color: #1e293b !important; border: 1px solid rgba(98, 105, 118, 0.24) !important; }`
  (âmbar claro, texto escuro `#1e293b` e borda completa, mesmo tipo do botão Enviar).
- Corpo da seção do formulário (Formcreator): `#plugin_formcreator_form .card-body { border: 1px solid rgba(98, 105, 118, 0.24) !important; }`
  (borda completa, mesmo tipo do botão Enviar).
- Botão Enviar do formulário (Formcreator): `#plugin_formcreator_form button.btn { background-color: #fec95c !important; color: #1e293b !important; border-color: rgba(98, 105, 118, 0.24) !important; }` + foco `#plugin_formcreator_form button.btn:focus { outline: 0 !important; box-shadow: 0 0 0 0.25rem rgba(254, 201, 92, 0.25) !important; }` + hover `#plugin_formcreator_form button.btn:hover { color: #1e293b !important; background-color: #e5b553 !important; border-color: #fec95c !important; }`
  (mesma identidade do botão Entrar `btn-primary` — âmbar, texto escuro, borda cinza suave, anel de foco âmbar e hover escurecendo para `#e5b553`).
- Hover/focus dos botões ghost/outline da sidebar/header (ex. `.reduce-menu`
  "Recolher menu"): sobrescrever `background-color` para `rgba(118, 50, 13, 0.08)`
  (o padrão Tabler usa `--tblr-secondary` `#606f91`, que fica azulado).
- Aplicado via custom CSS da entidade em TODAS as entidades
  (`UPDATE glpi_entities ...` com marcador `Harpya-cores-identidade`), pois o
  `customCss()` usa o CSS da entidade ATIVA (não herda do root quando a entidade
  tem `enable_custom_css=1`). A herança só ocorre com `enable_custom_css=-2`.
- O `:root` do GLPI 10.0.28 usa as MESMAS variáveis Tabler da produção, então
  sobrescrever `--tblr-*` replica a paleta (`.btn-primary` `#fec95c` com texto
  `#1e293b`). O `--tblr-body-bg` agora é `#f4ebd7` (bege) — é o fundo do app
  autenticado, ou seja, o "quadro externo" ao redor dos cards do catálogo de
  formulários (Formcreator) e das demais páginas.
- Fundo da tela de login: `body.welcome-anonymous { background-color: #f4ebd7 !important; }`
  (mantido por clareza; com `--tblr-body-bg` bege o resultado já é o mesmo).

## Logo do menu (script 007)

- Elemento do logo (sidebar e header horizontal): `<a class="navbar-brand"><span class="glpi-logo"></span></a>`
  (`templates/layout/parts/page_header.html.twig`). Renderizado via `background` CSS.
- Seletor expandido: `.sidebar .navbar-brand .glpi-logo` (imagem
  `logo_incqs_service_desk_C_pequeno.png`, 891×505 → box 180×102, `background-size: contain`).
  Também `header.navbar .navbar-brand .glpi-logo` (layout horizontal).
- Seletor recolhido: `body.navbar-collapsed .sidebar .navbar-brand .glpi-logo`
  (imagem **`servicedesk_logo_menu_recolhido.png`**, retina 120×78 → box 60×39,
  `background-size: contain`; a sidebar recolhida tem 70px). Gerada com ffmpeg
  Lanczos a partir do logo completo (não escalar a 891px direto no navegador).
- ⚠️ URL da imagem: usar CAMINHO ABSOLUTO a partir da raiz do GLPI
  (`$GLPI_ROOT_DOC = /$(basename $GLPI_DIR)`, ex. `/servicedesk_prd/pics/logos/...`).
  URL relativa (`../pics/...`) QUEBRA em páginas de plugins (ex. Formcreator:
  `/plugins/formcreator/front/wizard.php` → `../` resolve para
  `/plugins/formcreator/pics/...`). Marcador: `Harpya-logo-menu`.

## Fluxo DevSecOps INCQS (Gitea, Branches e Pull Requests)

Baseado em `fluxo-gitea [Base de Conhecimento do DevSecOps do INCQS].pdf`:

- **Branches principais protegidas** (push direto proibido — `pre-receive hook declined`):
  - `main` → ambiente de **desenvolvimento** (`https://dv-servicedesk.incqs.fiocruz.br/`, deploy automático via `.gitea/workflows/develop.yml`)
  - `staging` → ambiente de **homologação**
  - `production` → ambiente de **produção**
- **Hierarquia obrigatória de promoções:** branch temporária → `main` → `staging` → `production`.
- **4 padrões obrigatórios de nomenclatura de branches temporárias:**
  - `start/*` — primeiro push do projeto (início da hospedagem do código-fonte)
  - `feature/*` — nova funcionalidade ou avanços/ajustes em projeto que já possui código na `main` (ex.: `feature/glpi-10028-entidades-ad`)
  - `bugfix/*` — acerto de bug
  - `hotfix/*` — acerto emergencial / aplicação urgente
- **Trigger de deploy (`.gitea/workflows/develop.yml`):** dispara somente em `push` na `main` (ou seja, após aprovação e merge do Pull Request). Fazer apenas `git push` na branch temporária **não** atualiza o container em desenvolvimento.
- **Padrão de Pull Request e Merge (Passo 5 do PDF):**
  - Direção: `Merge em: incqs/servicedesk:main` ← `Pull de: incqs/servicedesk:<branch>`.
  - Preencher título descritivo (sem prefixo `WIP:` quando pronto) e comentário detalhado; campos laterais (Revisores/Etiquetas/Marco/Projetos/Responsáveis) são opcionais/automáticos; **não** fazer upload de arquivos do código na área de anexos do comentário.
  - Aprovação pelo revisor/líder: aba **Arquivos Alterados** → **Revisão** → **Aprovar** → **Criar commit de merge**.
  - Padrão do commit de merge:
    - Título: `Merge aprovado: [título do pull request] de [branch de origem] para [branch de destino]`
    - Comentário: `Alterações foram aprovadas. Aplicando mudanças para o ambiente de [desenvolvimento (main) | homologação (staging) | produção (production)]`
    - Marcar **Excluir Branch** após o merge (*Princípio da vida curta de branches*).

## Publicação no Gitea e Banco de Desenvolvimento (scripts 090 e 091)

- **`090-clonar_atualizar_repo_gitea.sh`:**
  - Desfaz clone manual anterior e clona do zero `https://gitea.incqs.fiocruz.br/incqs/servicedesk.git` em `/home/urbano/dev/sources/php/glpi/servicedesk`.
  - ⚠️ Sempre executar `cd "$GITEA_BASE_DIR"` **antes** de `rm -rf "$REPO_DIR"` para evitar `fatal: Unable to read current working directory` caso o script seja disparado a partir da pasta do repositório.
  - Preserva integralmente os arquivos de infraestrutura/container do repositório: `.git/`, `.gitea/`, `Dockerfile`, `.dockerignore`, `docker-entrypoint.sh`, `nginx/`, `README.md` e `inc/based_config.php`.
  - **Nunca** copia `config/` (`config_db.php`, `glpicrypt.key`) nem `files/` (cache, sessões, logs, uploads) e verifica ausência de `.git` aninhados.
  - Sincroniza `templates/` (GLPI 10.0.28 + patches Twig de título/tooltip/copyright), `pics/` (favicon, `pics/fiocruz/`, logos das entidades) e `marketplace/` (`fields` `1.21.19`, `gappessentials` `2.3.0`, `mreporting` `1.8.7`) em commits lógicos separados, validando o prefixo da branch antes do push.
- **`091-atualizar_bd_desenvolvimento.sh`:**
  - Lê origem local de `000-config.sh` (`servicedesk_prd`) e destino remoto de `config-desenvolvimento.sh` (`dv-servicedesk` em `dv-db-lnx-v1.incqs.rj:3346`).
  - Gera backup preventivo compactado do destino em `backups/backup_dv-servicedesk_pre_<ts>.sql.gz` (ignorado no `.gitignore`) antes de sobrescrever.
  - **Compatibilidade MySQL 8.0 → 8.4 sem `SUPER`/`PROCESS`/`DROP DATABASE`:** usa `mysqldump --single-transaction --routines --triggers --no-tablespaces --default-character-set=utf8mb4 --set-gtid-purged=OFF --skip-add-drop-database --no-create-db --hex-blob`, remove cláusulas `DEFINER=...` via `sed` e limpa views/tabelas existentes via `information_schema.tables` com `SET FOREIGN_KEY_CHECKS = 0` antes de importar.
  - **Ajuste obrigatório de URLs no CSS das entidades e `glpi_configs`:** reescreve `/servicedesk_prd/pics/` → `/pics/`, padroniza `url("pics/...` / `src="pics/...` → `/pics/...` e limpa URLs legadas (`../../../pics/`, `https://hm-ajudaharpya-2.incqs.fiocruz.br/pics/` → `/pics/`), além de atualizar `url_base` e `url_base_api` via `DEV_URL_BASE` (`https://dv-servicedesk.incqs.fiocruz.br`).
  - **Limpeza de cache no container (`docker-entrypoint.sh`):** como `/mnt/media-files/cra2/files` é volume bind-mount persistente, o `docker-entrypoint.sh` limpa `$FILES_DIR/_cache/core`, `_cache/templates` e `_cache/translations` a cada inicialização do container (antes do `chown`/`chmod`) para evitar servir `custom_css_code` ou árvore de entidades em cache de versões anteriores do banco. Após deploy, basta refazer login (`Ctrl+F5`).
