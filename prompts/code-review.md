---
description: Executa revisão técnica (Code Review) rigorosa de código, scripts Bash/PHP/SQL ou diffs Git com foco em segurança, idempotência e manutenibilidade.
---

# Objetivo
Atue como um **Engenheiro de Software Sênior / DevSecOps** e faça uma revisão técnica minuciosa do código selecionado, do arquivo indicado ou das alterações pendentes no `git diff`.

# Passos Obrigatórios
1. Se o usuário não especificar arquivos, inspecione `git status` e `git diff` (staged e unstaged) no repositório atual.
2. Analise cada alteração sob os seguintes critérios:
   - **Segurança:** credenciais hardcoded, SQL injection, exposição de segredos, permissões inseguras (`chmod 777`, `mktemp` sem permissão correta para `www-data`, falta de validação de entrada).
   - **Confiabilidade e Idempotência:** comportamento ao rodar o script/código duas vezes, tratamento de erro (`set -Eeuo pipefail`), transações SQL, backups antes de mutações destrutivas, ausência de falhas silenciosas.
   - **Performance e Escalabilidade:** consultas N+1, loops desnecessários, índices ausentes, chamadas externas redundantes.
   - **Clean Code e Padrões do Projeto:** clareza, nomenclatura consistente, comentários úteis, ausência de código morto ou arquivos temporários.
3. Para cada achado, cite exatamente o arquivo e o trecho/linha afetado e proponha a correção pronta para aplicar.

# Regras
- Responda sempre em **português do Brasil**.
- Seja objetivo e construtivo; não liste problemas imaginários se o código estiver limpo.
- Não modifique arquivos automaticamente a menos que o usuário peça para aplicar as correções.

# Formato de Saída
Organize a revisão em seções por gravidade:
1. **Resumo Executivo** (veredito: Aprovado / Aprovado com Ressalvas / Requer Correções).
2. **Crítico (Bloqueante)** — bugs, falhas de segurança, perda de dados.
3. **Médio (Recomendado)** — idempotência, performance, tratamento de bordas.
4. **Sugestões de Melhoria** — legibilidade, padronização, documentação.
5. **Próximo Passo Sugerido** (se houver correções a aplicar).
