# Estrutura Organizacional da Fiocruz e INCQS (Unidade, Departamento e Setor)

Referência institucional consolidada para modelagem de dados, definição de Entidades, Localizações, Grupos, Formulários e cadastros de sistemas (GLPI ServiceDesk, plugins próprios como `incqsequip` e relatórios gerenciais) no contexto da **Fundação Oswaldo Cruz (Fiocruz)** e do **INCQS**.

---

## 1. Hierarquia Organizacional (Macro → Micro)

```text
Fiocruz (Instituição / Presidência)
 └── Unidade (Unidade Técnico-Científica, de Apoio ou Administrativa)
      └── Departamento / Coordenação / Vice-Diretoria
           └── Laboratório / Serviço / Setor (célula operacional/técnica)
```

---

## 2. Definições e Exemplos Reais

### A. Unidade
- **Definição:** grande órgão ou instituto integrante da Fiocruz, com **direção própria, missão institucional definida e autonomia técnico-administrativa/orçamentária**. Em analogia ao setor privado, equivale a uma *unidade de negócios* ou *instituto/filial estratégica*.
- **Exemplos na Fiocruz:**
  - **Unidades Técnico-Científicas:** **INCQS** (*Instituto Nacional de Controle de Qualidade em Saúde*), **IOC**, **ENSP**, **Bio-Manguinhos**, **Farmanguinhos**, **INI**, **IFF**, **ICICT**, **COC**, **EPSJV**.
  - **Unidades Técnico-Administrativas / Apoio:** **Cogetic**, **Cogic**, **Cogepe**, **Cogead**, **Cogeplan**.

### B. Departamento
- **Definição:** subdivisão intermediária **dentro de uma Unidade**, responsável por agrupar laboratórios, equipes ou serviços com afinidade técnico-científica ou administrativa, sob uma chefia de departamento.
- **Exemplos no INCQS:**
  - **Departamentos Técnico-Científicos:** **DI** (*Departamento de Imunologia*), **DQ** (*Departamento de Química*), **DM** (*Departamento de Microbiologia*), **DFT** (*Departamento de Farmacologia e Toxicologia*).
  - **Estruturas equivalentes de gestão/apoio no organograma:** **Serviços** e **Coordenações** (ex.: **SGT**, **SGTI**, **CRA**, **LABMET**, **CiBio**, **ATPI**).

### C. Setor
- **Definição:** menor divisão operacional ou técnica **dentro de um Departamento, Laboratório ou Serviço**, focada na execução de uma rotina, bancada, ensaio ou frente de atendimento específica no dia a dia.
- **Exemplos no INCQS:**
  - **Área laboratorial:** recortes técnicos específicos dentro de um departamento/laboratório — ex.: **LSH** (*Laboratório/Setor de Sangue e Hemoderivados*, dentro do **DI**).
  - **Área de TI e Operações:** **Desenvolvimento**, **Suporte** e **Infraestrutura** (dentro do **SGTI**); **Manutenção** e **Monitoramento** (operações).

---

## 3. Tabela Comparativa Rápida

| Nível | Escopo | Papel Principal | Exemplos (Fiocruz / INCQS) |
| :--- | :--- | :--- | :--- |
| **Unidade** | Macro (Instituto / Órgão) | Direção, estratégia, orçamento e missão institucional | `INCQS`, `IOC`, `Bio-Manguinhos`, `ENSP`, `INI` |
| **Departamento** | Intermediário (Área) | Gestão de um conjunto de laboratórios ou equipes correlatas | `DI`, `DQ`, `DM`, `DFT` *(e serviços equivalentes como `SGTI`, `SGT`, `CRA`, `LABMET`)* |
| **Setor** | Micro (Célula operacional) | Execução de rotinas, bancadas, ensaios ou frentes de serviço | `LSH`, `Desenvolvimento`, `Suporte`, `Infraestrutura`, `Manutenção`, `Monitoramento` |

---

## 4. Mapeamento Prático para Sistemas e GLPI ServiceDesk

Ao modelar novos módulos, relatórios, formulários ou permissões no ServiceDesk INCQS:

1. **Árvore de Entidades GLPI (`glpi_entities`):**
   - Raiz (`0`): `FIOCRUZ` (Instituição)
   - Nível 1 (`1`): `INCQS` (Unidade)
   - Nível 2: macroáreas/serviços de atendimento (`CRA`, `LABMET`, `CiBio`, `SGT`, `SGTI`, `ATPI`)
   - Nível 3: setores/frentes operacionais (ex.: `SGTI > Desenvolvimento`, `SGTI > Suporte`, `SGTI > Infraestrutura`).
2. **Localização Física e Inventário de Equipamentos (`incqsequip` / `glpi_plugin_equip_equipamentos`):**
   - Hierarquia lógica de campos: **`Departamento`** (`DI`, `DQ`, `DM`, `DFT`) → **`Laboratório`** (ex.: `LABORATÓRIO DE SANGUE E HEMODERIVADOS`) → **`Setor`** (`LSH`) → **`Bloco`** → **`Sala`**.
3. **Boas práticas de nomenclatura em cadastros e formulários:**
   - Evitar usar *Unidade*, *Departamento* e *Setor* como sinônimos em rótulos de tela, colunas de banco ou relatórios; respeitar sempre o nível hierárquico acima para preservar consistência entre ServiceDesk, inventário de equipamentos, AD/LDAP e indicadores gerenciais.
