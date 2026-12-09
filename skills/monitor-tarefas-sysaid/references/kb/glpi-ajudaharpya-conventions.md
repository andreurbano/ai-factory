# GLPI (ajuda_harpya) — Convenções detalhadas

Base consolidada do projeto de atualização GLPI 9.0.10 → 10.0.18
(Formcreator 2.13.10, Fields 1.21.21, MySQL 8.0.46, Apache 2.4.52, PHP 8.1.2).

## Perfis (glpi_profiles) — ids verificados no backup

- 1 = 'Usuário'
- 2 = 'Observer'
- 3 = 'Admin'
- 4 = 'Super Administrador'
- 5 = 'Hotliner'
- 6 = 'Technician'
- 7 = 'Supervisor'
- 8 = 'Read-Only'
- 9 = 'Gerente'
- 10 = 'Gestão Harpya' (ex-'Administrador'; renomeado pelo script 37)

Perfis atuais: 1=Usuário (helpdesk, is_default=1), 2=Observer, 3=Admin,
4=Super Administrador, 5=Hotliner, 6=Technician, 7=Supervisor, 8=Read-Only,
9=Gerente, 10=Gestão Harpya (central, ex-Administrador). `glpi_users.profiles_id` (perfil padrão)
só aponta para 1, 4, 10.

## Grupos (glpi_groups) — ids verificados no backup

- 4 = 'TI'
- Mantidos (26-excluiGruposExcetoLista.sh): 2=Projetos, 3=Grupo Técnico Assessor,
  4=TI, 5=Gestão Harpya, 35=ANVISA.

## Categorias (glpi_itilcategories)

- Pai "Usuário do Sistema" = id 32 (level 1). Filhos (level 2): 34=Acesso
  Internacional, 35=Permissões, 36=Treinamento, 37=Visita Técnica,
  42=Administrador local (renomeada de "Atualização Administrador Local"),
  44=Novo usuário.
- `completename` é campo computado = "pai > name". Campos auxiliares da árvore:
  `level` (pai+1), `ancestors_cache` (JSON, ex. `{"32":32}`), `sons_cache` do pai
  (JSON de {id:id}). Inserção direta deve setar level/ancestors_cache e atualizar
  `sons_cache` do pai (JSON_SET idempotente).
- Script `29-ajustaCategoriasUsuarios.sh` automatiza: renomear "Atualização
  Administrador Local"→"Administrador local" e criar "Novo usuário" (idempotente,
  resolve IDs por nome).

## Dashboards / configurações (glpi_configs)

- "Padrão para central" (Configurar/Geral → Dashboards) = `glpi_configs`
  (context='core', name='default_dashboard_central'); valor =
  `glpi_dashboards_dashboards.key`.
- Dashboard 'Atendimentos Harpya' tem key 'central' (id 1, users_id 201 = andre.urbano).
- `glpi_configs` tem UNIQUE KEY (context, name).
- Preferência POR USUÁRIO: `glpi_users.default_dashboard_central` (e `_assets`,
  `_helpdesk`, `_mini_ticket`), valor = key do dashboard; NULL = usa o padrão
  global. Script `21` define 'central' globalmente E nos usuários dos perfis
  "Administrador" e "Super Administrador" (UPDATE ... JOIN glpi_profiles_users).
- Visibilidade de dashboard PÚBLICA (`users_id=0`, ex.: 'Ativos'=assets,
  'Assistência'=assistance) é controlada pelo direito global `dashboard` READ
  (bit 1). Dashboard PRIVADA ('Atendimentos Harpya'=central, users_id=201) é
  liberada via `glpi_dashboards_rights` (itemtype Profile/Entity/User/Group).
  Script `33`: zera `dashboard` de todos os perfis exceto "Super Administrador"
  (id 4) para esconder 'Ativos'/'Assistência'.

## Campos importantes

- "Grupo padrão" do cadastro de usuário = `glpi_users.groups_id`.
- Vínculo usuário<->grupo = `glpi_groups_users` (users_id, groups_id, is_dynamic,
  is_manager, is_userdelegate) com chave única (users_id, groups_id).
- "Perfil padrão" do cadastro de usuário = `glpi_users.profiles_id`.
- Atribuição de perfis = `glpi_profiles_users` (users_id, profiles_id, entities_id,
  is_recursive, is_dynamic, is_default_profile).
- Perfil Super Admin sempre entities_id=0 e is_recursive=1.

## Convenções dos scripts

