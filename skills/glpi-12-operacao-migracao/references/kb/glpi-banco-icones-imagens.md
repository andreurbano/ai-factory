# Banco de Ícones e Imagens por Temas — GLPI 12.0.3+ (ServiceDesk INCQS)

Fonte única da verdade para reutilizar, catalogar e gerar novos **ícones SVG** (para o Catálogo de Serviços, Categorias e Formulários nativos do GLPI 12) e **imagens institucionais** (logos e favicon) com consistência visual entre departamentos do INCQS.

---

## 1. Banco de Ícones SVG por Tema (`~/ai-factory/assets/glpi-icons/`)

Todos os ícones abaixo estão versionados em `~/ai-factory/assets/glpi-icons/<tema>/` (formato SVG vetorial `100×100`, pronto para uso nativo no `Glpi\UI\IllustrationManager`):

### Tema: `laboratorio-saude`
| Arquivo | Uso / Entidade | Conceito Visual | Paleta (Fundo / Borda / Primária / Traço) |
| :--- | :--- | :--- | :--- |
| `laboratorio-saude/incqs-cra.svg` | **CRA** (Central de Recolhimento de Amostras) | Rack de tubos de ensaio + check de recebimento | `#f4ebd7` / `#e8d6b0` / `#fec95c` / `#76320d` |
| `laboratorio-saude/incqs-cra-exame-amostra.svg` | **CRA — Exame e Amostra** | Frasco Erlenmeyer + tubo de amostra (triagem/exame) | `#f4ebd7` / `#e8d6b0` / `#fec95c` / `#76320d` |
| `laboratorio-saude/incqs-cibio.svg` | **CiBio** (Comissão Interna de Biossegurança) | Escudo de proteção + símbolo de biossegurança | `#ebf4f5` / `#cde6e8` / `#00858c` / `#182e53` |
| `laboratorio-saude/incqs-labmet.svg` | **LABMET** (Laboratório de Metrologia) | Balança de precisão / calibração com escala | `#f7ecec` / `#eed3d5` / `#cc3121` / `#742c38` |

### Tema: `atendimento-formularios`
| Arquivo | Uso / Entidade | Conceito Visual | Paleta (Fundo / Borda / Primária / Traço) |
| :--- | :--- | :--- | :--- |
| `atendimento-formularios/incqs-cra-ajuda.svg` | **CRA — Ajuda** (Busca/Entrega, Dúvida, Erro, Rastreio) | Interrogação de ajuda + lupa de rastreio | `#f4ebd7` / `#e8d6b0` / `#fec95c` / `#76320d` |
| `atendimento-formularios/incqs-cra-compromisso.svg` | **CRA — Compromisso** (Capacitação, Reunião, Visitação) | Calendário + relógio de agendamento | `#f4ebd7` / `#e8d6b0` / `#fec95c` / `#76320d` |
| `atendimento-formularios/incqs-cra-demanda.svg` | **CRA — Demanda** (Aviso, Projeto, Relatório, Inclusões) | Documento de solicitação + badge `+` | `#f4ebd7` / `#e8d6b0` / `#fec95c` / `#76320d` |
| `atendimento-formularios/incqs-cra-fluxo.svg` | **CRA — Fluxo** (Fluxo Lab, Permissão, IP, GALxGAL) | Fluxograma de nós conectados com setas | `#f4ebd7` / `#e8d6b0` / `#fec95c` / `#76320d` |
| `atendimento-formularios/incqs-cra-produtos.svg` | **CRA — Produtos** (Chefia, Gerências, Núcleos Técnicos) | Cubo/pacote de produto + selo de aprovação | `#f4ebd7` / `#e8d6b0` / `#fec95c` / `#76320d` |

### Tema: `gestao-projetos`
| Arquivo | Uso / Entidade | Conceito Visual | Paleta (Fundo / Borda / Primária / Traço) |
| :--- | :--- | :--- | :--- |
| `gestao-projetos/incqs-atpi.svg` | **ATPI** (Assistência Técnica de Projetos Institucionais) | Prancheta de projetos/cronograma Gantt + check | `#f7eef2` / `#eed3de` / `#d07c96` / `#7a284e` |

