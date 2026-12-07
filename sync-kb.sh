#!/usr/bin/env bash
# Sincroniza todos os arquivos Markdown de knowledge-base/ para skills/*/references/kb/
set -Eeuo pipefail

FACTORY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KB_DIR="$FACTORY_DIR/knowledge-base"
SKILLS_DIR="$FACTORY_DIR/skills"

if [ ! -d "$KB_DIR" ]; then
  echo "❌ Diretório de Base de Conhecimento não encontrado: $KB_DIR" >&2
  exit 1
fi

shopt -s nullglob
kb_files=("$KB_DIR"/*.md)

echo "🔄 Sincronizando Base de Conhecimento ($KB_DIR)..."
if [ ${#kb_files[@]} -eq 0 ]; then
  echo "⚠️  Nenhum arquivo .md encontrado em knowledge-base/."
fi

skill_count=0
for skill_path in "$SKILLS_DIR"/*; do
  [ -d "$skill_path" ] || continue
  skill_name="$(basename "$skill_path")"
  if [ "$skill_name" = "_template" ]; then
    continue
  fi

  target_dir="$skill_path/references/kb"
  mkdir -p "$target_dir"

  # Remove cópias antigas para manter sincronização exata e idempotente
  rm -f "$target_dir"/*.md

  if [ ${#kb_files[@]} -gt 0 ]; then
    cp -p "${kb_files[@]}" "$target_dir/"
  fi

  echo "   ✅ $skill_name -> references/kb/ (${#kb_files[@]} arquivo(s))"
  skill_count=$((skill_count + 1))
done

echo "✅ Sincronização concluída: ${#kb_files[@]} documento(s) distribuído(s) para $skill_count skill(s)."
