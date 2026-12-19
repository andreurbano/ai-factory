---
description: Gera ou reutiliza ícones SVG padronizados por tema e paleta INCQS para Categorias e Formulários do Catálogo de Serviços no GLPI 12.0.3+.
---

# Objetivo
Reutilizar ou criar novos **ícones SVG vetoriais (`100×100`)** coerentes com a identidade visual do INCQS e aplicá-los nativamente no **Catálogo de Serviços do GLPI 12.0.3+** (`files/_pictures/illustrations/` + `custom:<arquivo.svg>` via `Glpi\UI\IllustrationManager`), mantendo o banco de ícones por temas sempre atualizado em `~/ai-factory/assets/glpi-icons/`.

# Passos Obrigatórios
1. **Consultar o banco de ícones existente:** leia `glpi-banco-icones-imagens.md` (em `references/kb/` ou `~/ai-factory/knowledge-base/`) e verifique se algum tema já possui um ícone reutilizável em `~/ai-factory/assets/glpi-icons/<tema>/`:
   - `atendimento-formularios/` (`Ajuda`, `Compromisso`, `Demanda`, `Fluxo`, `Produtos`)
   - `laboratorio-saude/` (`CRA`, `Exame e Amostra`, `CiBio`, `LABMET`)
   - `gestao-projetos/` (`ATPI`)
   - `institucional-pessoas/` (`INCQS`, `SGT`, `Usuário e Unidade`)
   - `tecnologia-informacao/` (`SGTI`, `Desenvolvimento`, `Suporte`, `Infraestrutura`)
   - `manutencao-operacoes/` (`Manutenção`, `Monitoramento`)
2. **Confirmar parâmetros do novo ícone** (pergunte se o usuário não informou):
   - Alvo: **Categoria** (`glpi_forms_categories`) ou **Formulário** (`glpi_forms_forms`) e seu nome exato.
   - Entidade/Tema e cor protagonista (usar sempre o **padrão editorial multicolorido harmonizado unificado** em `glpi-banco-icones-imagens.md`, com 2 a 4 cores da paleta INCQS, fundo pastel suave equilibrado e traço estrutural `#6b2f10`).
   - Metáfora visual desejada (ex.: documento, equipamento, acesso, calendário, amostra, aprovação).
3. **Gerar o SVG seguindo a especificação padrão INCQS:**
   - `viewBox="0 0 100 100" width="100" height="100" fill="none"`.
   - Badge arredondado base `<rect x="6" y="6" width="88" height="88" rx="22" fill="<FUNDO_PASTEL>" stroke="<BORDA_PASTEL>" stroke-width="2"/>`.
   - Elementos vetoriais limpos (`stroke-width="2.2"` a `3.0`, `stroke-linecap="round"`, `stroke-linejoin="round"`), contraste branco (`#ffffff`) + 2 a 4 cores editoriais harmônicas da paleta INCQS + traço estrutural unificado `#6b2f10` + selos circulares com contorno `#6b2f10` e ícone branco interno.
   - Nome em `kebab-case` sem acentos: `incqs-<slug>.svg`.
   - Zero `<script>`, zero links externos, zero fontes embutidas.
4. **Validar e armazenar em dois lugares:**
   - Validar XML bem-formado com `python3 -c 'import xml.etree.ElementTree as ET; ET.parse("arquivo.svg")'` e, quando o ícone tiver geometria complexa/isométrica ou for inspirado em imagem/logo institucional (ex.: prédio radial do INCQS), renderizar uma prévia raster temporária para inspecionar simetria, margens e contraste antes de finalizar.
   - Salvar no banco central por tema em `~/ai-factory/assets/glpi-icons/<tema>/incqs-<slug>.svg`, registrar na tabela de `~/ai-factory/knowledge-base/glpi-banco-icones-imagens.md` e rodar `cd ~/ai-factory && ./setup.sh`.
   - Copiar para `img/illustrations/incqs-<slug>.svg` no projeto GLPI ativo, atualizar `006.04-AplicarIconesCatalogoServicos.sh` e incrementar `PLUGIN_INCQSUI_VERSION` em `plugins/incqsui/setup.php` (os scripts `006.03` e `090.01` embutem automaticamente `img/illustrations/incqs-*.svg` em `plugins/incqsui/illustrations/` para auto-provisionamento no volume persistente `/mnt/media-files/cra2/files/_pictures/illustrations/` do container Docker).
5. **Entregar comandos de aplicação no GLPI 12:**
   - Copiar para `<GLPI_DIR>/files/_pictures/illustrations/` (`www-data:www-data`, `644`), atualizar a coluna `illustration = 'custom:incqs-<slug>.svg'` na tabela alvo (validando o schema antes) e rodar `bin/console cache:clear`.

# Regras
- Responda sempre em **português do Brasil**.
- Nunca edite arquivos core do GLPI; use exclusivamente o mecanismo nativo `IllustrationManager` (`custom:<arquivo.svg>`).

# Formato de Saída
- Ícone(s) criado(s)/reutilizado(s) com links clicáveis e tema/paleta utilizada.
- Resultado da validação XML e do `./setup.sh` / `./validate.sh` (quando salvo na `~/ai-factory/`).
- Comando exato para aplicar no GLPI 12 e conferir no navegador (`Ctrl+F5`).