- Scripts numerados `NN-nome.sh` em ordem de execução.
- Cada script faz `source config.sh`, usa `log`, `erro`, `validar_variavel`,
  `mysql_exec`.
- Padrão idempotente: resolver IDs por NOME (não id fixo) e usar
  `INSERT ... SELECT ... WHERE NOT EXISTS`.

## Avatares de usuário (glpi_users.picture)

- Arquivo em `GLPI_PATH/files/_pictures/<sub>/<id>_<hex>.<ext>` +
  `<id>_<hex>_min.<ext>` (thumbnail). `sub` = 2 últimos hex do filename;
  filename = `uniqid(id . '_')`; ext = formato de origem (`jpg` para jfif/jpeg,
  `png`, `gif` ou `webp`).
- `glpi_users.picture` guarda o caminho relativo (`<sub>/<filename>.<ext>`);
  exibição via `front/document.send.php?file=_pictures/...`.
- Thumbnail usa `Toolbox::resizePicture` (max_size=500, GD, preserva alpha para
  png/gif/webp). Script `22-importaAvataresUsuarios.sh` replica o formato e
  mapeia, NA ORDEM: 1) `glpi_useremails.email` exato; 2) `glpi_users.name`
  (LOGIN) exato; 3) fallback `glpi_users.name` = parte local do e-mail (antes do
  '@'). Origem: `imagens/avatares/` com extensões `.jfif/.jpg/.jpeg/.png/.gif/.webp`.
- Obs.: `cesar.oliveira` tem e-mail com typo no BD (`cesar.olliveira@fiocruz.br`),
  por isso o fallback por nome foi necessário.

## Favicon (script 30)

- Favicon servido pela rota `/pics/favicon.ico`
  (`templates/layout/parts/head.html.twig` → `asset_path('/pics/favicon.ico')`),
  resolvido pelo `ProxyRouter` para `GLPI_ROOT/pics/favicon.ico`. DocumentRoot =
  `public/` (sem symlink `public/pics`).
- Origem do projeto: `imagens/avatares/favicon.ico` (3 ícones: 16/32/48). Script
  `30-trocaFavicon.sh` copia para `<GLPI_PATH>/pics/favicon.ico` via
  `sudo install -m 644 -o www-data -g www-data` (backup em
  `backups/favicon.ico.<ts>.orig`; idempotente por cmp). Não mexe em código core —
  só troca asset; re-executar após upgrade do GLPI.

## Direitos de perfil (glpi_profilerights)

- Perfis: 1=Usuário, 3=Admin, 10=Administrador (nomes customizados).
- Campo "E-mails" do formulário de usuário só aparece (com input) quando
  `UserEmail::showForUser()` calcula canedit=true. Para usuário NOVO (id 0) isso
  exige `Profile::canCreate()` (direito `profile` com bit CREATE=4). Script
  `32-habilitaCampoEmailsNoPerfilAdministrador.sh`:
  `INSERT ... ON DUPLICATE KEY UPDATE rights = rights | 4` no direito `profile` do
  perfil "Administrador" (id 10; foi de 3 para 7). Obs.: "Grupo Técnico Assessor"
  (id 11) tem os mesmos valores (profile=3).
- Aba "Histórico" do chamado = direito `logs` (rights=1 para leitura), controlada
  por `Log::canView()` (`Session::haveRight('logs', READ)`).
- Conceder: `INSERT INTO glpi_profilerights (profiles_id, name, rights) VALUES
  (1,'logs',1),(10,'logs',1) ON DUPLICATE KEY UPDATE rights=VALUES(rights);`
  (UNIQUE KEY `unicity` em profiles_id+name).
- A aba Histórico (e a navegação de abas do chamado) só existe na interface
  CENTRAL. Perfil com `interface='helpdesk'` não vê a aba, mesmo com direito `logs`.
- Decisão do usuário: perfil "Usuário" (id=1) PERMANECE em helpdesk
  (autoatendimento), SEM aba Histórico; perfil "Administrador" (id=10) fica em
  central COM direito `logs=1`.

## Plugin Fields (campos personalizados)

- Visibilidade por PERFIL é POR CONTAINER, não por campo:
  `glpi_plugin_fields_profiles` (profiles_id, plugin_fields_containers_id,
  right char(1)). right=4 (CREATE) padrão; right<1 esconde; right>1 permite editar.
- Container `type='dom'`: SÓ UM por itemtype (findContainer retorna o ÚLTIMO
  match) — não usar 2 containers dom para Ticket.
