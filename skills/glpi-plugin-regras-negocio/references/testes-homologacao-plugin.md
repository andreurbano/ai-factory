# Testes, Auditoria de Segurança e Homologação de Plugins (GLPI 12.0.3+)

---

## 1. Validações Estáticas e de Ciclo de Vida (Obrigatórias)

Antes de qualquer commit ou PR, executar no ambiente local (`/var/www/html/servicedesk_prd`):

```bash
# 1. Verificação de sintaxe PHP 8.3 em todos os arquivos do plugin
find /var/www/html/servicedesk_prd/plugins/<slug> -name '*.php' -not -path '*/vendor/*' -print0 \
  | xargs -0 -n1 /usr/bin/php8.3 -l

# 2. Permissões seguras (sem chmod 777)
sudo chown -R www-data:www-data /var/www/html/servicedesk_prd/plugins/<slug>
sudo find /var/www/html/servicedesk_prd/plugins/<slug> -type d -exec chmod 755 {} +
sudo find /var/www/html/servicedesk_prd/plugins/<slug> -type f -exec chmod 644 {} +

# 3. Ciclo completo CLI no GLPI 12
sudo -u www-data /usr/bin/php8.3 /var/www/html/servicedesk_prd/bin/console plugin:resume_execution --no-interaction
sudo -u www-data /usr/bin/php8.3 /var/www/html/servicedesk_prd/bin/console plugin:install <slug> --force --no-interaction
sudo -u www-data /usr/bin/php8.3 /var/www/html/servicedesk_prd/bin/console plugin:activate <slug> --no-interaction
sudo -u www-data /usr/bin/php8.3 /var/www/html/servicedesk_prd/bin/console cache:clear
```

Testar também a desativação e desinstalação limpa em ambiente de testes (com backup prévio):
```bash
sudo -u www-data /usr/bin/php8.3 /var/www/html/servicedesk_prd/bin/console plugin:deactivate <slug> --no-interaction
sudo -u www-data /usr/bin/php8.3 /var/www/html/servicedesk_prd/bin/console plugin:uninstall <slug> --no-interaction
```

---

## 2. Matriz Mínima de Testes Funcionais e de Segurança

| Cenário | Resultado Esperado |
| :--- | :--- |
| **Entidade com regra ativa** (ex.: `LABMET`) | Regra dispara exatamente conforme especificado; auditoria registrada. |
| **Entidade sem regra** (ex.: `CiBio`) | Nenhum efeito colateral; fluxo padrão do GLPI intacto. |
| **Herança (`is_recursive = 1` vs `0`)** | Regra em `INCQS` com `is_recursive = 1` aplica-se às filhas; com `0` não vaza para filhas. |
| **Feature Flag (`is_active = 0`)** | Desligar a regra na tela de cadastro interrompe o comportamento imediatamente sem desativar o plugin. |
| **Perfil sem permissão** | Menu oculto **e** acesso direto por URL (`front/*.php`, `ajax/*.php`) bloqueado no servidor (HTTP 403 / `Html::displayRightError()`). |
| **Tentativa de IDOR cross-entity** | Usuário da Entidade A tentando editar/ver ID de regra da Entidade B via URL/POST é bloqueado no servidor. |
| **Idempotência de disparo** | Reexecutar atualização no mesmo chamado não duplica tarefas, comentários, registros ou notificações. |
| **Compatibilidade visual / Console** | Validar tela CRUD, abas, modo escuro e ausência de erros JS/HTTP 404/500 no navegador (pode usar `chrome-devtools`). |
| **Logs limpos** | `files/_log/php-errors.log` e `files/_log/sql-errors.log` sem novos warnings/notices/errors. |

---

## 3. Checklist de Promoção DevSecOps INCQS

1. Rodar `/auditar-plugin-glpi` e `/code-review` sobre o diff completo.
2. Confirmar que não há URLs hardcoded (`/servicedesk_prd/`), senhas, tokens, `.git` aninhado ou alterações em arquivos core.
3. Atualizar o catálogo em `~/ai-factory/knowledge-base/glpi-regras-negocio-catalogo.md` e rodar `./setup.sh`.
4. Versionar em branch temporária (`feature/<nome>`), commitar via `/gerar-commit`, abrir Pull Request para `main` no Gitea (`dv-servicedesk`) e registrar no MonitorDeTarefas/SYSAID via `/ciclo-sysaid`.
