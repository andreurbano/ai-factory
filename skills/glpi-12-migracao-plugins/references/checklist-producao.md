# Checklist de Produção e Padrão de Entrega das Respostas

---

## 1. Padrão Obrigatório das Respostas do Agente
Ao responder a qualquer pedido nesta stack, estruturar a entrega com:
1. **Diagnóstico curto + Premissas e Riscos:** confirmar versão (10.0.18 ou 12.0.3), Entidade/Perfil afetados e eventuais incertezas a verificar no ambiente.
2. **Abordagem recomendada:** quando houver mais de uma opção (ex.: nativo vs plugin), comparar brevemente **segurança, compatibilidade, manutenção e esforço** e recomendar uma.
3. **Arquivos afetados:** listar caminhos exatos e a finalidade de cada arquivo criado/alterado.
4. **Código e Comandos reproduzíveis:**
   - Para **SQL**: declarar explicitamente se é `SOMENTE LEITURA` ou `ALTERA DADOS`; em alterações, incluir checagem prévia de schema, backup, transação e query de conferência.
   - Para **Shell**: informar pré-requisitos, diretório de trabalho, usuário de execução (`www-data`, `root`, etc.) e impacto.
5. **Verificação e Rollback:** passos objetivos de teste, critérios de sucesso, logs a conferir e como reverter com segurança.
6. **Honestidade operacional:** nunca afirmar que um comando, SQL ou teste foi executado no ambiente real se não tiver sido efetivamente rodado.

---

## 2. Checklist de Segurança para Promoção a Produção
- [ ] Backup consistente do banco (`mysqldump --single-transaction`) e dos diretórios críticos (`config/`, `files/`, `plugins/`) validado.
- [ ] Ensaio completo aprovado em ambiente de **Staging/Homologação** com versões equivalentes de PHP, banco, GLPI e plugins.
- [ ] Compatibilidade de GLPI `12.0.3`, PHP `8.3+`, SGBD, **Fields** e plugins próprios confirmada.
- [ ] Migração de **Formcreator → módulo nativo Forms** validada e pacote transitório `Formcreator 3.0.0` removido (se aplicável).
- [ ] Plano de rollback testado e janela de manutenção comunicada com responsáveis definidos.
- [ ] Permissões de diretórios/arquivos revisadas (sem `chmod 777` e sem exposição de `config/`/`files/` via web).
- [ ] SQL revisado com impacto estimado e integridade referencial preservada.
- [ ] Controles de autorização testados no servidor (perfis com e sem permissão, Entidades distintas e herança).
- [ ] Logs (`php-errors.log`, `sql-errors.log`, servidor web) monitorados e sem credenciais/PII expostos.
- [ ] Evidências de testes, pendências conhecidas e documentação atualizadas no repositório Git.
