# Fábrica de IA (`ai-factory`) — Skills, Prompts e Base de Conhecimento

Repositório central (*Prompt-as-Code*) para versionar, validar e compartilhar **Skills**, **Prompts (Slash Commands)** e **Base de Conhecimento** entre ambientes locais (**Google Antigravity 2.0**, **VS Code**, **GitHub Copilot** e **WSL/Linux**).

---

## 1. Arquitetura do Repositório

```text
ai-factory/
├── assets/
│   ├── glpi-avatars/               # Avatares institucionais (ex.: Super Administrador servicedesk)
│   └── glpi-icons/                 # Banco de ícones SVG (100×100) organizados por tema/entidade INCQS
│       ├── atendimento-formularios/
│       ├── gestao-projetos/
│       ├── institucional-pessoas/
│       ├── laboratorio-saude/
│       ├── manutencao-operacoes/
│       └── tecnologia-informacao/
├── knowledge-base/                 # Fonte única da verdade (regras, padrões, convenções)
│   ├── devsecops-incqs-gitea.md
│   ├── fiocruz-estrutura-organizacional.md
│   ├── glpi-12-servicedesk-conventions.md
│   ├── glpi-ajudaharpya-conventions.md
│   ├── glpi-banco-icones-imagens.md
│   ├── glpi-regras-negocio-catalogo.md
│   ├── glpi-servicedesk-conventions.md
│   ├── padroes-ambiente-e-scripts.md
│   └── sysaid-fluxo-atendimento.md
├── prompts/                        # Slash Commands (/<nome>) prontos para uso no chat
│   ├── atualizar-sysaid.md         # /atualizar-sysaid
│   ├── auditar-plugin-glpi.md      # /auditar-plugin-glpi
│   ├── ciclo-sysaid.md             # /ciclo-sysaid
│   ├── code-review.md              # /code-review
│   ├── gerar-commit.md             # /gerar-commit
│   ├── lancar-tarefas.md           # /lancar-tarefas
│   ├── nova-regra-plugin-glpi.md   # /nova-regra-plugin-glpi
│   ├── novo-icone-glpi.md          # /novo-icone-glpi
│   ├── novo-plugin-glpi.md         # /novo-plugin-glpi
│   └── novo-script-glpi.md         # /novo-script-glpi
├── skills/                         # Skills especializadas (acionadas automaticamente)
│   ├── _template/                  # Molde oficial para novas skills
│   ├── fabrica-ia/                 # Meta-Skill arquiteta desta fábrica
│   ├── glpi-10-018/                # Skill legado GLPI 10.0.18 (Ajuda Harpya) e 10.0.28 (ServiceDesk)
│   ├── glpi-12-operacao-migracao/  # Skill administração, manutenção e migração GLPI 10.0.28 -> 12.0.3+
│   ├── glpi-plugin-regras-negocio/ # Skill desenvolvimento de plugins PHP 8.3+ e cadastros de regras GLPI 12+
│   └── monitor-tarefas-sysaid/     # Skill automação Git → MonitorDeTarefas → Teams/SYSAID
├── .github/workflows/              # Validação CI para GitHub Actions
├── .gitea/workflows/               # Validação CI para Gitea Actions (INCQS)
├── setup.sh                        # Sincroniza KB, vincula skills/prompts e valida
├── sync-kb.sh                      # Copia knowledge-base/ -> skills/*/references/kb/
├── new-skill.sh                    # Gera nova skill padronizada em kebab-case
├── new-prompt.sh                   # Gera novo prompt (/<nome>) padronizado
└── validate.sh                     # Validador de estrutura, YAML, Bash, KB e segurança
```

### Como o `setup.sh` integra ao seu ambiente
- **Skills (`skills/*`):** cria symlinks em `~/.agents/skills/` (VS Code / Copilot / cross-agent) e em `~/.gemini/config/skills/` (Antigravity 2.0). Se já houver uma pasta real com o mesmo nome, faz backup seguro em `~/.agents/.backups/` antes de vincular.
- **Prompts (`prompts/*.md`):** publica cada prompt como skill nativa em `~/.gemini/config/skills/<nome>/SKILL.md` (ativando `/<nome>` no **Antigravity 2.0**) e também cria symlink em `~/.gemini/antigravity/global_workflows/<nome>.md` para compatibilidade legada.
- **Base de Conhecimento (`knowledge-base/*.md`):** distribuída automaticamente para `skills/*/references/kb/` via `./sync-kb.sh`.

---

## 2. Instalação Rápida (Onboarding da Equipe)

No Linux ou WSL:

```bash
git clone <URL_DO_REPOSITORIO> ~/ai-factory
cd ~/ai-factory
./setup.sh
```

> **Atualizações futuras:** sempre que alguém da equipe atualizar a fábrica, basta rodar:
> ```bash
> cd ~/ai-factory && git pull && ./setup.sh
> ```

---

## 3. Como Usar no Dia a Dia

