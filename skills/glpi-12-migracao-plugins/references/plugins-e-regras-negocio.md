# Desenvolvimento de Plugins GLPI 12 e Regras de Negócio por Entidade

> **Antes de escrever código:** confirmar no código-fonte instalado do GLPI 12.0.3 (`src/`) e na documentação oficial de desenvolvedores as assinaturas exatas de hooks, rotas, controllers e métodos herdados de `CommonDBTM`/`CommonGLPI` (tipagem nativa PHP 8.3+ é estrita no GLPI 12).

---

## 1. Estrutura Moderna de Plugin (GLPI 12 / PSR-4 / Twig)

```text
plugins/myplugin/
├── setup.php                 # versão, requisitos (GLPI 12 / PHP 8.3+), registro de hooks
├── hook.php                  # install / upgrade (Migration) / uninstall
├── composer.json             # autoload PSR-4 ("GlpiPlugin\\Myplugin\\": "src/") + deps próprias
├── src/                      # classes de domínio, modelos (CommonDBTM), serviços e regras
│   ├── Config.php            # configuração por Entidade (entities_id, is_recursive, json)
│   ├── Profile.php           # aba de direitos do plugin no cadastro de Perfil
│   └── Service/
│       └── BusinessRuleService.php
├── front/                    # endpoints / controladores (conforme roteamento da 12.0.x)
├── ajax/                     # endpoints JSON (Session::checkLoginUser() + checkRight())
├── templates/                # templates Twig (.html.twig)
├── public/                   # assets públicos (css/, js/, img/)
├── locales/                  # traduções (.pot / .po / .mo)
└── tests/                    # testes unitários e funcionais
```

### Esqueleto Base de `setup.php` (PHP 8.3+ / GLPI 12)
```php
<?php

declare(strict_types=1);

define('PLUGIN_MYPLUGIN_VERSION', '1.0.0');
define('PLUGIN_MYPLUGIN_MIN_GLPI', '12.0.0');
define('PLUGIN_MYPLUGIN_MAX_GLPI', '12.0.99');

function plugin_init_myplugin(): void
{
    global $PLUGIN_HOOKS;

    // Confirmar convenção exata de hooks na versão 12.0.3 instalada
    $PLUGIN_HOOKS['csrf_compliant']['myplugin'] = true;

    if (Session::getLoginUserID()) {
        // Registrar abas, menus, hooks de item e assets somente quando necessário
    }
}

function plugin_version_myplugin(): array
{
    return [
        'name'         => 'My Plugin',
        'version'      => PLUGIN_MYPLUGIN_VERSION,
        'author'       => 'Equipe de Desenvolvimento',
        'license'      => 'GPLv3+',
        'requirements' => [
            'glpi' => [
                'min' => PLUGIN_MYPLUGIN_MIN_GLPI,
                'max' => PLUGIN_MYPLUGIN_MAX_GLPI,
            ],
            'php' => [
                'min' => '8.3',
            ],
        ],
    ];
}
```

### Cuidados Específicos do GLPI 12 no Código PHP
- **Tipos nativos estritos:** respeitar exatamente os tipos de parâmetros e retorno ao sobrescrever métodos de `CommonGLPI` / `CommonDBTM`. Lembrar que `Session::haveRight()` retorna estritamente `bool`.
- **Dependências removidas do core:** se precisar de cliente HTTP ou CSV, incluir via `composer.json` do próprio plugin (não assumir `Guzzle` ou `league/csv` disponíveis no core).
- **CSRF no GLPI 12:** acompanhar a validação nativa baseada em headers do navegador adotada pelo GLPI 12; evitar gambiarras manuais com `_glpi_csrf_token`.
- **Migrations versionadas:** usar a classe oficial `Migration` em `hook.php` para criar/alterar tabelas de forma idempotente; documentar no `uninstall` o que é removido (tabelas, `ProfileRight`, configs) e o que, se aplicável, precisa de backup prévio.
- **Integrações externas:** para novos consumidores REST, usar a **High-Level API v3** (`/api.php/v3.0` + header `GLPI-API-Version`) e lembrar que chamadas cURL de saída para a rede local são bloqueadas por padrão (SSRF) até serem autorizadas.

