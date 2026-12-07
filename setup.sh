#!/usr/bin/env bash
# Instala e conecta a Fábrica de IA (Skills, Prompts e Base de Conhecimento)
# ao ambiente local (Antigravity 2.0, VS Code e GitHub Copilot).
set -Eeuo pipefail

FACTORY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGENTS_SKILLS_DIR="$HOME/.agents/skills"
AGY_SKILLS_DIR="$HOME/.gemini/config/skills"
AGY_WORKFLOWS_DIR="$HOME/.gemini/antigravity/global_workflows"
BACKUP_DIR="$HOME/.agents/.backups"

RUN_VALIDATE=1
for arg in "$@"; do
  case "$arg" in
    --no-validate) RUN_VALIDATE=0 ;;
    -h|--help)
      echo "Uso: ./setup.sh [--no-validate]"
      echo "  Sincroniza knowledge-base/, cria symlinks das skills e ativa os prompts como slash commands."
      exit 0
      ;;
  esac
done

echo "🚀 Conectando a Fábrica de IA ($FACTORY_DIR) ao ambiente local..."

# 1. Sincroniza a Base de Conhecimento antes de vincular
bash "$FACTORY_DIR/sync-kb.sh"

mkdir -p "$AGENTS_SKILLS_DIR" "$AGY_SKILLS_DIR" "$AGY_WORKFLOWS_DIR"

timestamp="$(date +%Y%m%d_%H%M%S)"

# Remove symlinks quebrados que apontavam para itens removidos da fábrica
cleanup_broken_links() {
  local dir="$1"
  [ -d "$dir" ] || return 0
  local entry target
  for entry in "$dir"/*; do
    [ -L "$entry" ] || continue
    target="$(readlink "$entry" || true)"
    if [[ "$target" == "$FACTORY_DIR/"* ]] && [ ! -e "$entry" ]; then
      rm -f "$entry"
      echo "   🧹 Symlink obsoleto removido: $entry"
    fi
  done
}

cleanup_broken_links "$AGENTS_SKILLS_DIR"
cleanup_broken_links "$AGY_SKILLS_DIR"
cleanup_broken_links "$AGY_WORKFLOWS_DIR"

# Cria symlink seguro fazendo backup se houver diretório real preexistente
safe_symlink_dir() {
  local src="$1"
  local dst="$2"
  local label="$3"

  if [ -L "$dst" ]; then
    ln -sfn "$src" "$dst"
  elif [ -e "$dst" ]; then
    mkdir -p "$BACKUP_DIR"
    local backup_path="$BACKUP_DIR/${label}_$(basename "$dst")_${timestamp}"
    mv "$dst" "$backup_path"
    echo "   📦 Backup de pasta existente salvo em: $backup_path"
    ln -sfn "$src" "$dst"
  else
    ln -sfn "$src" "$dst"
  fi
}

echo ""
echo "🔗 Vinculando Skills globais..."
skill_count=0
shopt -s nullglob
for skill_path in "$FACTORY_DIR/skills"/*; do
  [ -d "$skill_path" ] || continue
  skill_name="$(basename "$skill_path")"
  if [ "$skill_name" = "_template" ]; then
    continue
  fi

  safe_symlink_dir "$skill_path" "$AGENTS_SKILLS_DIR/$skill_name" "agents"
  safe_symlink_dir "$skill_path" "$AGY_SKILLS_DIR/$skill_name" "agy"
  echo "   ✅ Skill vinculada: $skill_name"
  skill_count=$((skill_count + 1))
done

echo ""
echo "⚡ Publicando Prompts como Slash Commands (/<nome>)..."
prompt_count=0
for prompt_file in "$FACTORY_DIR/prompts"/*.md; do
  [ -f "$prompt_file" ] || continue
  prompt_name="$(basename "$prompt_file" .md)"

  if [ -d "$FACTORY_DIR/skills/$prompt_name" ]; then
    echo "   ⚠️  Ignorado '$prompt_name': já existe uma skill com esse nome." >&2
    continue
  fi

  # 1) Compatibilidade legada (global_workflows)
  ln -sfn "$prompt_file" "$AGY_WORKFLOWS_DIR/${prompt_name}.md"

  # 2) Padrão moderno Antigravity 2.0 (~/.gemini/config/skills/<nome>/SKILL.md)
  prompt_skill_dir="$AGY_SKILLS_DIR/$prompt_name"
  if [ -L "$prompt_skill_dir" ]; then
    rm -f "$prompt_skill_dir"
  fi
  mkdir -p "$prompt_skill_dir"

  python3 - "$prompt_file" "$prompt_skill_dir/SKILL.md" "$prompt_name" <<'PYEOF'
import sys
from pathlib import Path

src_path = Path(sys.argv[1])
dst_path = Path(sys.argv[2])
prompt_name = sys.argv[3]

content = src_path.read_text(encoding="utf-8")
if content.startswith("---\n"):
    parts = content.split("---\n", 2)
    if len(parts) == 3:
        fm = parts[1].strip("\n")
        body = parts[2].lstrip("\n")
        lines = fm.splitlines()
        has_name = any(line.strip().startswith("name:") for line in lines)
        if not has_name:
            lines.insert(0, f"name: {prompt_name}")
        new_content = "---\n" + "\n".join(lines) + "\n---\n\n" + body
    else:
        new_content = f"---\nname: {prompt_name}\ndescription: Comando /{prompt_name}\n---\n\n{content}"
else:
    new_content = f"---\nname: {prompt_name}\ndescription: Comando /{prompt_name}\n---\n\n{content}"

dst_path.write_text(new_content, encoding="utf-8")
PYEOF

  echo "   ✅ Comando ativo: /$prompt_name"
  prompt_count=$((prompt_count + 1))
done

echo ""
if [ "$RUN_VALIDATE" -eq 1 ] && [ -f "$FACTORY_DIR/validate.sh" ]; then
  bash "$FACTORY_DIR/validate.sh"
  echo ""
fi

echo "🎉 Instalação concluída com sucesso!"
echo "   • Skills ativas:  $skill_count (em ~/.agents/skills/ e ~/.gemini/config/skills/)"
echo "   • Prompts ativos: $prompt_count (use /<nome> no Antigravity 2.0)"
echo "💡 Se o VS Code / Antigravity já estiver aberto, recarregue a janela para carregar novos comandos."
