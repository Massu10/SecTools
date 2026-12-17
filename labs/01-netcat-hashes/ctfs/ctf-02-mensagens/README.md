# CTF 02 (Guiado) — Mensagens Interceptadas

## Contexto da história

Um portal interno de avisos de uma redação fictícia recebeu arquivos de mídia e rascunhos temporários antes de ser colocado em manutenção. A equipe de auditoria precisa verificar se diretórios ocultos e metadados de arquivos deixaram informações internas acessíveis.

## Objetivos de aprendizado

1. **Higiene de publicação web:** Compreender como arquivos temporários, diretórios sem controle de acesso e rotas não listadas podem expor conteúdo interno em servidores HTTP.
2. **Revisão de metadados:** Entender como imagens, documentos e arquivos de texto podem carregar informações de autoria, caminhos locais ou comentários embutidos.
3. **Visão defensiva:** Aplicar práticas de limpeza de metadados antes da publicação, bloqueio de listagem de diretórios e remoção de rascunhos de produção.

## Etapas conceituais

### Etapa 1 — Inspeção do portal HTTP
Consulte a página principal e os cabeçalhos HTTP retornados pelo serviço web do laboratório usando `curl`. Observe como cabeçalhos de resposta, comentários no HTML e arquivos como `robots.txt` ajudam a mapear a estrutura da aplicação.

### Etapa 2 — Descoberta de caminhos e rascunhos
Valide quais rotas secundárias ou arquivos de backup ficaram acessíveis no servidor de testes. O objetivo é perceber por que depender apenas de "não colocar o link no menu" não protege recursos internos.

### Etapa 3 — Análise de metadados e conteúdo embutido
Baixe o arquivo de mídia ou documento encontrado e inspecione seus metadados com `exiftool`, `file` e `strings`. Observe quais pistas contextuais aparecem fora do conteúdo visual principal.

### Etapa 4 — Registro de evidências e mitigação
Consolide as descobertas do cenário (`<conceptual_placeholder>`) e liste as recomendações de correção:
- Remover arquivos de rascunho e backups de pastas públicas.
- Limpar metadados de arquivos antes de publicá-los.
- Configurar controle de acesso explícito em rotas administrativas ou internas.
