# Personalização da Identidade Visual por Entidade com CSS (GLPI 12.0.3+)

> **Princípio arquitetural:** usar primeiro o mecanismo nativo `glpi_entities.custom_css_code`; evoluir para plugin próprio somente se houver necessidade de painel administrativo de temas/upload de assets por departamento (nesse caso, usar a skill `glpi-plugin-regras-negocio`).

---

## 1. Mecanismo Nativo por Entidade (`custom_css_code`)

- **Interface:** `Administração > Entidades > [Entidade] > Personalização de UI`.
- **Banco:** colunas `enable_custom_css` (`1` próprio, `-2` herdar do pai) e `custom_css_code` na tabela `glpi_entities`.
- **Páginas anônimas (login):** aplicam o CSS da **Entidade raiz (`id = 0`, `FIOCRUZ`)**.
- **Framework CSS:** **Tabler UI** — priorizar tokens `:root` (`--tblr-primary`, `--tblr-body-bg`, `--tblr-body-color`, `--tblr-card-bg`, etc.).

### Paletas Oficiais das Entidades INCQS

| Entidade | Fundo / Menu | Texto | Primária (Hover) | Card → Hover |
| :--- | :--- | :--- | :--- | :--- |
| **CRA** | `#f4ebd7` | `#76320d` | `#fec95c` (`#e5b553`) | `#fbf6ec` → `#f2e5c8` |
| **LABMET** | `#f7ecec` | `#742c38` | `#cc3121` (`#a92619`) | `#fcf7f7` → `#f1dada` |
| **CiBio** | `#ebf4f5` | `#182e53` | `#00858c` (`#006b71`) | `#f5fafa` → `#d9ecee` |
| **SGT** | `#efeaf6` | `#3d2a63` | `#7a62a8` (`#654e92`) | `#f8f5fc` → `#e4dcf2` |
| **SGTI** | `#edf5ef` | `#264e3a` | `#6ca078` (`#538760`) | `#f6fbf7` → `#dcece0` |
| **ATPI** | `#f7eef2` | `#7a284e` | `#d07c96` (`#7a284e`) | `#fcf7f9` → `#f1dce4` |

---

## 2. Cuidados Específicos do GLPI 12.0.3+

1. **Seletores do Formcreator obsoletos:** regras antigas para `#plugin_formcreator_*` e `.plugin_formcreator_formTile` não atuam no módulo nativo **Forms**; validar os novos seletores no DevTools (ou via `chrome-devtools` MCP) antes de atualizar o CSS.
2. **Portabilidade de URLs entre Apache local e Nginx Docker:**
   - Localmente o ServiceDesk roda em `/servicedesk_prd/`; no container `dv-servicedesk` roda na raiz `/`.
   - Ao gerar scripts de CSS, parametrizar `${GLPI_ROOT_DOC}` e lembrar que o script `091` reescreve `/servicedesk_prd/pics/` → `/pics/` ao publicar no ambiente containerizado.
3. **Sanitização (`strip_tags`):** evitar caracteres `<` e `>` soltos no `custom_css_code` (inclusive em seletores `>` que possam ser interpretados incorretamente se mal escapados).
4. **Invalidação obrigatória de cache:** após atualizar `custom_css_code` no banco, executar `sudo -u www-data /usr/bin/php8.3 "$GLPI_DIR/bin/console" cache:clear` e validar com `Ctrl+F5` ou `curl`.
5. **Segurança:** CSS **nunca** é controle de acesso. Jamais usar `display: none` como barreira de segurança — restringir sempre via Perfil (`ProfileRight`) ou backend PHP.
6. **Matriz de teste visual:** tela de login, barra superior, sidebar expandida e recolhida, listas, chamado, módulo nativo **Forms**, abas do **Fields**, modais, modo escuro e troca dinâmica de Entidade na mesma sessão.