- Container `type='tab'`: vários por itemtype (viram abas) e
  `getEntries('tab')` filtra por perfil — usar container TAB para restringir
  campos a certos perfis.
- Mover campo entre containers (SQL): atualizar
  `glpi_plugin_fields_fields.plugin_fields_containers_id` + ranking; rodar
  `php bin/console plugin:fields:regenerate_files` (cria classe/tabela);
  `ALTER TABLE` nova tabela adicionando as colunas; migrar valores; remover
  colunas antigas; ajustar `glpi_plugin_fields_profiles`.
- Nome da tabela do container = plural do nome da classe (ex.: container
  "aprovacao" → tabela `glpi_plugin_fields_ticketaprovacaos`). Ver com
  `SHOW TABLES LIKE 'glpi_plugin_fields_ticket%'`.
- Campos de aprovação: `groups_id_aprovadorfield` (dropdown-Group) e
  `aprovadofield` (dropdown) estão NO container DOM "camposcomplementare" (id=1),
  tabela `glpi_plugin_fields_ticketcamposcomplementares`. NÃO movê-los para
  container TAB: o plugin customizado `aprovarchamado` (hook.php) consulta/atualiza
  essas colunas DIRETO nessa tabela — mover quebraria o plugin.
- Ocultação por perfil: usar o próprio plugin `aprovarchamado`, que já tem
  `front/readonlyfields.js.php` (verifica
  `$_SESSION['glpiactiveprofile']['name']` e injeta JS para ocultar). Ele NÃO vem
  registrado no `setup.php` — registrar via
  `$PLUGIN_HOOKS['add_javascript']['aprovarchamado'][] = 'front/readonlyfields.js.php';`.
  Perfis que veem os campos = lista `perfisAdmin` nesse arquivo; atual
  `["Super Administrador", "Gestão Harpya", "Grupo Técnico Assessor"]`. Script
  `23-ocultaCamposAprovacaoDoPerfilUsuario.sh` aplica tudo (idempotente; passo 2
  faz replace do bloco `perfisAdmin` por regex). ⚠️ Após reinstalar o plugin,
  `front/` fica `www-data` 755/644 (sem escrita para o grupo) — o script usa
  `sudo`, então executar como usuário com sudo.

## Botões da topbar (GLPI 10) — classes reais

- Template `templates/layout/parts/context_links.html.twig`:
  - "Adicionar" (Add) = `btn btn-icon btn-sm btn-secondary` (PREENCHIDO, NÃO é btn-primary!)
  - "Pesquisar" (Search) = `btn btn-outline-secondary`
  - "Listas" (saved searches) = `btn btn-outline-secondary`
  - Outros links de contexto = `btn-outline-secondary`
- Tabler (`css/lib/tabler/core/src/scss/ui/_buttons.scss`): filled `.btn-*` hover
  usa `color: var(--tblr-btn-color-text)`,
  `background: var(--tblr-btn-color-interactive)`,
  `border-color: var(--tblr-btn-color)`. Outline/ghost hover inverte (bg = color).

## Cores dos botões (Tabler) — variáveis por tipo

- Base `.btn`: `background-color: var(--tblr-btn-color)`,
  `color: var(--tblr-btn-color-text)`.
- Filled `.btn-secondary`: fundo = `--tblr-btn-color`; hover fundo =
  `--tblr-btn-color-interactive`, texto = `--tblr-btn-color-text`.
- `.btn-outline-secondary`: texto e borda = `--tblr-btn-color` (transparente no fundo).
- `.btn-ghost-secondary`: texto/ícone = `--tblr-btn-color`, borda transparente.
- Script `07` define globalmente
  `.btn-secondary, .btn-outline-secondary, .btn-ghost-secondary { --tblr-btn-color:#ffffff; ... }`
  → botões outline/ghost ficam com fonte/borda BRANCAS (invisíveis). Correção
  aplicada: bloco `Harpya-grid-search-buttons` redefine
  `.btn-outline-secondary, .btn-ghost-secondary { --tblr-btn-color:#005763; --tblr-btn-color-text:#ffffff; }`.
- Verde escuro da identidade = `#005763` (também usado nos ícones de navegação
  `.navigationheader`).
