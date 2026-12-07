---
description: Cria um novo script numerado e idempotente de customização do GLPI seguindo todas as Regras de Ouro do ambiente INCQS (ServiceDesk / Ajuda Harpya).
---

# Objetivo
Criar um novo script `.sh` de customização do GLPI 10+ seguindo integralmente as convenções documentadas na skill `glpi-10-018` e na Base de Conhecimento (`references/kb/`).

# Passos Obrigatórios
1. Consulte a Base de Conhecimento do GLPI (`glpi-servicedesk-conventions.md`, `padroes-ambiente-e-scripts.md` e `devsecops-incqs-gitea.md`) e inspecione scripts vizinhos no workspace atual para seguir o mesmo estilo, numeração e auxiliares.
2. Antes de escrever o script, confirme:
   - Número sequencial correto (ex.: `026.1-cria_entidade_<sigla>.sh`) e existência de scripts relacionados.
   - Se a operação é no **ServiceDesk** (`glpi_servicedesk_100005to100028`) ou no **Ajuda Harpya** (`ajuda_harpya`).
3. Escreva o script cumprindo rigorosamente as **Regras de Ouro**:
   - `set -Eeuo pipefail` + detecção dinâmica de diretórios + suporte a `config-ambiente.sh`.
   - **Idempotência total:** reexecutar não duplica registros nem falha em objetos já existentes.
   - **PHP CLI nativo do GLPI** via `mktemp /tmp/glpi_*.php` com **`chmod 644`** antes de `sudo -u www-data php` e `trap 'rm -f ...' EXIT` (para Entidades, Categorias, Formulários Formcreator, etc., garantindo `completename`, `level`, `ancestors_cache` e `sons_cache`).
   - Sempre usar `clear 2>/dev/null || true` se houver limpeza de tela.
   - Nunca modificar código core do GLPI; nunca gravar senhas em claro no script.
4. Valide o script com `bash -n <script>.sh` e `chmod +x <script>.sh`.
5. Atualize o orquestrador (`executar_todos.sh`), o `README.md` do projeto e, quando houver nova convenção ou entidade relevante, proponha/atualize a documentação em `~/ai-factory/knowledge-base/`.

# Regras
- Responda sempre em **português do Brasil**.
- Se o usuário ainda não forneceu algum campo obrigatório (Nome, Entidade pai, Comentários, Categoria), pergunte antes de assumir valores.

# Formato de Saída
- Arquivo(s) criado(s)/atualizado(s) com links clicáveis.
- Resultado da checagem de sintaxe (`bash -n`) e, se autorizado, da execução e verificação no banco MySQL.
- Próximos passos (execução, teste visual ou commit/push).
