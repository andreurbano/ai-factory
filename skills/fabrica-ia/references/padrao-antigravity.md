# Padrão Técnico da Fábrica de IA (Antigravity 2.0 + VS Code / Copilot)

Este guia detalha como o repositório `~/ai-factory/` se integra ao ambiente local e aos pipelines de validação.

## 1. Mapeamento de Diretórios no Ambiente Local

O script `./setup.sh` conecta o repositório Git às pastas padrão lidas pelos agentes:

| Origem em `~/ai-factory/` | Destino no Sistema | Finalidade |
| :--- | :--- | :--- |
| `skills/<nome>/` | `~/.agents/skills/<nome>` (symlink) | Padrão cross-agent (VS Code, GitHub Copilot, Antigravity). |
| `skills/<nome>/` | `~/.gemini/config/skills/<nome>` (symlink) | Padrão nativo do Google Antigravity 2.0. |
| `prompts/<nome>.md` | `~/.gemini/config/skills/<nome>/SKILL.md` (gerado) | Ativa `/<nome>` como Slash Command moderno no Antigravity 2.0 (onde `global_workflows/` foi substituído por Skills). |
| `prompts/<nome>.md` | `~/.gemini/antigravity/global_workflows/<nome>.md` (symlink) | Compatibilidade com versões anteriores que leem workflows globais. |
| `knowledge-base/*.md` | `skills/*/references/kb/*.md` (cópia via `./sync-kb.sh`) | Distribui a fonte única da verdade para dentro de cada skill de forma portátil. |

### Backup Seguro na Migração
Se já existir um diretório real (não symlink) em `~/.agents/skills/<nome>` ou `~/.gemini/config/skills/<nome>`, o `./setup.sh` move esse diretório para `~/.agents/.backups/` (fora da pasta `skills/`, para não ser detectado como skill duplicada) antes de criar o symlink.

## 2. Boas Práticas de Design de Skills

1. **Frontmatter YAML:**
   - `name`: obrigatório em `SKILL.md`; deve coincidir exatamente com o nome da pasta em `kebab-case`.
   - `description`: é o principal sinal que o roteador de agentes usa para decidir se carrega a skill. Deve conter **o quê faz**, **quando usar (gatilhos/palavras-chave)** e **quando NÃO usar**.
2. **Progressive Disclosure (Carregamento Progressivo):**
   - `SKILL.md` deve agir como índice operacional enxuto (ideal <= 200 linhas, limite seguro <= 24 KB).
   - Tabelas extensas, schemas SQL, históricos de versão e convenções longas vão em `knowledge-base/` (se compartilhados) ou `skills/<nome>/references/` (se exclusivos).
3. **Scripts dentro de Skills:**
   - Scripts reutilizáveis específicos de uma skill ficam em `skills/<nome>/scripts/` com permissão de execução e `set -Eeuo pipefail`.

## 3. Comandos Rápidos da Fábrica

```bash
cd ~/ai-factory

# Criar nova skill a partir do molde
./new-skill.sh minha-skill "Descrição objetiva de quando usar esta skill."

# Criar novo prompt / slash command
./new-prompt.sh meu-comando "Descrição objetiva do comando."

# Sincronizar knowledge-base/ para todas as skills
./sync-kb.sh

# Validar estrutura, YAML, sintaxe Bash, sincronia da KB e segurança
./validate.sh

# Sincronizar, vincular tudo no ambiente local e validar
./setup.sh
```

## 4. Integração CI/CD (GitHub Actions e Gitea Actions)

O repositório já possui dois workflows idênticos que executam `bash ./validate.sh` em todo `push` ou `pull_request`:
- `.github/workflows/validate-factory.yml`
- `.gitea/workflows/validate-factory.yml`

Ambos usam apenas `bash` e `python3` (biblioteca padrão), rodando rapidamente sem instalar dependências externas.
