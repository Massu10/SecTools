# CTF 01 (Guiado) — O Dossiê da Corporação

## Contexto da história

Um analista de uma empresa fictícia deixou um servidor interno de testes ativo antes de sair de férias. A equipe de auditoria precisa verificar quais informações operacionais ficaram expostas no ambiente isolado do laboratório e documentar as falhas encontradas.

## Objetivos de aprendizado

1. **Descoberta de superfície exposta:** Identificar serviços ativos e banners informativos no alvo do laboratório para mapear o ponto de entrada sem depender de ferramentas automatizadas complexas.
2. **Análise de artefatos e arquivos protegidos:** Entender como backups compactados com senhas previsíveis e arquivos de texto esquecidos em servidores HTTP expõem domínios internos e nomes de contas.
3. **Visão defensiva:** Consolidar medidas de mitigação como remoção de backups temporários, ocultação de banners detalhados e adoção de frases-senha fortes com algoritmos de derivação lentos (KDFs).

## Etapas conceituais

### Etapa 1 — Mapeamento inicial
Verifique quais portas respondem no IP do container alvo (`$ALVO`) usando `nc` ou `nmap` e leia as mensagens de boas-vindas (banners) retornadas. O objetivo é compreender como serviços mal configurados revelam versões e rotas internas logo no primeiro contato.

### Etapa 2 — Coleta de pistas no serviço web
Use `curl` ou `nc` para consultar a página inicial e verificar arquivos de notas/backups expostos no serviço HTTP do laboratório. Observe como endereços de e-mail, nomes de usuários ou dicas contextuais costumam surgir em documentação operacional deixada acessível.

### Etapa 3 — Avaliação do arquivo protegido
Baixe o arquivo compactado disponibilizado no ambiente de treino e avalie a resistência da senha usando o fluxo offline de auditoria (`zip2john` + `john` ou `hashcat`) com a wordlist sintética do laboratório. Essa etapa ilustra por que arquivos sensíveis nunca devem depender de palavras comuns de dicionário.

### Etapa 4 — Registro de evidências e mitigação
Anote os achados obtidos (sem reutilizar credenciais reais) e registre a flag de validação do cenário (`<conceptual_placeholder>`) junto com um resumo das correções recomendadas:
- Remover arquivos de backup de diretórios públicos.
- Desativar banners verbosos em serviços de rede.
- Substituir senhas fracas em arquivos ZIP/contas por frases-senha longas e únicas.
