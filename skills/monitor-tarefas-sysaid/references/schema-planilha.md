# Schema e Regras Técnicas — Planilha `MonitorDeTarefas`

## 1. Identificadores Fixos
- **Nome:** `MonitorDeTarefas`
- **Spreadsheet ID:** `1Vxljabuwks5ScY-vXbDkNyewsEbazIGYB3dEeSvALWc`
- **Locale / Timezone:** `pt_BR` / `America/Sao_Paulo`
- **Abas principais:**
  - `Tarefas` (`sheetId`: `2001604392`)
  - `Atividades` (`sheetId`: `1956109376`)
  - `Tabelas` (`sheetId`: `1746035870`)
  - `PerfilUsuarios` (`sheetId`: `1563102457`)

---

## 2. Estrutura da Aba `Tarefas` (`A:R`)

| Col | Campo | Tipo / Origem | Regra de Preenchimento |
| :---: | :--- | :--- | :--- |
| `A` | `Id` | Inteiro sequencial | Último `Id` preenchido + 1 |
| `B` | `IdSYSAID` | **Número** | Número oficial do SYSAID ou código provisório sequencial (`999001`, `999002`, ...) |
| `C` | `DtSolicitacao` | `DATE_TIME` (`dd/MM/yyyy HH:mm:ss`) | Em branco se provisório; preencher no `/atualizar-sysaid` |
| `D` | `DtModificao` | `DATE_TIME` (`dd/MM/yyyy HH:mm:ss`) | Em branco se provisório; preencher no `/atualizar-sysaid` |
| `E` | `DtEncerramento` | `DATE_TIME` (`dd/MM/yyyy HH:mm:ss`) | Em branco se provisório; preencher no `/atualizar-sysaid` |
| `F` | `DtPrazoSLA` | `DATE_TIME` (`dd/MM/yyyy HH:mm:ss`) | Em branco se provisório; preencher no `/atualizar-sysaid` |
| `G` | `Projeto` | Validação `=Tabelas!$S$2:$S$7` | Padrão: `GLPI - Servicedesk` |
| `H` | `Status` | Validação `=Tabelas!$L$2:$L$19` | **Atenção:** em `Tabelas!L16` há espaço inicial (`" Pendente"`). Usar a string exata da tabela! |
| `I` | `ServicoAtividade` | Validação `=Tabelas!$P$2:$P` | Padrão: `Analisar, Criar e/ou Alterar Código/Scripts` |
| `J` | `Titulo` | Texto curto | Título claro e objetivo derivado do commit |
| `K` | `DescricaoDetalhadada` | Texto detalhado | Resumo técnico do que foi entregue no commit, encerrando com `(Commit: <hash-curto>)` |
| `L` | `PeriodoIniCriarPromptIATarefas` | `DATE_TIME` (`dd/MM/yyyy HH:mm:ss`) | Início do bloco de execução da tarefa (ex.: `07/12/2026 08:00:00`) |
| `M` | `PeriodoFimCriarPromptIATarefas` | `DATE_TIME` (`dd/MM/yyyy HH:mm:ss`) | Fim do bloco de execução da tarefa (ex.: `07/12/2026 17:00:00`) |
| `N` | `PromptParaIACriarTarefas` | **Fórmula** | **Não sobrescrever** — copiar via `PASTE_NORMAL` para ajustar referências relativas |
| `O` | `Botão Gerar Atividades` | Vazio | Manter em branco |
| `P` | `Atividades Gerada` | Texto | `"Sim"` |
| `Q` | `DuracaoTarefa` | **Fórmula** (`=E<row>-F<row>`) | **Não sobrescrever** |
| `R` | `DuracaoTarefaTexto` | **Fórmula** (`=IF(E<row>>F<row>; ...)`) | **Não sobrescrever** |

### Mapeamento Sugerido de Repositório → Projeto
| Repositório / Contexto | Projeto (`Tabelas!S2:S7`) |
| :--- | :--- |
| `ai-factory`, `servicedesk`, `glpi-servicedesk` | `GLPI - Servicedesk` |
| `ajuda_harpya`, `glpi-ajudaharpya` | `GLPI - Central de Ajuda Harpya` |
| `aproj` | `GLPI - APROJ` |
| `sta` | `GLPI - STA` |
| `harpya` | `Harpya` |
| `portal`, `joomla` | `Portal INCQS - Projeto/Sustentação` |

