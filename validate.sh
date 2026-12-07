#!/usr/bin/env bash
# Valida toda a estrutura da Fábrica de IA (Skills, Prompts, Base de Conhecimento,
# sintaxe de scripts e prevenção básica de vazamento de segredos).
# Pode ser executado localmente e em CI (GitHub Actions / Gitea Actions).
set -Eeuo pipefail

FACTORY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🔍 Validando Fábrica de IA em $FACTORY_DIR..."

# 1. Valida sintaxe de todos os scripts .sh na raiz
shopt -s nullglob
for sh_file in "$FACTORY_DIR"/*.sh; do
  bash -n "$sh_file"
done
echo "   ✅ Sintaxe Bash dos scripts da raiz OK"

# 2. Validação estrutural, YAML, sincronização KB e segurança via Python 3
python3 - "$FACTORY_DIR" <<'PYEOF'
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
errors: list[str] = []
warnings: list[str] = []

KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

def parse_frontmatter(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        errors.append(f"{path.relative_to(root)}: frontmatter YAML ausente no início do arquivo (deve começar com '---').")
        return {}, text
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        errors.append(f"{path.relative_to(root)}: fechamento '---' do frontmatter YAML não encontrado.")
        return {}, text
    fm_raw, body = parts[1], parts[2]
    data: dict[str, str] = {}
    current_key = None
    for line in fm_raw.splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        if ":" in line and not line.startswith((" ", "\t")):
            key, val = line.split(":", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            data[key] = val
            current_key = key
        elif current_key and line.startswith((" ", "\t")):
            data[current_key] = (data[current_key] + " " + line.strip()).strip()
    return data, body

# Pastas obrigatórias
for rel in ("skills", "prompts", "knowledge-base", "skills/_template/SKILL.md"):
    if not (root / rel).exists():
        errors.append(f"Item obrigatório ausente: {rel}")

# Base de Conhecimento
kb_dir = root / "knowledge-base"
kb_files = sorted(p for p in kb_dir.glob("*.md")) if kb_dir.exists() else []
kb_names = {p.name for p in kb_files}

for kb_file in kb_files:
    stem = kb_file.stem
    if not KEBAB_RE.match(stem):
        errors.append(f"knowledge-base/{kb_file.name}: nome deve estar em kebab-case.")
    content = kb_file.read_text(encoding="utf-8").strip()
    if not content:
        errors.append(f"knowledge-base/{kb_file.name}: arquivo vazio.")
    elif not any(line.startswith("# ") for line in content.splitlines()[:10]):
        warnings.append(f"knowledge-base/{kb_file.name}: recomenda-se iniciar com um título '# '.")

# Skills
skills_dir = root / "skills"
skill_names: set[str] = set()
if skills_dir.exists():
    for entry in sorted(skills_dir.iterdir()):
        if not entry.is_dir():
            continue
        name = entry.name
        if name == "_template":
            continue
        skill_names.add(name)
        if not KEBAB_RE.match(name):
            errors.append(f"skills/{name}: nome da pasta deve estar em kebab-case.")
        skill_md = entry / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"skills/{name}: arquivo SKILL.md obrigatório não encontrado.")
            continue
        fm, body = parse_frontmatter(skill_md)
        fm_name = fm.get("name", "")
        fm_desc = fm.get("description", "")
        if not fm_name:
            errors.append(f"skills/{name}/SKILL.md: campo 'name' obrigatório no frontmatter.")
        elif fm_name != name:
            errors.append(f"skills/{name}/SKILL.md: campo 'name' ('{fm_name}') deve ser igual ao nome da pasta ('{name}').")
        if not fm_desc:
            errors.append(f"skills/{name}/SKILL.md: campo 'description' obrigatório no frontmatter.")
        elif "Descreva em 1 frase" in fm_desc:
            errors.append(f"skills/{name}/SKILL.md: preencha o placeholder de 'description'.")
        if not body.strip():
            errors.append(f"skills/{name}/SKILL.md: corpo do arquivo está vazio.")

        line_count = len(skill_md.read_text(encoding="utf-8").splitlines())
        byte_size = skill_md.stat().st_size
        if line_count > 220:
            warnings.append(f"skills/{name}/SKILL.md: {line_count} linhas (recomendado <= 200; mova detalhes para references/).")
        if byte_size > 24576:
            warnings.append(f"skills/{name}/SKILL.md: {byte_size} bytes (> 24 KB; mova detalhes para references/).")

        # Verifica sincronização da KB
        ref_kb = entry / "references" / "kb"
        if kb_names:
            synced = {p.name for p in ref_kb.glob("*.md")} if ref_kb.exists() else set()
            missing = kb_names - synced
            extra = synced - kb_names
            if missing or extra:
                errors.append(
                    f"skills/{name}/references/kb: fora de sincronia com knowledge-base/ "
                    f"(faltando: {sorted(missing)}, extras: {sorted(extra)}). Execute ./sync-kb.sh."
                )

# Prompts
prompts_dir = root / "prompts"
prompt_count = 0
if prompts_dir.exists():
    for prompt_file in sorted(prompts_dir.glob("*.md")):
        prompt_count += 1
        stem = prompt_file.stem
        if not KEBAB_RE.match(stem):
            errors.append(f"prompts/{prompt_file.name}: nome deve estar em kebab-case.")
        if stem in skill_names:
            errors.append(f"prompts/{prompt_file.name}: conflito de nome com skills/{stem}/.")
        fm, body = parse_frontmatter(prompt_file)
        fm_desc = fm.get("description", "")
        if not fm_desc:
            errors.append(f"prompts/{prompt_file.name}: campo 'description' obrigatório no frontmatter.")
        elif "Descreva em 1 frase" in fm_desc:
            errors.append(f"prompts/{prompt_file.name}: preencha o placeholder de 'description'.")
        if not body.strip():
            errors.append(f"prompts/{prompt_file.name}: corpo do prompt está vazio.")

# Verificação básica de segredos em arquivos de texto
SECRET_PATTERNS = [
    ("Chave privada", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("Token GitHub", re.compile(r"\b(?:ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b")),
    ("Chave Google API", re.compile(r"\bAIzaSy[0-9A-Za-z_-]{30,}\b")),
]

for file_path in sorted(root.rglob("*")):
    if not file_path.is_file():
        continue
    if ".git" in file_path.parts:
        continue
    if file_path.suffix not in {".md", ".sh", ".yml", ".yaml", ".json"}:
        continue
    text = file_path.read_text(encoding="utf-8", errors="ignore")
    for label, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            errors.append(f"{file_path.relative_to(root)}: possível segredo detectado ({label}).")

print(f"   📊 Resumo verificado: {len(skill_names)} skill(s), {prompt_count} prompt(s), {len(kb_files)} doc(s) na KB.")

for w in warnings:
    print(f"   ⚠️  AVISO: {w}")

if errors:
    print("\n❌ Falhas na validação:")
    for e in errors:
        print(f"   - {e}")
    sys.exit(1)

print("✅ Validação concluída sem erros!")
PYEOF