- Exceção TOPBAR: no menu superior teal (`<header class="navbar ...">`), os mesmos
  botões outline/ghost ficam BRANCOS (`header.navbar .btn-outline-secondary,
  header.navbar .btn-ghost-secondary { --tblr-btn-color:#ffffff; --tblr-btn-color-text:#000000; }`),
  bloco `Harpya-topbar-buttons-white`. O `<header>` (topbar) é distinto do
  `<aside class="navbar sidebar">` e da `<div class="navbar secondary-bar">`.

## Ocultação de botões da listagem de chamados (script 31)

- Topbar da listagem (Ticket) vem de `templates/layout/parts/context_links.html.twig`:
  cada link é `<li class="nav-item">` com `<a class="btn ...">` dentro de
  `<ul class="nav navbar-nav ... flex-row">`.
- "Kanban global" = context link `summary_kanban` → `<a title="Kanban global">`
  (pt_BR) com ícone `ti-layout-columns`.
- "Chamados aguardando sua aprovação" = link extra de
  `Ticket::getAdditionalMenuLinks()` (renderizado no `{% else %}` do template, SEM
  title no `<a>`; o título fica no
  `<i class="ti ti-eye-check" title="Chamados aguardando sua aprovação">`).
  CUIDADO: "Show all" também usa `ti-eye-check`, mas SEM title no `<i>` —
  selecionar pelo `i[title=...]`, não pela classe.
- Script `31`: CSS `:has()` no `custom_css_code` (marcador
  `Harpya-hide-ticket-list-buttons`), cobre pt_BR e en_US. Depois limpa cache
  (cache:clear + rm `files/_cache/*`).

## Regras de personalização (IMPORTANTE)

- NÃO modificar arquivos .php do CORE do GLPI (ex.: src/Entity.php, templates) —
  o usuário recusa essa solução porque dificulta o upgrade de versão do GLPI.
- **CACHE do custom CSS**: `Entity::getUsedConfig` usa `$GLPI_CACHE` (PSR-16) com
  chave `entity_<id>_config_custom_css_code`, persistida em `files/_cache/core/`.
  UPDATE SQL direto em `glpi_entities.custom_css_code` NÃO invalida esse cache.
  Forçar: apagar/renomear `files/_cache/core` (dá para renomear como usuário
  comum se estiver no grupo www-data e `_cache` for 775) ou
  `sudo -u www-data php bin/console cache:clear`. Sempre verificar com `curl`.
- Texto do copyright (tela de login) vem de `Html::getCopyrightMessage()` usando
  `GLPI_YEAR` (`inc/define.php`). Para mudar sem tocar no fonte: CSS `content` no
  `.welcome-anonymous .copyright::after` (bloco `Harpya-login-copyright-2026`).
- Preferir recursos NATIVOS: CSS customizado da Entidade (Entidade → Customização
  de UI → Opções de UI → "Ativar customização CSS" + `custom_css_code` em
  `glpi_entities`), e plugins próprios.
- Ex.: ocultar menu de Ações (⋮) = regra CSS em `glpi_entities.custom_css_code`:
  `#single-action, #single-ma-action-menu { display: none !important; }`.
- Como a personalização fica só no BD, o `91 --db` já leva para a homologação.

## Publicação dev -> homologação (scripts 90 e 91)

- `90-exportarParaHomologacao.sh` roda no DEV: gera pacote tar.gz
  (fontes/plugins + fontes/files/_pictures avatares + bd/dump.sql +
  aplicar-na-homologacao.sh). NÃO publica nada.
- `91-aplicarNaHomologacao.sh` roda no DEV: publica direto via SSH (plugins +
  avatares `files/_pictures`) + túnel MySQL. `--db` (ou `IMPORTAR_BD=true`) importa
  o banco (DESTRUTIVO). Padrão: só fontes.
- AVATARES: `files/_pictures` NÃO era transferido pelo 90/91 → corrigido nos dois
  scripts.
- Transferir `files/_pictures` via tar SÓ DE ARQUIVOS:
  `(cd files/_pictures && find . -type f | sort | tar -czf - -T -) | ssh ... "tar -C .../_pictures -xzf -"`
  — evita erro de chmod/utime em diretórios já existentes de propriedade do root.
  `tar -czf - .` falha (exit 2) ao tentar chmod/utime em dirs root.
- HOMOLOGAÇÃO: web server = `apache` (php-fpm pool www), SSH user = `andre.urbano`
  (grupo `desenvolvimento`), SEM sudo. ACL default em `files/_pictures` concede
  `user:apache:rwx` e `group:desenvolvimento:rwx` em arquivos novos. Avatar servido
  DIRETO via `https://hm-ajudaharpya-2.incqs.fiocruz.br/files/_pictures/<sub>/<arquivo>`.
