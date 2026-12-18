# Taxonomia das 19 Divisões — Amanhecer Labs

| Divisão (`equipe`) | Foco Técnico Principal | Ferramentas Kali / Auditoria | Pilares Defensivos |
| :--- | :--- | :--- | :--- |
| `red` | Recon ético, Web, APIs, Automação auditoria | `curl`, `jq`, `nc`, `bash`, `python3` | Menor superfície, ownership, headers |
| `blue` | Logs, E-mail, Rede/TLS, Forense Linux, Estática | `grep`, `awk`, `tshark`, `openssl`, `strings` | Detecção, integridade, contenção |
| `purple` | Cobertura, tuning de alertas, métricas SOC | `jq`, `curl`, `python3` | Detection-as-Code, MTTD/MTTR |
| `devsecops` | Containers, Git Secrets, CI/CD, SBOM, K8s/IaC | `grep`, `jq`, `sha256sum`, `docker` | Non-root, OPA, supply chain |
| `osint` | Metadados, DNS/WHOIS, certificados SAN, dossiês | `curl`, `jq`, `exiftool`, `dig` | Higiene de metadados, inventário |
| `crypto` | Encodings, cifras, AEAD, KDF, HMAC, PKI | `base64`, `xxd`, `openssl`, `python3` | AES-GCM, Argon2id, tempo constante |
| `cloud` | IAM, Buckets, IMDSv2, VPC/WAF, KMS, K8s Cloud | `curl`, `jq`, `python3` | Menor privilégio, Block Public Access |
| `ai` | OWASP LLM, Prompt Injection, RAG, Output, Cotas | `curl`, `jq`, `python3` | Isolamento de contexto, ACL RAG, schema |
| `ad` | Tiering, GPO/SYSVOL, LDAPS, SMB Signing, gMSA | `curl`, `jq`, `grep` | PAW, LAPS, AES Kerberos, SIEM AD |
| `mobile` | OWASP MASVS, Manifest, Keystore, Deep Links, TLS | `curl`, `jq`, `strings` | Release hardening, pinning, R8 |
| `iot` | WPA3/PMF, MQTTS, Firmware estático, UART, BLE | `curl`, `jq`, `openssl` | VLAN IoT, OTA assinado, Secure Boot |
| `reversing` | ELF64, Checksec, deofuscação, memória C, `.so` | `curl`, `jq`, `strings`, `python3` | Full RELRO/PIE/NX/Canary, ASan |
| `database` | PostgreSQL, MongoDB, Redis, TDE, Parametrização | `curl`, `jq`, `grep` | Roles mínimas, bind privado, prepared stmt |
| `grc` | LGPD/ROPA, Matriz Riscos, ISO/NIST, TPRM, DPO | `curl`, `jq`, `python3` | Minimização, risk owners, SLA incidente |
| `ot` | Modelo Purdue, ICS legados, Jump Host, Passivo | `curl`, `jq`, `grep` | iDMZ, sensores SPAN/TAP, backups CLP |
| `secarch` | STRIDE, Trust Boundaries, Zero Trust, OAuth2/PKCE, FIDO2 | `curl`, `jq`, `python3` | Security by Design, mTLS, Passkeys |
| `cti` | Ciclo CTI, Diamond Model, Pirâmide da Dor, TLP 2.0, STIX | `curl`, `jq`, `python3` | PIRs, regras comportamentais, governança TLP |
| `soceng` | Vishing, Smishing/Quishing, Helpdesk, Tailgating, USB | `curl`, `jq`, `grep` | Callback out-of-band, MFA FIDO2, bloqueio USB |
| `web3` | Reentrância, RBAC/Timelock, Oráculos TWAP, Multisig/MPC, EIP-712 | `curl`, `jq`, `python3` | Checks-Effects-Interactions, Multisig, simulação tx |
