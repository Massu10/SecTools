# Labs de prática (cibersegurança)

Exercícios práticos estilo CTF em ambiente **isolado e local** (Docker ou rede privada do laboratório).

> **Regra de ouro.** Tudo aqui acontece exclusivamente no *seu* laboratório, usando dados sintéticos e alvos locais sem alcance externo. O objetivo é **entender os mecanismos de segurança para saber defender**. Nunca teste ferramentas em sistemas ou redes de terceiros sem autorização formal por escrito.

## Trilha atual

| Pasta | Descrição | Ambiente |
|---|---|---|
| [01-netcat-hashes](01-netcat-hashes/README.md) | Laboratório 01 em rede isolada (Netcat, serviços locais e análise de hashes) | Docker Compose ou Python standalone |
| [01-netcat-hashes/ctfs](01-netcat-hashes/ctfs/README.md) | Expansão em 5 cenários investigativos (4 guiados + 1 caixa-preta) | Baseado no ambiente isolado do Lab 01 |
| [comum](comum/) | Wordlist sintética e recursos compartilhados pelo laboratório | Compartilhado |

## Pastas

```text
labs/
  comum/            wordlist sintética compartilhada
  01-netcat-hashes/ laboratório 01 e trilha de CTFs em ctfs/
```
