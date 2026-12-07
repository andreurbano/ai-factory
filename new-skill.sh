#!/usr/bin/env bash
# Cria uma nova Skill padronizada a partir de skills/_template/
set -Eeuo pipefail

FACTORY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

SKILL_NAME="${1:-}"
SKILL_DESC="${2:-}"

if [ -z "$SKILL_NAME" ] || [ "$SKILL_NAME" = "-h" ] || [ "$SKILL_NAME" = "--help" ]; then
  echo "Uso: ./new-skill.sh <nome-da-skill-em-kebab-case> [\"Descrição curta em 1 frase\"]"
  echo "Exemplo: ./new-skill.sh revisao-sql \"Revisa consultas MySQL quanto a segurança e performance.\""
  exit 1
fi

if [[ ! "$SKILL_NAME" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
  echo "❌ Nome inválido: '$SKILL_NAME'. Use apenas kebab-case (letras minúsculas, números e hífens)." >&2
  exit 1
fi

if [ "$SKILL_NAME" = "_template" ]; then
  echo "❌ O nome '_template' é reservado." >&2
  exit 1
fi

TARGET_DIR="$FACTORY_DIR/skills/$SKILL_NAME"
TEMPLATE_DIR="$FACTORY_DIR/skills/_template"

if [ -d "$TARGET_DIR" ]; then
  echo "❌ A skill '$SKILL_NAME' já existe em $TARGET_DIR." >&2
  exit 1
fi

if [ -f "$FACTORY_DIR/prompts/${SKILL_NAME}.md" ]; then
  echo "❌ Já existe um prompt com o nome '$SKILL_NAME' em prompts/${SKILL_NAME}.md. Escolha outro nome." >&2
  exit 1
fi

cp -r "$TEMPLATE_DIR" "$TARGET_DIR"

python3 - "$TARGET_DIR/SKILL.md" "$SKILL_NAME" "$SKILL_DESC" <<'PYEOF'
import sys
from pathlib import Path

skill_md = Path(sys.argv[1])
name = sys.argv[2]
desc = sys.argv[3].strip()

text = skill_md.read_text(encoding="utf-8")
text = text.replace("nome-da-skill", name)
if desc:
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("description:"):
            lines[i] = f"description: {desc}"
            break
    text = "\n".join(lines) + "\n"

skill_md.write_text(text, encoding="utf-8")
PYEOF

bash "$FACTORY_DIR/sync-kb.sh"

echo ""
echo "✅ Skill '$SKILL_NAME' criada em: $TARGET_DIR"
echo "👉 Próximos passos:"
echo "   1. Edite $TARGET_DIR/SKILL.md (preencha description, instruções e exemplos)."
echo "   2. (Opcional) Adicione arquivos específicos em $TARGET_DIR/references/."
echo "   3. Execute ./setup.sh para ativar e validar a nova skill."