- Credenciais da homologação em `config-homologacao.sh` (NÃO versionado): SSH
  host=hm-ajudaharpya-2.incqs.fiocruz.br porta=8932; MySQL host=hm-dblnx-d.incqs.rj
  (via túnel local 13306); DB=hm-ajudaharpya-2; GLPI_PATH remoto=/mnt/WWW/hm-ajudaharpya-2.
- A HOMOLOGAÇÃO RECEBE TRÁFEGO AO VIVO: importar o BD sobrescreve chamados/usuários
  criados lá. Sempre avisar antes.
- Usuário MySQL remoto `hm-ajudaharpya-2` tem grants completos no schema próprio;
  `mysqldump` remoto emite warning de PROCESS privilege (inofensivo).

## Perfis — criação e exclusão (scripts 24 e 25)

- `24-criaPerfis.sh`: cria perfis a partir de lista `PROFILES=("Nome|Fonte|Interface")`.
  Atual: 'Grupo Técnico Assessor' (central, fonte 'Gestão Harpya' id 10) e
  'ANVISA' (helpdesk, fonte 'Usuário' id 1; criado como id 12). Para cada perfil
  copia: forma do perfil (INSERT...SELECT de glpi_profiles), direitos
  (glpi_profilerights, UNIQUE KEY `unicity`(profiles_id,name) → ON DUPLICATE KEY
  UPDATE), Plugin Fields (glpi_plugin_fields_profiles, SEM unique key → WHERE NOT
  EXISTS), FormCreator (glpi_plugin_formcreator_forms_profiles, UNIQUE
  `unicity`(plugin_formcreator_forms_id,profiles_id) → INSERT IGNORE + UUID() novo).
- `25-excluiPerfisExcetoLista.sh`: mantém só Usuário, Super Administrador,
  Gestão Harpya, Grupo Técnico Assessor. Por perfil excluído, limpa:
  glpi_profiles_users, glpi_profilerights, glpi_knowbaseitems_profiles,
  glpi_profiles_reminders, glpi_profiles_rssfeeds, glpi_plugin_fields_profiles,
  glpi_plugin_formcreator_forms_profiles, glpi_notificationtargets (type=2=PROFILE_TYPE),
  glpi_dashboards_rights (itemtype='Profile'), glpi_logs (itemtype='Profile'),
  glpi_profiles.
- GLPI `Profile::cleanDBonPurge` SÓ limpa core (knowbase/profiles_reminders/
  rssfeeds/profiles_users/profilerights) + regras — NÃO limpa
  plugin_fields_profiles, formcreator_forms_profiles, notificationtargets,
  dashboards_rights, logs. Os 2 últimos precisam de itemtype='Profile'
  (polimórfico), não coluna profiles_id.
- `glpi_notificationtargets.type`: 1=USER, 2=PROFILE, 3=GROUP. Instância tem 1
  alvo PROFILE (notification "New Ticket" → perfil 3 Admin).
- `glpi_displaypreferences` itemtype='Profile' NÃO é referência a perfil — é
  config global da LISTA de perfis (users_id=0); não limpar.
- Usuários demo 'tech' (perfil Technician) e 'normal' (Observer) também têm
  'Usuário' → perdem só o perfil extra ao excluir.

## Perfil 'Grupo Técnico Assessor' — vínculo com o grupo (script 34)

- Perfil 'Grupo Técnico Assessor' = id 11 (central, `is_default`=0); grupo
  homônimo = id 3.
- `34-incluiUsuariosGrupoTecnicoAssessor.sh`: inclui TODOS os usuários do grupo 3
  no perfil 11 (`glpi_groups_users` → `glpi_profiles_users`) com entities_id=0,
  is_recursive=1, is_dynamic=0 e is_default_profile=0 (NÃO vira perfil padrão —
  o usuário mantém "Usuário" e alterna pelo seletor de perfil).
- Usuários vinculados (5): adriana.santana (121), celia.romao (137),
  claudia.conceicao (120), eduardo.leal (119), jarbas.emilio (164).
- Para tornar o perfil padrão: mudar `IS_DEFAULT_PROFILE=1` no script 34 (e, se
  quiser, zerar o is_default_profile do perfil "Usuário" desses usuários).
- Perfis são lidos do BD no login (não dependem de cache de arquivo). A limpeza
  de cache do script usa `sudo -n` (falha rápido sem senha); se necessário,
  executar `sudo -u www-data php bin/console cache:clear`.

