# Gabarito — Lab 1 (Netcat + Quebra de Hashes)

Use este gabarito apenas para conferir seus resultados ou destravar alguma etapa.

## Resumo de senhas e hashes

| Etapa | Serviço / Arquivo | Usuário / Alvo | Senha / PIN | Técnica de quebra |
|---|---|---|---|---|
| 1.2 | `8080/tcp` `/backup/hashes-md5.txt` | `operador` | `superman` | MD5 + wordlist direta |
| 1.2 | `8080/tcp` `/backup/hashes-md5.txt` | `backup` | `Dragon!` | MD5 + wordlist + regras (`--rules` / `best64.rule`) |
| 1.2 | `8080/tcp` `/backup/pin-md5.txt` | PIN do cofre | `7392` | MD5 + máscara `?d?d?d?d` |
| 1.2 | `8080/tcp` `/backup/hashes-sha256.txt` | `auditor` | `shadow` | SHA-256 + wordlist direta |
| 1.2 | `8080/tcp` `/backup/hashes-sha256.txt` | `suporte` | `amizade` | SHA-256 + wordlist direta |
| 1.3 | `9002/tcp` `cofre-rede.zip` | Arquivo ZIP | `sunshine` | `zip2john` + wordlist direta |
| 1.3 | `passwd-alvo.txt` + `shadow-alvo.txt` | `cofre_admin` | `ninja` | `unshadow` + `sha512crypt` (`$6$`) + wordlist |
| 1.4 | `9090/udp` comando `HASH` | `ntlm_operador` | `freedom` | NTLM (`--format=nt` / `-m 1000`) + wordlist |

## Flags do laboratório

1. **Portão de PIN (`9001/tcp` com PIN `7392`)**:
   `FLAG{nc_stage2_pin_7392}`
2. **Dentro de `cofre-rede.zip` (`9002/tcp`, senha `sunshine`)**:
   `FLAG{zip2john_cofre_sunshine}`
3. **Login no Console de Auditoria (`4444/tcp`, `cofre_admin` / `ninja`)**:
   `FLAG{shadow_console_ninja}`
4. **Entrega via Listener Netcat (`enviar <seu_ip> 5555 freedom`)**:
   `FLAG{lab01_netcat_hashes_completo}`
