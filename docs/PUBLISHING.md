# Publicação segura

Publicar este código não inicia servidores nem publica credenciais locais. O repositório contém a implementação e dados de demonstração; contas e arquivos privados devem continuar no computador.

## Antes de cada push

1. Confira `git status --short`, `git diff --cached --stat` e `git diff --cached`. Revise tudo que será enviado, inclusive imagens, relatórios e metadados de commits.
2. Mantenha fora do Git `.env`, `data/`, tokens, credenciais, bancos, logs, arquivos pessoais, backups e exportações de navegador. `.env.example` deve conter apenas exemplos sem segredos.
3. Use `git check-ignore caminho/do/arquivo` para conferir uma exclusão. `.gitignore` não protege arquivos já rastreados: confira também `git ls-files`.
4. Execute os testes e o build descritos no README. Não rode avaliações que salvam resultados contra contas reais.
5. Verifique o e-mail usado por Git: commits públicos também publicam nome/e-mail do autor e do committer. Configure o endereço de privacidade do GitHub, sem colocar credenciais na URL remota.
6. No GitHub, habilite secret scanning e push protection quando disponíveis para sua conta/repositório. Revise alertas de dependências. Esses recursos complementam a revisão local.

## Escopo do material publicado

Em `img_marca/`, somente os quatro SVGs de identidade e `LOGO.md` são candidatos ao versionamento. Originais, estudos, arquivos ZIP e o documento pessoal encontrado nessa pasta ficam no computador. O build usa os WebP otimizados de `frontend/src/assets/` e dois vetores locais; não precisa dos arquivos ZIP ou PDF.

Capturas do README foram inspecionadas visualmente: mostram a interface inicial, sem conversa, agenda ou credenciais. Relatórios versionados usam os conjuntos simulados de avaliação. Não adicione capturas de agenda real ou logs OAuth.

## Se um segredo já foi publicado

Revogue/rotacione a credencial primeiro. Removê-la do arquivo ou criar um commit de exclusão não a apaga do histórico, clones ou caches. Limpe o histórico conforme o incidente e confira todas as branches e tags antes de reenviar.

## Hospedagem

A API atual não tem autenticação para acesso público. Antes de disponibilizá-la fora de loopback, implemente autenticação, autorização, transporte seguro, proteção de dados e limites de uso. Não use `--host 0.0.0.0` como atalho de implantação.

## Limite da revisão inicial

A revisão local cobre nomes de arquivos, padrões comuns de segredos, histórico alcançável e imagens selecionadas. Não é garantia de ausência de vulnerabilidades ou uma auditoria completa de segurança/dependências. Nenhuma licença geral de distribuição foi escolhida; confira permissões de marca e materiais de terceiros antes de reutilizá-los.

## Branch autorizada para publicação

Envie exclusivamente `main` com `git push -u origin main`. Não use `git push --mirror`, `git push --all` ou envio de referências internas do editor: snapshots locais podem conter arquivos pessoais e originais excluídos da árvore atual. O backup em `data/private-backups/` também contém o histórico original e deve permanecer privado.

Na preparação inicial, os cinco commits da branch main tiveram os e-mails de autor e committer substituídos por um endereço genérico de privacidade, mediante autorização. Árvores e mensagens foram preservadas. Os metadados originais continuam apenas no backup local e nas referências internas não destinadas à publicação.