## Perfil padrão + ocultação de menus (scripts 35 e 36)

### Script 35 — perfil padrão
- Campo "Perfil padrão" do cadastro = `glpi_users.profiles_id` (padrão dos scripts 18/19).
- `35-definePerfilPadraoGrupoTecnicoAssessor.sh`: define `glpi_users.profiles_id=11`
  para todos que têm o perfil 11 atribuído (set-based, `JOIN glpi_profiles_users`)
  E sincroniza `glpi_profiles_users.is_default_profile` (zera todos os perfis do
  usuário; marca 1 no perfil 11, entidade raiz) — padrão do
  `19-configuraPerfilPadraoSuperAdmin.sh`. O GLPI resolve o perfil padrão do login
  por `is_default_profile` (não basta `glpi_users.profiles_id`).

### Script 36 — ocultar menus (Administração/Configurar)
- Menu principal (central) é renderizado por `templates/layout/parts/menu.html.twig`
  como `<li class="nav-item dropdown" title="<título>">`, em AMBOS os layouts
  (vertical e horizontal incluem o mesmo template via `page_header.html.twig`).
- Títulos pt_BR (conferidos em `locales/pt_BR.po`): "Administração" (`Administration`)
  e "Configurar" (`Setup`). O setor `config` (Setup) é o último menu.
- `36-ocultaMenusAdministracaoConfigurarPerfilTecnicoAssessor.sh`: cria
  `plugins/hideemptyfields/front/hidemenu.js.php` (JS-PHP que lê
  `$_SESSION['glpiactiveprofile']['name']`; se === "Grupo Técnico Assessor",
  esconde `li.nav-item[title="Administração"]` e `li.nav-item[title="Configurar"]`)
  e registra no `setup.php` via `add_javascript` (marcador
  `HARPYA-OCULTA-MENU-ADMIN-CONFIG`). Re-executar após reinstalar o plugin.
- Ocultação é VISUAL (cliente); NÃO revoga os direitos (perfil herdou de
  "Administrador"). Para bloquear acesso real, remover direitos no perfil.

### Ambiente — escrita no plugin sem sudo
- `urbano` pertence ao grupo `www-data` (e ao grupo `sudo`, mas `sudo` exige senha;
  `sudo -n` falha). Logo, é possível escrever DIRETO em `plugins/` e `files/`
  (grupo www-data), sem sudo; nos scripts, manter fallback `sudo`/`sudo -n` para
  cache e robustez.

## Renomeação do perfil 'Administrador' (script 37)

- `37-renomeiaPerfilAdministradorParaGestaoHarpya.sh`: renomeia
  `glpi_profiles.name` de 'Administrador' (id 10, central) para 'Gestão Harpya'.
  Só o campo `name` muda — as demais tabelas referenciam por id. Idempotente e
  valida que não existe outro perfil 'Gestão Harpya'.
- ⚠️ COLISÃO DE NOME: existe um GRUPO 'Gestão Harpya' (glpi_groups id 5). Perfil
  e grupo passam a ter o mesmo nome (sem conflito técnico, mas cuidado em
  queries/seletores por nome).
- Dependentes atualizados no MESMO commit (referenciam 'Administrador' por nome):
  `17`, `18`, `21`, `24`, `25` (KEEP_PROFILES — crítico: sem isso o 25 apagaria
  o perfil), `32`, `05` (SET name) e `07` (WHERE name='Administrador').
- `aprovarchamado/front/readonlyfields.js.php` (servidor + raiz
  `files_aprovarchamado_readonlyfields.js.php` + script 23): lista `perfisAdmin`
  atualizada de "Administrador" para "Gestão Harpya" (senão os campos de
  aprovação somem para esses usuários).
- OBS: o arquivo raiz `files_aprovarchamado_readonlyfields.js.php` ainda contém
  "Admin" na lista (item antigo, não relacionado ao rename). O plugin no
  workspace usa `perfisReadonly` (lista de perfis readonly), divergente da
  versão do servidor (`perfisAdmin`).

## Grupo padrão do usuário (script 38)

- `38-defineGrupoPadraoGrupoTecnicoAssessor.sh`: define `glpi_users.groups_id=3`
  (grupo padrão 'Grupo Técnico Assessor') para TODOS os usuários com
  `glpi_users.profiles_id=11` (perfil padrão homônimo). Também garante o vínculo
  em `glpi_groups_users` (idempotente). 5 usuários afetados (os mesmos do 34/35/36).

