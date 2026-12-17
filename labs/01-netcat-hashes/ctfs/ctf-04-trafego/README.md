# CTF 04 (Guiado) — Tráfego na Rede Interna

## Contexto da história

Uma captura de rede de rotina feita dentro do ambiente de testes registrou comunicações entre um serviço interno e uma estação de diagnóstico. O objetivo da auditoria é inspecionar o arquivo de captura e demonstrar por que protocolos sem criptografia expõem dados sensíveis.

## Objetivos de aprendizado

1. **Leitura de capturas de rede:** Conhecer o fluxo básico de inspeção de arquivos `.pcap` usando `tshark` ou `tcpdump` para filtrar protocolos, portas e fluxos de dados.
2. **Identificação de dados em texto claro:** Reconhecer formatos comuns de codificação (como Base64 ou hexadecimal) que não oferecem confidencialidade real sem criptografia.
3. **Visão defensiva:** Compreender a necessidade de criptografia em trânsito (TLS/SSH) e segmentação de rede para serviços internos de diagnóstico e administração.

## Etapas conceituais

### Etapa 1 — Visão geral da captura
Inspecione o resumo de pacotes do arquivo `.pcap` no laboratório usando `tshark` ou `tcpdump` para identificar quais hosts, portas e protocolos aparecem na conversa.

### Etapa 2 — Filtragem de fluxos relevantes
Aplique filtros por protocolo ou porta (por exemplo, tráfego HTTP simples ou mensagens UDP de diagnóstico) para isolar apenas as trocas de mensagens úteis à investigação.

### Etapa 3 — Decodificação de artefatos transmitidos
Analise blocos de texto ou campos codificados encontrados nos pacotes usando utilitários como `file` e `base64 -d`, verificando quais informações trafegaram sem proteção criptográfica.

### Etapa 4 — Registro de evidências e mitigação
Anote o resultado da análise (`<conceptual_placeholder>`) e registre as melhorias recomendadas:
- Migrar serviços internos de HTTP/UDP em texto claro para canais autenticados e criptografados (TLS/SSH).
- Segmentar portas de diagnóstico em redes restritas com regras de firewall.
- Monitorar tráfego anômalo entre segmentos internos.