### A. Prompts rápidos (Slash Commands)
No chat do Antigravity, digite `/` para ver e acionar os comandos instalados:
- `/atualizar-sysaid` — Sincroniza chamados do SYSAID com `MonitorDeTarefas` (troca `999xxx` pelos IDs oficiais e preenche datas/status), lança Atividades no SYSAID e redige/preenche a aba Solução.
- `/auditar-plugin-glpi` — Auditoria técnica e de segurança especializada em plugins GLPI 12.0.3+ (PHP 8.3+, anti-IDOR, anti-SQLi, `ProfileRight`, migrations e portabilidade `/public`).
- `/ciclo-sysaid` — Ciclo autônomo completo pós-commit: lança em `MonitorDeTarefas`, posta no Teams, aguarda via timer (`schedule`) a abertura no SYSAID, sincroniza IDs/datas, lança Atividades e preenche a Solução.
- `/code-review` — Revisão técnica rigorosa (segurança, idempotência, performance, clean code).
- `/gerar-commit` — Inspeciona `git status`/`git diff`, checa vazamento de segredos e gera commit padronizado em PT-BR.
- `/lancar-tarefas` — Lança Tarefas e Atividades em `MonitorDeTarefas` a partir dos commits Git e monta o rascunho da postagem no Microsoft Teams.
- `/nova-regra-plugin-glpi` — Modela e implementa um novo cadastro CRUD de regra de negócio customizada (`CommonDBTM` + `Migration` + Twig + Hook/Serviço) em um plugin GLPI 12.0.3+.
- `/novo-icone-glpi` — Gera ou reutiliza ícones SVG padronizados por tema e paleta INCQS (`assets/glpi-icons/`) e os aplica nativamente no Catálogo de Serviços do GLPI 12.
- `/novo-plugin-glpi` — Gera o scaffold completo de um novo plugin PHP 8.3+ (PSR-4, `ProfileRight`, configuração por Entidade, Twig) para GLPI 12.0.3+.
- `/novo-script-glpi` — Cria um novo script numerado e idempotente para GLPI `10.0.28` ou `12.0.3+` seguindo as Regras de Ouro do INCQS.

### B. Skills automáticas
As skills ativas são carregadas automaticamente conforme o contexto da conversa:
- **`glpi-10-018`** — Legado GLPI `10.0.18` (`ajuda_harpya`) e `10.0.28` (`glpi_servicedesk_100005to100028`): scripts, entidades, Formcreator 2.x, Fields, CSS customizado, LDAP e publicação `090`/`091`.
- **`glpi-12-operacao-migracao`** — Administração, manutenção, infraestrutura e migração GLPI `10.0.28 → 12.0.3+` (`glpi_servicedesk_100028to120003`): PHP 8.3+, Apache/Nginx `/public`, Forms nativo, Fields 1.25+, CSS por Entidade e DevSecOps INCQS.
- **`glpi-plugin-regras-negocio`** — Desenvolvimento, manutenção e auditoria de plugins PHP 8.3+ próprios para GLPI `12.0.3+` com cadastros CRUD (`CommonDBTM`) e motor de regras de negócio customizadas por Entidade.
- **`monitor-tarefas-sysaid`** — Automação ponta a ponta de commits Git → planilha `MonitorDeTarefas` (Google Sheets) → postagem no Microsoft Teams e fechamento pós-SYSAID.
- **`fabrica-ia`** — Meta-Skill que ajuda você a criar, refatorar ou organizar novas skills, prompts e documentos da Base de Conhecimento dentro deste repositório.

Exemplo de uso da Meta-Skill no chat:
> *"Usando a skill `fabrica-ia`, crie uma nova skill para revisão de Dockerfiles seguindo nossos padrões."*

---

## 4. Como Contribuir (Fluxo GitHub / Gitea)

### Criar uma nova Skill
```bash
./new-skill.sh nome-da-skill "Descrição clara de quando o agente deve acionar esta skill."
# Edite skills/nome-da-skill/SKILL.md
./setup.sh
```

### Criar um novo Prompt (`/<comando>`)
```bash
./new-prompt.sh meu-comando "Descrição objetiva do comando."
# Edite prompts/meu-comando.md
./validate.sh
```

### Atualizar a Base de Conhecimento
1. Edite ou crie o arquivo `.md` (em `kebab-case`) dentro de `knowledge-base/`.
2. Execute `./sync-kb.sh` (ou `./setup.sh`) para propagar para todas as skills.
3. Execute `./validate.sh` para garantir que todas as regras passaram.
4. Abra uma branch, faça commit e abra um Pull Request no GitHub ou Gitea (o CI executará `bash ./validate.sh` automaticamente).

---

## 5. Regras de Ouro do Repositório
1. **Nomenclatura:** sempre `kebab-case` para pastas de skills, arquivos de prompts e documentos da KB.
2. **Fonte única da verdade:** nunca edite arquivos diretamente dentro de `skills/*/references/kb/`; edite `knowledge-base/` e rode `./sync-kb.sh`.
3. **Progressive Disclosure:** mantenha `SKILL.md` enxuto (ideal `<= 200` linhas) e mova detalhes longos para `references/` ou `knowledge-base/`.
4. **Zero segredos:** nunca commite senhas, tokens ou chaves privadas (o `./validate.sh` bloqueia padrões conhecidos de vazamento).
