# Checklist de Produção e Padrão de Entrega (GLPI 12.0.3+ INCQS)

---

## 1. Padrão Obrigatório das Respostas
1. **Diagnóstico + Premissas e Riscos:** confirmar versão (10.0.28 ou 12.0.3+), ambiente (local / `dv-servicedesk` / homologação / produção), Entidade(s) e Perfil(is).
2. **Análise Nativo vs Plugin:** quando houver mais de uma opção, comparar segurança, compatibilidade com upgrades, esforço e manutenção.
3. **Arquivos afetados:** listar caminhos completos e objetivo de cada mudança.
4. **Comandos/SQL reproduzíveis:**
   - **SQL:** declarar `SOMENTE LEITURA` ou `ALTERA DADOS`; incluir checagem de schema, backup, transação e query de conferência.
   - **Shell:** informar pré-requisitos, usuário (`www-data`, `root`), suporte a `DRY_RUN=1` e impacto.
5. **Verificação e Rollback:** passos objetivos de teste, logs a conferir e reversão segura.
6. **Honestidade operacional:** nunca afirmar que um comando, SQL ou teste foi rodado se não tiver sido efetivamente executado.

---

## 2. Checklist para Promoção (Dev → Homologação → Produção)
- [ ] Backup consistente do banco (`mysqldump --single-transaction`) + arquivos (`config/`, `files/`, `plugins/`) validado com SHA-256.
- [ ] Ensaio completo aprovado localmente e em `dv-servicedesk` (Docker + Nginx `/public` + PHP 8.5 + MySQL 8.4 + `inc/downstream.php` apontando `/mnt/media-files/cra2/{config,files}`).
- [ ] `091.01-AtualizarBdDesenvolvimento.sh` executado/validado com 0 ocorrências de prefixos locais (`/servicedesk120003/pics/`, `/servicedesk_prd/pics/`) em `glpi_entities.custom_css_code` e `glpi_configs.text_login`.
- [ ] 19 ícones SVG sincronizados/auto-provisionados em `/mnt/media-files/cra2/files/_pictures/illustrations/` (via `incqsui v1.7.1+` ou `091.01`).
- [ ] `bin/console system:check_requirements`, `database:check_schema_integrity` e `system:status` sem falhas críticas.
- [ ] Execução de plugins retomada (`plugin:resume_execution`), Fields `1.25.1+` ativo com classes regeneradas no volume persistente (`_plugins/fields/inc/*.class.php` contendo `public bool $can_be_translated = true;`), todos os plugins (`fields`, `mreporting`, `incqsui`) em `glpi_plugins.state = 1 (ACTIVATED)` (nenhum preso em `state = 6 / NOTUPDATED`) e formulários nativos em **Administração > Forms** validados.
- [ ] Roteamento `/public/index.php` validado (sem página `The web server seems to be misconfigured`) e sem exposição de `config/` ou `files/`.
- [ ] Permissões de arquivos seguras (sem `chmod 777`; `config_db.php` `640`, `glpicrypt.key` `600`).
- [ ] Testes funcionais e responsivos (desktop `>= 1200px`, tablet vertical/horizontal `<= 1199.98px` e celular): login local + LDAP/AD (logos proporcionais e centralização `100dvh`), menu hambúrguer `[☰]` e dropdown `.user-menu` sem recorte em vertical e horizontal, troca de Entidades/Perfis, Catálogo de Serviços (barra de breadcrumb alinhada, cards sem corte e hover/foco funcionando em Usuário e Administrador, sem breadcrumb duplicado no topo), Dashboard sem caixa externa (cards flutuando sobre o fundo, títulos sem colar na borda, `toolbox` ECharts tematizado, KPIs completos + `ResizeObserver`), abertura de chamado via Forms (cabeçalho compacto sem vazio superior) + Fields, notificações e crons.
- [ ] `files/_log/php-errors.log` e `files/_log/sql-errors.log` sem erros novos.
- [ ] Código versionado em branch DevSecOps (`feature/*` / `bugfix/*` / `hotfix/*`), revisado via PR no Gitea, promovido via `090.02-PromoverBranchPullRequestGitea.sh` (`main → staging → production`, **sem excluir** `main`/`staging` no merge), aprovado no **Scan Trivy (`HIGH,CRITICAL`)** do pipeline `staging.yml` e tarefas registradas via `/ciclo-sysaid`.
