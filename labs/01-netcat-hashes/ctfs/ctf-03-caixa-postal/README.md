# CTF 03 (Guiado) — A Caixa Postal Fantasma

## Contexto da história

Durante uma revisão interna em um laboratório corporativo fictício, surgiram registros de acesso fora do horário comercial em uma conta de serviço antiga. Sua tarefa é analisar os registros do ambiente isolado para entender como contas legadas e logs excessivos facilitam o acesso indevido.

## Objetivos de aprendizado

1. **Triagem de logs:** Aprender a filtrar arquivos de registro usando ferramentas padrão de linha de comando (`grep`, `awk`, `sort`, `uniq`) para identificar eventos anômalos e pistas relevantes.
2. **Gestão de contas e credenciais:** Entender o risco de contas antigas ainda ativas e do reaproveitamento de uma mesma credencial entre serviços internos distintos.
3. **Visão defensiva:** Reforçar a importância de desativar contas inativas, aplicar limite de tentativas de login, usar autenticação forte e evitar gravar segredos em logs.

## Etapas conceituais

### Etapa 1 — Coleta e filtragem de registros
Acesse os arquivos de log disponibilizados no servidor do laboratório e utilize `grep` e `less` para localizar mensagens de erro, nomes de contas e horários de acesso incomuns.

### Etapa 2 — Correlação de contas e serviços
Relacione os nomes de usuários encontrados nos registros com os serviços ativos no ambiente isolado. Observe como mensagens de erro detalhadas podem confirmar a existência de contas legadas.

### Etapa 3 — Avaliação de controle de acesso
Verifique no serviço de autenticação do laboratório se existem políticas de bloqueio ou limitação de taxa e como credenciais reutilizadas impactam múltiplos sistemas ao mesmo tempo.

### Etapa 4 — Registro de evidências e mitigação
Documente a conclusão da investigação (`<conceptual_placeholder>`) e as medidas defensivas aplicáveis:
- Desativar ou remover contas de serviço sem uso.
- Impor senhas únicas, autenticação multifator e limite de tentativas de login.
- Sanitizar logs para nunca registrar tokens ou segredos em texto claro.
