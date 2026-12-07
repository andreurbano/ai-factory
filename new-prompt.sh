#!/usr/bin/env bash
# Cria um novo Prompt padronizado (Slash Command /<nome>) em prompts/
set -Eeuo pipefail

FACTORY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PROMPT_NAME="${1:-}"
PROMPT_DESC="${2:-}"

if [ -z "$PROMPT_NAME" ] || [ "$PROMPT_NAME" = "-h" ] || [ "$PROMPT_NAME" = "--help" ]; then
  echo "Uso: ./new-prompt.sh <nome-do-comando> [\"Descrição curta do comando\"]"
  echo "Exemplo: ./new-prompt.sh revisar-pr \"Executa checklist técnico antes de aprovar um Pull Request.\""
  exit 1
fi

if [[ ! "$PROMPT_NAME" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
  echo "❌ Nome inválido: '$PROMPT_NAME'. Use apenas kebab-case (letras minúsculas, números e hífens)." >&2
  exit 1
fi

TARGET_FILE="$FACTORY_DIR/prompts/${PROMPT_NAME}.md"

if [ -f "$TARGET_FILE" ]; then
  echo "❌ O prompt '$PROMPT_NAME' já existe em $TARGET_FILE." >&2
  exit 1
fi

if [ -d "$FACTORY_DIR/skills/$PROMPT_NAME" ]; then
  echo "❌ Já existe uma skill com o nome '$PROMPT_NAME' em skills/$PROMPT_NAME. Escolha outro nome." >&2
  exit 1
fi

if [ -z "$PROMPT_DESC" ]; then
  PROMPT_DESC="Descreva em 1 frase clara o que o comando /${PROMPT_NAME} executa."
fi

cat > "$TARGET_FILE" <<EOF
---
description: ${PROMPT_DESC}
---

# Objetivo
Descreva claramente o que o agente deve fazer quando o usuário acionar \`/${PROMPT_NAME}\`.

# Passos Obrigatórios
1. Analise o contexto atual do projeto ou o trecho selecionado.
2. Consulte os padrões relevantes na Base de Conhecimento (\`knowledge-base/\` ou \`references/kb/\`) se aplicável.
3. Execute a tarefa seguindo as regras abaixo.

# Regras
- Responda sempre em português do Brasil.
- Seja objetivo e forneça saída pronta para uso.

# Formato de Saída
- Resumo curto do que foi analisado ou produzido.
- Resultado final estruturado em tópicos ou blocos de código.
EOF

echo "✅ Prompt criado em: $TARGET_FILE"
echo "🔗 Vinculando comando /${PROMPT_NAME} ao ambiente..."
bash "$FACTORY_DIR/setup.sh" --no-validate

echo ""
echo "👉 Edite $TARGET_FILE e depois rode ./validate.sh para validar."
