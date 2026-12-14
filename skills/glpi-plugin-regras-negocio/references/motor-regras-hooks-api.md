# Motor de Regras, Hooks, Forms/Fields e API v3 (GLPI 12.0.3+)

---

## 1. Arquitetura Desacoplada: Hook Fino → Serviço de Domínio

Nunca concentrar lógica complexa de negócio dentro de `setup.php` ou `hook.php`. Seguir sempre:

```text
$PLUGIN_HOOKS[Hooks::PRE_ITEM_ADD]
   └── Hook/TicketHooks::preItemAdd(Ticket $item)
          └── Service/RuleEngineService::evaluate(Ticket $item, string $event)
                 ├── Carrega regras ativas da Entidade + ancestrais recursivos
                 ├── Avalia condições com parâmetros JSON validados
                 ├── Aplica mutações, bloqueios ou enfileira ações idempotentes
                 └── Registra auditoria técnica (sem PII/segredos)
```

---

## 2. Gatilhos Principais e Comportamento Seguro

| Gatilho (`Glpi\Plugin\Hooks`) | Quando usar | Cuidados críticos |
| :--- | :--- | :--- |
| `PRE_ITEM_ADD` / `PRE_ITEM_UPDATE` | **Validações bloqueantes** e enriquecimento de campos antes de gravar no banco. | Para bloquear gravação: definir `$item->input = false;` e informar motivo claro via `Session::addMessageAfterRedirect($msg, false, ERROR)`. Sempre verificar se `$item->input` já é `false` ou vazio. |
| `ITEM_ADD` / `ITEM_UPDATE` | **Efeitos colaterais pós-gravação** (criar tarefa, vínculo, notificação, preencher campo auxiliar, disparar integração). | **Idempotência obrigatória:** prevenir loops infinitos quando o hook atualizar o próprio item ou disparar novo `update()` (usar flag de guarda/reentrância ou tabela de controle de execução). |
| `PRE_ITEM_PURGE` / `ITEM_PURGE` | Impedir exclusão indevida ou limpar vínculos em tabelas auxiliares do plugin. | Nunca deixar registros órfãos em tabelas do plugin. |
| `CronTask` (Ação Automática) | Regras assíncronas, escalonamentos de SLA customizados, sincronizações periódicas e retries de integração. | Registrar via `CronTask::register(MyTask::class, 'myaction', DAY_TIMESTAMP, [...])` em `hook.php`; processar em lotes com limite e retornar contagem de itens processados (`$task->addVolume(...)`). |

---

## 3. Integração com Módulo Nativo Forms e Plugin Fields

1. **Módulo Nativo Forms (`Glpi\Form\*`):**
   - Quando um formulário nativo gera um `Ticket` (ou `Change`/`Problem`), o chamado passa normalmente pelos hooks `PRE_ITEM_ADD` e `ITEM_ADD` de `Ticket`.
   - Antes de depender de classes internas de `src/Glpi/Form/`, inspecionar as interfaces oficiais instaladas em `/var/www/html/servicedesk_prd/src/Glpi/Form/` (ex.: `QuestionTypeInterface`, `FormDestination`, `FormAccessControlManager`).
2. **Plugin Fields (`1.25.1+`):**
   - Verificar primeiro se `Plugin::isPluginActive('fields')` retorna `true` antes de interagir com tabelas/classes do Fields.
   - Consultar os containers e nomes reais de tabelas/colunas via `glpi_plugin_fields_containers` e `glpi_plugin_fields_fields` (ou APIs `PluginFieldsContainer` / `PluginFieldsField` instaladas), evitando nomes de tabelas dinâmicas hardcoded sem checagem `$DB->tableExists()`.
   - Garantir que o plugin não quebre se o Fields estiver temporariamente desativado.

---

## 4. Resolução de Regras por Entidade com Herança (`is_recursive`)

Ao buscar regras aplicáveis a um item da entidade `$entities_id`:
1. Consultar com `$DB->request([...])` filtrando `is_active = 1`, `is_deleted = 0` e `getEntitiesRestrictCriteria($table, 'entities_id', $entities_id, true)`.
2. Definir explicitamente a política de precedência quando houver regra na Entidade filha **e** regra recursiva na Entidade pai:
   - **Sobrescrita específica:** regra definida diretamente em `$entities_id` (ex.: `LABMET`) tem precedência sobre regra recursiva herdada de `INCQS` ou `FIOCRUZ`.
   - **Ordenação determinística:** ordenar por especificidade da entidade + `priority ASC` + `id ASC`.
3. Toda regra deve aceitar desligamento instantâneo via `is_active = 0` no cadastro (Feature Flag por departamento).

---

## 5. Integrações Externas: High-Level API v3 e Proteção SSRF

- **Consumindo o GLPI externamente:** priorizar a **High-Level API v3** (`/api.php/v3.0` + header `GLPI-API-Version: 3.0`), respeitando OAuth2/tokens e nunca expondo credenciais em código ou logs.
- **Plugin chamando serviços internos (cURL / HTTP):**
  - No GLPI 12, requisições de saída para endereços privados/rede interna (ex.: APIs internas do INCQS/Fiocruz) são **bloqueadas por padrão pela proteção SSRF**.
  - Documentar no `README.md` do plugin exatamente quais hosts/faixas precisam ser autorizados na configuração de segurança do GLPI 12 e sempre usar timeouts curtos, validação TLS e tratamento de erro gracioso (nunca travar a abertura de chamado se um sistema externo estiver fora do ar).
