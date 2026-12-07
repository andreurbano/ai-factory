# Personalização da Identidade Visual por Entidade com CSS

> **Princípio arquitetural:** usar primeiro o mecanismo **nativo** do GLPI por Entidade; evoluir para um **plugin próprio de identidade visual** somente quando os requisitos ultrapassarem o que o CSS nativo cobre (ex.: tela administrativa amigável de paleta/logo por departamento, upload controlado de assets por Entidade ou herança customizada de temas).

---

## 1. Abordagem 1 (Preferencial): CSS Nativo por Entidade (`custom_css_code`)

O GLPI (séries 10, 11 e 12) oferece personalização nativa por Entidade sem depender de plugins pagos (como *Branding*) e sem alterar arquivos do core:

- **Onde fica na interface:** `Administração > Entidades > [Entidade] > Personalização de UI` (*UI Customization*).
- **Onde fica no banco:** coluna `custom_css_code` (e flag de habilitação/herança `enable_custom_css`) na tabela `glpi_entities`.
- **Framework CSS do GLPI:** **Tabler UI** — permite sobrescrever tokens globais de cor e tipografia via variáveis `:root` (`--tblr-*`), mantendo consistência com o layout oficial.

### Exemplo Limpo com Variáveis Tabler (Escopo da Entidade)
```css
/* Identidade visual — Entidade Exemplo (confirmar seletores no DevTools da 12.0.3) */
:root {
  --tblr-primary: #0054a6;
  --tblr-primary-rgb: 0, 84, 166;
  --tblr-link-color: #0054a6;
}

.navbar-vertical,
header.navbar {
  border-bottom: 2px solid var(--tblr-primary);
}
```

### Cuidados com o Nativo
- **Herança na árvore de Entidades:** estilos definidos em uma Entidade pai podem herdar para filhas; confirmar a opção de herança na aba *Personalização de UI* para não afetar outros departamentos.
- **Cache:** após alterar `custom_css_code`, limpar o cache do GLPI (`php bin/console cache:clear`) e forçar recarregamento no navegador (Ctrl+F5) para validar.

---

## 2. Abordagem 2: Plugin Próprio de Identidade Visual por Entidade

Use quando a empresa precisa de:
- Gestão centralizada por departamento (cor primária, secundária, logo, favicon) via aba própria na tela da **Entidade** sem que gestores precisem escrever CSS manualmente.
- Resolução automática de **herança na árvore de entidades** (se a Entidade filha não tem tema próprio, sobe pelos ancestrais até encontrar uma configuração ativa).
- Versionamento de folhas de estilo em repositório Git com cache-busting (`?v=<mtime>`).

### Estrutura Recomendada (Padrão GLPI 12 / PSR-4)
```text
plugins/entitybranding/
├── setup.php                 # registro de hooks e compatibilidade GLPI 12 / PHP 8.3+
├── hook.php                  # install / upgrade / uninstall (tabela + ProfileRight)
├── composer.json             # autoload PSR-4: GlpiPlugin\Entitybranding\
├── src/
│   ├── Config.php            # CommonDBTM por entidade (entities_id, is_recursive, cores, logo)
│   └── ThemeInjector.php     # resolve herança de entidade e injeta classe/variáveis CSS
├── templates/                # Twig para aba "Identidade Visual" na Entidade
└── public/
    └── css/
        ├── base.css          # usa exclusivamente variáveis CSS (:root)
        └── entities/         # opcional: overrides versionados por código/slug
```

### Estratégia de Injeção Segura
1. **Confirmar os hooks exatos na 12.0.3** (`PLUGIN_HOOKS['add_css']` / hooks de layout no código em `src/`).
2. Ler a Entidade ativa da sessão (`$_SESSION['glpiactive_entity']`) e resolver a configuração efetiva com herança de ancestrais.
3. Aplicar uma classe identificadora da entidade (ex.: `entity-theme-12`) ou variáveis CSS geradas com valores **estritamente validados**:
   - **Cores:** validar por regex estrita (`^#[0-9a-fA-F]{6}$`).
   - **Logos/Imagens:** aceitar apenas arquivos armazenados em diretório controlado (sem URLs externas arbitrárias e sem `url(javascript:...)`).
   - **Nunca** gravar ou injetar CSS livre digitado por usuário comum sem sanitização e restrição de Perfil administrativo (previne CSS injection / exfiltração de dados).

---

## 3. Regras de Ouro de CSS no GLPI
1. **CSS nunca é barreira de segurança:** nunca use `display: none` para "proibir" ações ou ocultar dados sigilosos — bloqueie sempre via **Perfil** (`ProfileRight`) ou regra no servidor PHP.
2. **Seletores estáveis e específicos:** confirmar sempre no DevTools da versão `12.0.3`; evitar depender de classes dinâmicas ou posições frágeis (`nth-child`).
3. **Evitar `!important` em excesso:** usar apenas quando houver conflito real de especificidade com o CSS compilado do Tabler, sempre documentando o motivo em comentário.
4. **Matriz obrigatória de testes visuais:**
   - Tela de login (se customizada), barra superior, menu lateral, listas/tabelas, formulário de chamado, módulo nativo **Forms**, abas do **Fields**, modais, **modo escuro** e telas estreitas/responsivas.
   - **Troca dinâmica de Entidade na mesma sessão:** validar se o tema atualiza imediatamente ao alternar entre dois departamentos diferentes.
5. **Documentação:** registrar para cada regra CSS: *finalidade, Entidade(s) afetadas, seletor, telas impactadas e procedimento de reversão*.