## Perfil padrão Super Administrador (script 39)

- `39-definePerfilPadraoSuperAdminSupportharpya.sh`: define `glpi_users.profiles_id=4`
  para o usuário `supportharpya` (id 2), com o padrão completo do script 19
  (garante atribuição + sincroniza `is_default_profile` + seta `profiles_id`).
- ⚠️ `supportharpya` tinha 2 linhas duplicadas de perfil 4 em `glpi_profiles_users`
  (pré-existente); ambas ficam com `is_default_profile=1`. Resolvido pelo script 40.

## Deduplicação de perfis (script 40)
- `glpi_profiles_users` NÃO tem chave única em `(users_id, profiles_id, entities_id)`
  — só índices individuais (users_id, profiles_id, entities_id, is_recursive,
  is_dynamic). Por isso duplicatas são possíveis (ex.: re-atribuição manual).
- `40-deduplicaPerfisDuplicadosUsuarios.sh`: para cada grupo
  `(users_id, profiles_id, entities_id)` com `COUNT(*) > 1` e `is_dynamic = 0`,
  consolida as flags na linha de MENOR id (`is_recursive`/`is_dynamic`/
  `is_default_profile` = MAX do grupo) e APAGA as demais. Idempotente; escopo
  `is_dynamic = 0` (não toca atribuições dinâmicas de LDAP/grupo).
- Executado em produção: removeu 2 duplicatas — `supportharpya` (2x perfil 4,
  manteve id 2, apagou id 276) e `post-only` (2x perfil 1, consolidou
  `is_default_profile=1`, manteve id 3, apagou id 7). Resultado final confere
  com `glpi_users.profiles_id` (supportharpya=4, post-only=1).

## Campos de aprovação — perfil 'Grupo Técnico Assessor' (script 41)
- Regra nova: perfil `Grupo Técnico Assessor` VÊ os campos Aprovador/Aprovado,
  mas o "Aprovador" fica DESABILITADO (não altera) e o "Aprovado" fica HABILITADO
  (altera). `Super Administrador` e `Gestão Harpya` continuam editando os dois;
  demais perfis continuam sem ver.
- `41-configuraCamposAprovacaoPerfilTecnicoAssessor.sh` implementa em 2 camadas:
  1. JS (`aprovarchamado/front/readonlyfields.js.php`): whitelist `perfisAdmin`
     (quem VÊ) + `perfisAprovadorReadonly = ["Grupo Técnico Assessor"]` (para
     esse perfil, `[name="groups_id_aprovadorfield"]` recebe disabled/readonly;
     o `[name="plugin_fields_aprovadofielddropdowns_id"]` fica livre).
  2. Server-side (`hook.php` + `setup.php`, marcador `HARPYA-APROVADOR-READONLY-GTA`):
     registra `pre_item_update` que roda ANTES do Plugin Fields salvar (ordem
     alfabética 'aprovarchamado' < 'fields'), lê o valor ORIGINAL do Aprovador no
     banco e sobrescreve `$item->input['groups_id_aprovadorfield']` — bloqueio
     real mesmo se o campo for reativado via DevTools. O "Aprovado" passa intocado.
- ⚠️ Colunas reais do container: `groups_id_aprovadorfield` (Aprovador) e
  `plugin_fields_aprovadofielddropdowns_id` (Aprovado). A ordem dos hooks
  `pre_item_update` entre plugins segue a ordem alfabética do nome do plugin
  (aprovarchamado < fields) — o bloqueio depende disso.
- Exige sudo (arquivos do plugin são `www-data:www-data`); re-executar após
  reinstalar o plugin.

## Campos de aprovação — perfil 'Usuário' (script 42)
- Regra: perfil `Usuário` vê Aprovador/Aprovado SOMENTE se PREENCHIDOS; quando
  visíveis, ambos ficam DESABILITADOS (somente leitura). Vazio ("0"/"") → oculto.
- `42-configuraCamposAprovacaoPerfilUsuario.sh` implementa no MESMO JS
  (`readonlyfields.js.php`) via lista `perfisSomenteLeitura = ["Usuário"]` e
  `aplicarSomenteLeituraCondicional()` (por campo: se `campoPreenchido(el)`
  mostra+`desabilitarElemento`; senão `ocultarElemento`). SELECT desabilitado não
  é enviado no submit → o valor original é preservado (Plugin Fields só atualiza
  chaves presentes). Sem camada server-side (desnecessária nesse caso).
