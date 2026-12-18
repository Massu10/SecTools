---
name: cyber-defensive-authoring
description: >-
  Use this skill when authoring, reviewing, or improving cybersecurity lab
  scenarios, hints, Kali commands, or gabaritos across any of the 19 Amanhecer
  Labs divisions to ensure technical accuracy, defensive rigor, and safe scope.
---

# Autoria Técnica em Cibersegurança Defensiva (19 Divisões)

Consulte [divisions-taxonomy.md](./references/divisions-taxonomy.md) quando precisar mapear domínios, ferramentas seguras e controles de hardening das 19 divisões.

## Princípios de Expertise & Segurança
1. **100% Ético e Defensivo:** todo cenário deve ensinar diagnóstico, auditoria, correlação e mitigação em ambiente isolado read-only. Nunca inclua exploits funcionais, shells reversas reais, scanners ofensivos automatizados ou credenciais reais.
2. **Comandos Reais de Kali (Read-Only):** priorize `curl -sI`, `curl -s`, `jq`, `grep`, `awk`, `base64 -d`, `xxd -r -p`, `sha256sum`, `openssl`, `strings`, `nc` (em alvos locais) e pequenos parsers `python3` usando `$ALVO`.
3. **Referências Conceituais Limpas:** ao citar frameworks (OWASP, NIST CSF, ISO 27001, MITRE, MASVS), use categorias-pai claras e objetivas — evite listas exaustivas de sub-técnicas ou telemetria excessivamente granular.
4. **Estrutura Didática de 3 Etapas:**
   - **Etapa 1:** coleta de contexto/cabeçalho HTTP.
   - **Etapa 2:** análise técnica dos dados sintéticos + decodificação Base64/JWT.
   - **Etapa 3:** conversão Hex + consolidação de controles defensivos/hardening.
5. **Gabarito Verificável:** sempre inclua os comandos exatos de verificação para a VM Kali e 1–3 ações práticas de mitigação.