### Tema: `institucional-pessoas`
| Arquivo | Uso / Entidade | Conceito Visual | Paleta (Fundo / Borda / Primária / Traço) |
| :--- | :--- | :--- | :--- |
| `institucional-pessoas/incqs-incqs.svg` | **INCQS** (Categoria Raiz Institucional) | Fachada institucional / prédio de qualidade | `#f4ebd7` / `#e8d6b0` / `#fec95c` / `#76320d` |
| `institucional-pessoas/incqs-sgt.svg` | **SGT** (Serviço de Gestão do Trabalho) | Equipe / gestão de pessoas + crachá | `#efeaf6` / `#ddd4ee` / `#7a62a8` / `#3d2a63` |
| `institucional-pessoas/incqs-cra-usuario-unidade.svg` | **CRA — Usuário e Unidade** (Criação/Inativação/Reset) | Cartão de usuário/unidade + chave de senha | `#f4ebd7` / `#e8d6b0` / `#fec95c` / `#76320d` |

### Tema: `tecnologia-informacao`
| Arquivo | Uso / Entidade | Conceito Visual | Paleta (Fundo / Borda / Primária / Traço) |
| :--- | :--- | :--- | :--- |
| `tecnologia-informacao/incqs-sgti.svg` | **SGTI** (Serviço de Gestão de TI) | Monitor de TI + código `</>` + engrenagem | `#edf5ef` / `#d4e7d9` / `#6ca078` / `#264e3a` |
| `tecnologia-informacao/incqs-desenvolvimento.svg` | **Desenvolvimento** (Setor de Desenvolvimento) | Janela de código fonte `</>` | `#edf5ef` / `#d4e7d9` / `#6ca078` / `#264e3a` |
| `tecnologia-informacao/incqs-suporte.svg` | **Suporte** (Setor de Suporte) | Headset de atendimento técnico | `#edf5ef` / `#d4e7d9` / `#6ca078` / `#264e3a` |
| `tecnologia-informacao/incqs-infraestrutura.svg` | **Infraestrutura** (Setor de Infraestrutura) | Rack de servidores empilhados com LEDs | `#edf5ef` / `#d4e7d9` / `#6ca078` / `#264e3a` |

### Tema: `manutencao-operacoes`
| Arquivo | Uso / Entidade | Conceito Visual | Paleta (Fundo / Borda / Primária / Traço) |
| :--- | :--- | :--- | :--- |
| `manutencao-operacoes/incqs-manutencao.svg` | **Manutenção** (Setor de Manutenção) | Engrenagem + chave inglesa | `#fef3c7` / `#f3d69b` / `#d97706` / `#76320d` |
| `manutencao-operacoes/incqs-monitoramento.svg` | **Monitoramento** (Setor de Monitoramento) | Tela com onda/pulso de telemetria | `#fef3c7` / `#f3d69b` / `#d97706` / `#76320d` |

---

## 2. Como os Ícones Foram Gerados (Especificação Técnica Padrão)

Para que novos ícones de formulários e categorias mantenham **100% de harmonia visual** com os existentes (e permaneçam leves, nítidos em telas Retina/HiDPI e versionáveis em Git como texto):

1. **Canvas e proporção:** `viewBox="0 0 100 100" width="100" height="100" fill="none"` (o `service_catalog_item.html.twig` do GLPI 12 renderiza ilustrações exatamente em `100px × 100px`).
2. **Base arredondada (card badge):** sempre iniciar com:
   ```xml
   <rect x="6" y="6" width="88" height="88" rx="22" fill="<FUNDO_PASTEL>" stroke="<BORDA_PASTEL>" stroke-width="2"/>
   ```
3. **Sistema de 4 cores por Entidade/Tema:**
   - **Fundo do badge (`fill`):** `--tblr-body-bg` da Entidade (ex.: `#edf5ef` na SGTI).
   - **Borda do badge (`stroke`):** tom pastel intermediário (cabeçalho de seção da Entidade).
   - **Destaque / acento:** `--tblr-primary` da Entidade (ex.: `#6ca078`, `#00858c`, `#cc3121`, `#fec95c`).
   - **Traço principal:** `--tblr-body-color` da Entidade (ex.: `#264e3a`, `#182e53`, `#742c38`, `#76320d`), espessura `2.2` a `3.0`, com `stroke-linecap="round"` e `stroke-linejoin="round"`.
   - **Preenchimento interno de contraste:** `#ffffff` nos elementos em primeiro plano.