---

## 2. Modelagem Multi-Entidade (Departamentos) e Permissões

1. **Escopo por Entidade:**
   - Classes persistidas estendem `CommonDBTM` com colunas `entities_id` e `is_recursive` e habilitam atribuição de entidade (`isEntityAssign()`).
   - Sempre considerar a **herança na árvore de entidades**: quando um departamento (entidade filha) não possuir configuração explícita, decidir explicitamente se herda da entidade pai (`getAncestorsOf`) ou se fica inativo.
2. **Direitos por Perfil:**
   - Registrar direitos próprios via `ProfileRight` na instalação (`hook.php`).
   - Expor aba de permissões no cadastro de **Perfis**.
   - Validar `Session::checkRight(...)` no servidor em **todas** as páginas, ações POST e endpoints `ajax/`.

---

## 3. Engenharia de Regras de Negócio por Entidade

Antes de programar uma regra em plugin, percorrer esta sequência:
1. **Motor de Regras Nativo primeiro:** verificar se *Administração > Regras* (regras de negócio para chamados, SLAs, atribuições, aprovações) já atende 100% da demanda.
2. **Especificar a regra de forma verificável:**
   - **Atores:** quem dispara e quem sofre o efeito (Perfis / Grupos / Entidades).
   - **Gatilho:** onde executa (`pre_item_add`, `item_add`, `pre_item_update`, `item_update`, tarefa agendada `CronTask`, serviço interno ou API).
   - **Condições e Exceções:** quais critérios ativam ou ignoram a regra.
   - **Ações:** mutação de estado, validação/bloqueio (`$item->input = false` + `Session::addMessageAfterRedirect()`), notificação ou integração.
   - **Idempotência e Concorrência:** garantir que disparar o mesmo evento duas vezes não duplique ações, tarefas, notificações ou registros.
   - **Auditoria e Rastreabilidade:** registrar em log técnico/histórico qual regra atuou, em qual Entidade, para qual item e qual foi o resultado (sucesso, rejeição ou erro).
3. **Configurabilidade sem deploy (Feature Flag por Entidade):**
   Permitir ligar/desligar e parametrizar cada regra por departamento via tabela de configuração do plugin:
   ```text
   glpi_plugin_myplugin_entity_rules
     - id
     - entities_id
     - is_recursive
     - rule_code        (identificador estável da regra)
     - parameters       (JSON validado com parâmetros da Entidade)
     - is_active        (liga/desliga sem desinstalar o plugin)
     - date_creation / date_mod
   ```

---

## 4. Segurança e Testes Obrigatórios
- **Zero SQL concatenado:** usar exclusivamente a API de banco do GLPI (`$DB->request()`, `$DB->insert()`, `$DB->update()`, `$DB->delete()`) com parâmetros vinculados.
- **Sanitização e Escaping:** nunca ler `$_REQUEST` cru sem validação; escapar saída em Twig (autoescape ativo); validar propriedade do recurso para evitar **IDOR** entre Entidades distintas.
- **Logs limpos:** usar níveis adequados com contexto (ID do item, Entidade, regra), sem gravar senhas, tokens ou dados pessoais sensíveis.
- **Matriz mínima de testes:**
  1. Entidade com regra ativa → comportamento esperado.
  2. Entidade sem regra → nenhuma interferência colateral.
  3. Entidade filha herdando configuração da pai (`is_recursive = 1` vs `0`).
  4. Perfil sem permissão → bloqueio no servidor (inclusive via chamada direta `ajax/` ou POST).
  5. Ciclo completo do plugin: instalar → ativar → desativar → reativar → desinstalar.
  6. Conferir `files/_log/php-errors.log` e `files/_log/sql-errors.log` zerados.