### Valores de Status Relevantes (`Tabelas!L2:L19`)
Sempre conferir o texto exato em `Tabelas!L2:L19` antes de escrever (atenção a espaços iniciais):
- `" Pendente"` (`L16` — com espaço à esquerda!)
- `"Em Atendimento"` (`L10`)
- `"Em Validação pelo Solicitante"` (`L12`)
- `"Encerrado"` (`L14`)
- `"Encerrado pelo Solicitante"` (`L15`)

---

## 3. Estrutura da Aba `Atividades` (`A:F`)

| Col | Campo | Formato | Regra |
| :---: | :--- | :--- | :--- |
| `A` | `Id` | Inteiro sequencial | Último `Id` preenchido + 1 |
| `B` | `Id_Tarefa` | **Número** | Deve corresponder exatamente a `Tarefas.IdSYSAID` |
| `C` | `Data` | `DATE` (`dd/MM/yyyy`) | Enviar string `"dd/MM/yyyy"` (locale `pt_BR`) |
| `D` | `Atividades` | Texto (verbo no infinitivo) | Descrição técnica objetiva do bloco executado |
| `E` | `DataInicial` | `DATE_TIME` (`dd-mm-yyyy hh:mm:ss`) | Enviar string `"dd/MM/yyyy HH:mm:ss"` e aplicar `PASTE_FORMAT` |
| `F` | `DataFinal` | `DATE_TIME` (`dd-mm-yyyy hh:mm:ss`) | Enviar string `"dd/MM/yyyy HH:mm:ss"` e aplicar `PASTE_FORMAT` |

---

## 4. Comandos `gsheets` Seguros

### Copiar linha-molde em `Tarefas` (preservando fórmulas `N`, `Q`, `R` e validações)
Use índices **base 0** (`rowIndex = numeroDaLinha - 1`):
```bash
gsheets mutate copy-paste 1Vxljabuwks5ScY-vXbDkNyewsEbazIGYB3dEeSvALWc \
  --sheet-id 2001604392 \
  --start-row <molde_0idx> --end-row <molde_0idx+1> \
  --start-col 0 --end-col 18 \
  --dest-row <destino_0idx> --dest-col 0 \
  --paste-type PASTE_NORMAL
```
> **Atenção:** Se a última linha já estiver preenchida (sem linha-molde vazia), copie a última linha preenchida com `PASTE_NORMAL` para a nova linha e depois sobrescreva `A:M` e `P` (limpando `C:F` com `""` se for código provisório).

### Gravar dados sem problemas de vírgula/escaping
Use sempre `gsheets mutate batch <ID> -f <arquivo.json>` com a chave `"data"` (nunca `"values"`).

### Copiar formatação de datas em `Atividades` via `raw-batch`
```json
{
  "requests": [
    {
      "copyPaste": {
        "source": {
          "sheetId": 1956109376,
          "startRowIndex": 519,
          "endRowIndex": 520,
          "startColumnIndex": 0,
          "endColumnIndex": 6
        },
        "destination": {
          "sheetId": 1956109376,
          "startRowIndex": 520,
          "endRowIndex": 528,
          "startColumnIndex": 0,
          "endColumnIndex": 6
        },
        "pasteType": "PASTE_FORMAT"
      }
    }
  ]
}
```

### Validação pós-gravação obrigatória
1. `gsheets readonly read <ID> 'Tarefas!A<ini>:R<fim>' --json`
2. `gsheets readonly read <ID> 'Atividades!A<ini>:F<fim>' --json`
3. `gsheets readonly inspect-cell <ID> 'Atividades!E<ini>' --json` → confirmar que `effectiveValue` tem `numberValue` (nunca `stringValue`) e `formattedValue` corresponde ao dia/mês corretos (`dd-mm-yyyy hh:mm:ss`).