4. **Nomenclatura estrita:** `incqs-<slug-kebab-case>.svg` (apenas `[a-z0-9_.-]`, sem espaços nem acentos, para compatibilidade com a rota Symfony `/UI/Illustration/CustomIllustration/{id}`).
5. **Validação obrigatória antes de publicar:**
   - Checar XML bem-formado com `python3 -c 'import xml.etree.ElementTree as ET; ET.parse("arquivo.svg")'`.
   - Sem `<script>`, sem links externos (`xlink:href="http..."`) e sem fontes externas embutidas.

---

## 3. Como Aplicar Ícones Nativamente no GLPI 12 (`IllustrationManager`)

O GLPI 12.0.3+ possui suporte nativo a ilustrações customizadas via `Glpi\UI\IllustrationManager` e `CustomIllustrationController`:

1. **Diretório físico obrigatório:** `<GLPI_DIR>/files/_pictures/illustrations/<arquivo>.svg` (dono `www-data:www-data`, permissão `644`).
2. **Valor gravado no banco (prefixo `custom:`):**
   - **Categorias do Catálogo de Serviços:** coluna `glpi_forms_categories.illustration` = `'custom:incqs-<slug>.svg'`.
   - **Formulários individuais (Forms nativo):** coluna `glpi_forms_forms.illustration` = `'custom:incqs-<slug>.svg'` (confirmar coluna com `DESCRIBE glpi_forms_forms;` antes de `UPDATE`).
3. **Rota servida automaticamente pelo core:** `/UI/Illustration/CustomIllustration/<arquivo>.svg` (com `ETag`, `Last-Modified` e `Cache-Control: private, immutable`).
4. **Limpeza de cache:** rodar `sudo -u www-data /usr/bin/php8.3 "$GLPI_DIR/bin/console" cache:clear` após alterações via SQL.
5. **Automação no projeto:** o script `006.04-AplicarIconesCatalogoServicos.sh` aplica automaticamente o conjunto completo a partir de `img/illustrations/`.
6. **Geração sob demanda:** use o slash command **`/novo-icone-glpi`** para criar um novo ícone, armazená-lo no tema correspondente de `~/ai-factory/assets/glpi-icons/`, atualizar este catálogo e aplicá-lo ao formulário/categoria desejada.

---

## 4. Imagens Institucionais do ServiceDesk (`public/pics/`)

No **GLPI 12.0.3+**, os assets estáticos de `pics/` ficam obrigatoriamente em **`<GLPI_DIR>/public/pics/`** (não existe mais `pics/` na raiz):

| Asset em `public/pics/` | Finalidade |
| :--- | :--- |
| `public/pics/favicon.ico` | Favicon institucional INCQS (544 bytes, substitui o padrão de 4286 bytes do core) |
| `public/pics/logos/logo_incqs_service_desk_C_pequeno.png` | Logo principal da tela de login e menu padrão |
| `public/pics/logos/logos-fiocruz-sus35.png` | Assinatura FIOCRUZ + SUS 35 anos (exibida no rodapé do card de login via `glpi_configs.text_login`) |
| `public/pics/logos/servicedesk_logo_menu_recolhido.png` | Logo padrão da sidebar recolhida (`60×39`) |
| `public/pics/logos/logo_incqs_menor_cra_1782px.png` | Logo da Entidade **CRA** (`180×79`) |
| `public/pics/logos/logo_incqs_menor_labmet_1782px.png` | Logo da Entidade **LABMET** (`180×75`) |
| `public/pics/logos/logo_incqs_menor_cibio_1782px.png` + `logo_incqs_menor_cibio_recolhido.png` | Logo da Entidade **CiBio** (expandido `180×79` e recolhido retina `64×28`) |
| `public/pics/logos/logo_incqs_menor_sgt_violeta_1782px.png` | Logo da Entidade **SGT** (`180×79`) |
| `public/pics/logos/logo_incqs_menor_sgti_verde_1782px.png` | Logo da Entidade **SGTI** (`180×79`) |
| `public/pics/logos/logo_incqs_menor_atpi_rosa_1782px.png` | Logo da Entidade **ATPI** (`180×79`) |
| `public/pics/fiocruz/*` | Imagens complementares institucionais preservadas da 10.0.28 |