- ⚠️ FONTE ÚNICA do JS: os scripts 41 e 42 agora leem o JS canônico de
  `files_aprovarchamado_readonlyfields.js.php` (raiz do repo) — `cat "$WS_ROOT_JS"
  > "$TMP_JS"`. O arquivo contém o comportamento CONSOLIDADO (admin + GTA +
  Usuário). Re-executar o 41 NÃO desfaz o 42. Ao reinstalar o plugin, executar
  23 (registro do JS), 41 (hook server-side do GTA) e 42 (JS consolidado).
- Comportamento consolidado final do JS: `perfisAdmin` (vê e edita) =
  Super Administrador + Gestão Harpya + Grupo Técnico Assessor;
  `perfisAprovadorReadonly` (Aprovador bloqueado) = Grupo Técnico Assessor;
  `perfisSomenteLeitura` (só se preenchido + desabilitado) = Usuário; demais
  perfis = oculto.

## Grupos — exclusão (script 26)

- `26-excluiGruposExcetoLista.sh` limpa por grupo: glpi_changes_groups,
  glpi_groups_knowbaseitems, glpi_groups_problems, glpi_groups_reminders,
  glpi_groups_rssfeeds, glpi_groups_tickets, glpi_groups_users,
  glpi_projectteams/projecttaskteams (itemtype='Group'),
  glpi_plugin_formcreator_forms_groups, glpi_notificationtargets (type=3=GROUP_TYPE),
  UPDATE glpi_users.groups_id=0, glpi_logs (itemtype='Group'), glpi_groups. E zera
  defensivamente groups_id/groups_id_tech nas tabelas de itens (dinâmico via
  information_schema).
- GLPI `Group::cleanDBonPurge` SÓ limpa join tables + projectteams/projecttaskteams
  + regras (_groups_id%). NÃO limpa glpi_users.groups_id, assets
  groups_id/groups_id_tech, formcreator_forms_groups, notificationtargets, logs.
- `glpi_notificationtargets.type`: 1=USER, 2=PROFILE, 3=GROUP.
  `glpi_displaypreferences` itemtype='Group' (users_id=0) é config global da
  lista — NÃO limpar.
- `glpi_plugin_fields_ticketcamposcomplementares.groups_id_aprovadorfield` =
  dropdown-Group (campo 'Aprovador'); valores atuais só apontam para grupos
  MANTIDOS (3 e 5).

## FormCreator — ocultar/auto-preencher questão (script 27)

- Hook nativo do FormCreator para DEFAULT de questão:
  `Plugin::doHookFunction('formcreator_question_default_value', ['value'=>.., 'question'=>..])`,
  chamado em `abstractfield::show()`. Registrar:
  `$PLUGIN_HOOKS['formcreator_question_default_value']['meuplugin'] = 'funcao';`
  (função em hook.php; recebe e devolve $params, alterando `$params['value']`).
- Questão "Localização" = `glpi_plugin_formcreator_questions` com
  `fieldtype='dropdown'` e `itemtype='Location'` (12 questões, ids
  3,17,31,45,59,73,87,101,109,118,126,134). Identificar por itemtype evita acento.
- DOM do formulário (userform): cada questão é
  `<div data-itemtype="PluginFormcreatorQuestion" data-id="<qid>"><div class="grid-stack-item-content form-group mb-3" id="form-group-field-<qid>">...`.
  Para ocultar via JS:
  `document.querySelector('[data-itemtype="PluginFormcreatorQuestion"][data-id="'+qid+'"]')`
  → display none. Input tem `name="formcreator_field_<qid>"`,
  label `for="formcreator_field_<qid>"`.
- `27-ocultaLocalizacaoEAlimentaDoUsuario.sh`: no plugin `hideemptyfields`, cria
  `front/location.js.php` (JS-PHP, oculta só se usuário tem locations_id) + função
  `plugin_hideemptyfields_location_default_value` em hook.php + registra hook/JS no
  setup.php (marcador HARPYA-LOCALIZACAO-AUTOFILL). Re-executar após reinstalar.
- Usuários ativos sem localização (locations_id=0): 10. Campo permanece visível
  para seleção manual (não quebrar required).
- JS-PHP serve via URL `/plugins/hideemptyfields/front/location.js.php` (HTTP 200
  application/javascript; usa `include('../../../inc/includes.php')` como o
  aprovarchamado/readonlyfields.js.php).
