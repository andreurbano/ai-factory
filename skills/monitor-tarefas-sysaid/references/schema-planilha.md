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

## 2. Cache Local da Aba `Tabelas` (evita leitura extra antes do `ask_question`)
> Releia `Tabelas` apenas se o usuário avisar que adicionou um novo projeto, serviço, status ou feriado.

### Projetos (`Tabelas!S2:S7`)
1. `GLPI - APROJ`
2. `GLPI - Central de Ajuda Harpya`
3. `GLPI - Servicedesk` *(padrão para `ai-factory` e `servicedesk`)*
4. `GLPI - STA`
5. `Harpya`
6. `Portal INCQS - Projeto/Sustentação`

### Status SYSAID (`Tabelas!L2:L19`)
> **Atenção:** `L16` e `L17` têm um espaço inicial na planilha — o script `gerar-payloads.py` normaliza automaticamente.
- `" Pendente"` *(padrão enquanto aguarda chamado SYSAID)*
- `"Em Atendimento"`
- `"Em Validação pelo Solicitante"`
- `"Encerrado"`
- `"Encerrado pelo Solicitante"`
- Demais opções: `"Agendado"`, `"Aguardando Aprovação"`, `"Aguardando Fornecedor"`, `"Aguardando Solicitante"`, `"Aprovado"`, `"Cancelado"`, `"Cancelado pelo Solicitante"`, `"Em Análise"`, `"Em Atendimento pelo Fornecedor"`, `"Encaminhado"`, `" Reaberto pelo Solicitante"`, `"Reprovado"`, `"Resposta do Solicitante"`.

### Serviços/Atividades e SLA em Horas (`Tabelas!O2:P12`)
| Serviço/Atividade | SLA (h) |
| :--- | :---: |
| `Analisar, Criar e/ou Alterar Código/Scripts` *(padrão)* | 40 |
| `Analisar, Criar e/ou Atualizar Documentação` | 32 |
| `Atualizar Ambientes/Versionamento` | 6 |
| `Analisar, Tratar e/ou Extrair Dados` | 32 |
| `Analisar Sistema (Funcional e/ou Não funcional)` | 8 |
| `Criar/Atualizar/Remover Funcionalidade em Sistema` | 40 |
| `Realizar Testes em Sistemas` | 24 |
| `Realizar Pesquisas e/ou Estudo de Viabilidade` | 24 |
| `Participar de Reunião Técnica` | 4 |
| `Realizar Atualização Tecnológica` | 80 |
| `Apoiar Equipe ou Fornecedor` | 4 |

### Feriados 2026 (`Tabelas!H2:I19`)
`01/01/2026`, `20/01/2026`, `16/02/2026`, `17/02/2026`, `18/02/2026`, `03/04/2026`, `20/04/2026`, `21/04/2026`, `23/04/2026`, `01/05/2026`, `04/06/2026`, `07/09/2026`, `12/10/2026`, `02/11/2026`, `15/11/2026`, `20/11/2026`, `24/12/2026`, `25/12/2026`.

---

## 3. Estrutura das Abas

### Aba `Tarefas` (`A:R`)
| Col | Campo | Regra |
| :---: | :--- | :--- |
| `A` | `Id` | Último `Id` + 1 |
| `B` | `IdSYSAID` | Numérico: oficial do SYSAID ou provisório `999xxx` sequencial |
| `C:F` | `DtSolicitacao`, `DtModificao`, `DtEncerramento`, `DtPrazoSLA` | `""` se provisório; `dd/MM/yyyy HH:mm:ss` no `/atualizar-sysaid` |
| `G` | `Projeto` | Valor exato de `Tabelas!S2:S7` |
| `H` | `Status` | Valor exato de `Tabelas!L2:L19` (`" Pendente"` se provisório) |
| `I` | `ServicoAtividade` | Valor exato de `Tabelas!P2:P12` |
| `J` | `Titulo` | Título objetivo derivado do commit |
| `K` | `DescricaoDetalhadada` | Resumo técnico encerrando com `(Commit: <hash-curto>)` |
| `L:M` | `PeriodoIni...` / `PeriodoFim...` | `dd/MM/yyyy HH:mm:ss` |
| `N`, `Q`, `R` | Fórmulas | **Nunca sobrescrever** — preservadas via `PASTE_NORMAL` |
| `O` | `Botão Gerar Atividades` | Em branco |
| `P` | `Atividades Gerada` | `"Sim"` |

### Aba `Atividades` (`A:F`)
| Col | Campo | Formato |
| :---: | :--- | :--- |
| `A` | `Id` | Último `Id` + 1 |
| `B` | `Id_Tarefa` | Igual a `Tarefas.IdSYSAID` (numérico) |
| `C` | `Data` | `dd/MM/yyyy` (`DATE`) |
| `D` | `Atividades` | Descrição técnica objetiva (verbo no infinitivo) |
| `E:F` | `DataInicial` / `DataFinal` | `dd/MM/yyyy HH:mm:ss` formatado como `dd-mm-yyyy hh:mm:ss` (`DATE_TIME`) |

---

## 4. Pipeline Rápido do Google Sheets (chunks `<= 1,1 KB` em paralelo!)

> **Regra anti-timeout (WSL2/MTU):** POSTs maiores que ~1,5 KB para `sheets.googleapis.com` podem sofrer `TLS handshake timeout` no WSL2. Por isso, o `gerar-payloads.py` fatia automaticamente a escrita em arquivos pequenos (`batch_write_01.json`, `batch_write_02.json`, ... — 1 tarefa ou até 2 atividades por arquivo, `<= 1,1 KB`), que rodam em **paralelo em ~2 segundos** com 100% de confiabilidade. **Nunca** encadeie comandos `gsheets` com `&&`.

1. **1 leitura inicial** das últimas linhas de `Tarefas!A:B` e `Atividades!A:C`.
2. **Gerar todos os JSONs + HTML do Teams localmente em milissegundos:**
   ```bash
   python3 ~/ai-factory/skills/monitor-tarefas-sysaid/scripts/gerar-payloads.py \
     --input <scratch>/spec.json \
     --out-dir <scratch>/payloads
   ```
   O script valida automaticamente: jornada `08:00–17:00`, proibição de almoço `12:00–13:00`, horas redondas, fins de semana, feriados 2026 e valores de dropdown (`" Pendente"`).
3. **Passo 1 — preparar molde e formatação (`1 raw-batch`):**
   ```bash
   gsheets mutate raw-batch 1Vxljabuwks5ScY-vXbDkNyewsEbazIGYB3dEeSvALWc \
     -f <scratch>/payloads/raw_batch_prepare.json
   ```
4. **Passo 2 — executar os chunks `batch_write_*.json` em chamadas paralelas separadas:**
   ```bash
   gsheets mutate batch 1Vxljabuwks5ScY-vXbDkNyewsEbazIGYB3dEeSvALWc -f <scratch>/payloads/batch_write_01.json
   gsheets mutate batch 1Vxljabuwks5ScY-vXbDkNyewsEbazIGYB3dEeSvALWc -f <scratch>/payloads/batch_write_02.json
   # ... (rodar em paralelo!)
   ```
5. **Passo 3 — verificação rápida (`readonly read` em paralelo):** conferir as novas linhas em `Tarefas` (incluindo fórmulas `N`, `Q`, `R`) e `Atividades`.
