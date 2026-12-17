# Lab 1 — Netcat + Quebra de Hashes (Rede Isolada ou LAN)

Trilha prática encadeada combinando **enumeração, banner grabbing, HTTP manual, transferência de arquivos e listener com Netcat (`nc`)** junto com **quebra de hashes offline** usando **John the Ripper** e **Hashcat** (`MD5`, `regras`, `máscara`, `SHA-256`, `PKZIP/zip2john`, `unshadow/sha512crypt` e `NTLM`).

> **Regra de ouro.** Tudo aqui roda apenas no *seu* laboratório (containers isolados,
> máquina local ou dispositivos na sua própria rede privada). As senhas e hashes são
> sintéticos e derivados da [wordlist do laboratório](../comum/wordlist-lab.txt). Nunca
> aponte `nc`, `john` ou `hashcat` contra redes ou sistemas de terceiros sem autorização
> formal por escrito (ver [../README.md](../README.md)).

---

## Mapa do Alvo (`alvo-rede`)

| Porta / Protocolo | Serviço | O que treina |
|---|---|---|
| `2121/tcp` | Banner `LAB-SECMON` | Varredura de portas e banner grabbing com `nc` |
| `8080/tcp` | HTTP mínimo | Requisições HTTP manuais via `nc` + extração de hashes MD5, SHA-256 e PIN |
| `9001/tcp` | Portão por PIN | Autenticação interativa com `nc` após quebrar PIN por máscara (`?d?d?d?d`) |
| `9002/tcp` | Cofre binário | Transferência de arquivo binário via `nc` (`cofre-rede.zip`) + `zip2john` + `unshadow` |
| `9090/udp` | Diagnóstico UDP | Comunicação UDP com `nc -u` + coleta e quebra de hash `NTLM` |
| `4444/tcp` | Console de auditoria | Login com credencial do `shadow`, leitura de achados e envio para listener `nc -lvnp` |

---

## Como subir o laboratório

Escolha **um** dos modos abaixo conforme o seu ambiente.

### Opção A — Docker Compose no Windows com Kali no Hyper-V

Requer **Docker Desktop** em execução.

1. **Modo isolado** (bind apenas em `127.0.0.1`; o Kali não acessa):
   ```powershell
   cd labs\01-netcat-hashes
   .\subir-lab.ps1
   ```
   O alvo fica publicado apenas no próprio Windows. O IP interno do container é dinâmico e não é usado pelo Kali.

2. **Modo Kali** (publica no adaptador `vEthernet (KaliNAT)`, normalmente `192.168.150.1`):
   ```powershell
   # Para criar regras de firewall limitadas ao IP do Kali, abra o PowerShell como Administrador:
   .\subir-lab.ps1 -Modo Kali -AbrirFirewall
   ```
   O script imprime `ALVO`, as portas publicadas e o IP do Kali usado para o callback. Por padrão, o IP do Kali é `192.168.150.10`, conforme [a configuração do Hyper-V](../../seguranca/kali-acesso/README.md). Ajuste com `-KaliIP` se o Kali usar outro endereço. O firewall só permite esse IP e as portas do laboratório.

   No Kali:
   ```bash
   export ALVO=192.168.150.1
   export MEU_IP=192.168.150.10
   nc -vz "$ALVO" 2121
   ```
   Use como `ALVO` o endereço que o script imprimiu, não o IP Docker interno (que não é roteável desde o Kali).

3. **RedeLocal** é uma opção avançada: `.\subir-lab.ps1 -Modo RedeLocal` publica em todas as interfaces do Windows. Evite-a quando o modo Kali for suficiente.

4. **Container opcional com ferramentas** (John, Hashcat e Netcat), caso não queira instalar as ferramentas no Kali:
   ```powershell
   .\subir-lab.ps1 -ShellAtacante
   ```
   Dentro dele, o alvo é `alvo-rede` (DNS da rede Docker) e a wordlist fica em `/labs/comum/wordlist-lab.txt`. Esse container é ativado sob demanda; não é iniciado junto com o alvo.

5. **Para parar e limpar o firewall ao terminar**:
   ```powershell
   .\subir-lab.ps1 -Parar -RemoverFirewall
   ```

### Opção B — Standalone no Kali Linux / Linux (sem Docker)

Ideal se você já usa a VM **Kali** na rede privada **Lab** do Hyper-V (como descrito em [../README.md](../README.md)) ou quer subir rápido com Python 3:

```bash
cd labs/01-netcat-hashes
./subir-lab.sh --standalone --host 0.0.0.0
# ou na rede privada Hyper-V Lab:
# ./subir-lab.sh --standalone --host 10.10.10.20
```
*(No modo standalone, tenha o pacote `zip` instalado para gerar `cofre-rede.zip`: `sudo apt install -y zip netcat-openbsd john hashcat`.)*

---

## Preparação do terminal atacante

Se você estiver dentro do container (`.\subir-lab.ps1 -ShellAtacante`):
```bash
export ALVO=alvo-rede
export MEU_IP="$(hostname -i | awk '{print $1}')"
export WL=/labs/comum/wordlist-lab.txt
mkdir -p /tmp/lab01 && cd /tmp/lab01
```
No Kali, use o `ALVO` e o `MEU_IP` impressos pelo script e ajuste `WL=/caminho/para/SecTools/labs/comum/wordlist-lab.txt`.

---

## Trilha de Exercícios

### Exercício 1.1 — Varredura de portas e Banner Grabbing (`2121/tcp`)

Descubra quais portas TCP estão abertas sem precisar de scanner pesado:
```bash
nc -zv -w 2 $ALVO 2120-2125 8078-8082 9000-9005 4440-4446
```

Conecte-se na porta `2121/tcp` para capturar o banner e interagir manualmente:
```bash
nc -nv $ALVO 2121
```
Experimente digitar `HELP`, `INFO` e `QUIT`. Anote os serviços listados e o usuário operacional citado no banner.

---

### Exercício 1.2 — HTTP manual com Netcat (`8080/tcp`) e quebra de hashes

Em vez de `curl` ou navegador, envie requisições HTTP puras usando `nc`:
```bash
printf 'GET / HTTP/1.1\r\nHost: alvo\r\nConnection: close\r\n\r\n' | nc -nv $ALVO 8080
printf 'GET /notas.txt HTTP/1.1\r\nHost: alvo\r\nConnection: close\r\n\r\n' | nc -nv $ALVO 8080
```

Baixe os três arquivos de hashes salvando apenas o corpo (ou inspecione e salve sem cabeçalhos HTTP):
```bash
printf 'GET /backup/hashes-md5.txt HTTP/1.1\r\nHost: alvo\r\n\r\n' | nc -w 2 $ALVO 8080 | sed '1,/^\r\{0,1\}$/d' > hashes-md5.txt
printf 'GET /backup/pin-md5.txt HTTP/1.1\r\nHost: alvo\r\n\r\n' | nc -w 2 $ALVO 8080 | sed '1,/^\r\{0,1\}$/d' > pin-md5.txt
printf 'GET /backup/hashes-sha256.txt HTTP/1.1\r\nHost: alvo\r\n\r\n' | nc -w 2 $ALVO 8080 | sed '1,/^\r\{0,1\}$/d' > hashes-sha256.txt
```

Agora quebre cada arquivo com a técnica adequada:

1. **MD5 direto da wordlist (`operador`) + MD5 com regras (`backup`)**:
   ```bash
   # John:
   john --format=Raw-MD5 --wordlist=$WL hashes-md5.txt
   john --format=Raw-MD5 --wordlist=$WL --rules hashes-md5.txt
   john --show --format=Raw-MD5 hashes-md5.txt

   # Equivalente no Hashcat (use --force se rodar em CPU):
   # hashcat -m 0 -a 0 --username hashes-md5.txt $WL --force
   # hashcat -m 0 -a 0 --username hashes-md5.txt $WL -r /usr/share/hashcat/rules/best64.rule --force
   ```

2. **PIN numérico de 4 dígitos (`pin-md5.txt`) por máscara**:
   ```bash
   john --format=Raw-MD5 --mask='?d?d?d?d' pin-md5.txt
   john --show --format=Raw-MD5 pin-md5.txt

   # Equivalente no Hashcat:
   # hashcat -m 0 -a 3 pin-md5.txt '?d?d?d?d' --force
   ```

3. **SHA-256 (`hashes-sha256.txt`)**:
   ```bash
   john --format=Raw-SHA256 --wordlist=$WL hashes-sha256.txt
   john --show --format=Raw-SHA256 hashes-sha256.txt
   ```

---

### Exercício 1.3 — Portão de PIN (`9001/tcp`), transferência de ZIP (`9002/tcp`) e `unshadow`

1. Use o PIN quebrado no passo anterior para destravar a porta `9001/tcp`:
   ```bash
   nc -nv $ALVO 9001
   ```
   Informe o PIN de 4 dígitos para obter a **Flag 1**.

2. Baixe o arquivo binário `cofre-rede.zip` da porta `9002/tcp` redirecionando a saída padrão do `nc` (sem `-v` no redirecionamento ou mantendo mensagens fora do arquivo):
   ```bash
   nc -w 3 $ALVO 9002 > cofre-rede.zip
   file cofre-rede.zip   # ou: head -c 4 cofre-rede.zip | od -tx1
   ```

3. Extraia o hash do ZIP com `zip2john`, quebre com o John e descompacte (`Flag 2` está lá dentro):
   ```bash
   zip2john cofre-rede.zip > cofre.hash
   john --wordlist=$WL cofre.hash
   john --show cofre.hash
   unzip cofre-rede.zip
   cat flag-cofre.txt
   ```

4. Combine `passwd-alvo.txt` e `shadow-alvo.txt` com `unshadow` e quebre o hash `$6$` (`sha512crypt`):
   ```bash
   unshadow passwd-alvo.txt shadow-alvo.txt > alvo-linux.hash
   john --wordlist=$WL alvo-linux.hash
   john --show alvo-linux.hash
   ```
   *(Observe como `$6$` leva muito mais ciclos por tentativa que `MD5` — é o KDF lento protegendo a senha.)*

---

### Exercício 1.4 — Diagnóstico UDP (`9090/udp`) e quebra de NTLM

Teste o serviço UDP com `nc -u`:
```bash
printf 'PING\n'   | nc -u -w 2 $ALVO 9090
printf 'STATUS\n' | nc -u -w 2 $ALVO 9090
printf 'HASH\n'   | nc -u -w 2 $ALVO 9090 > ntlm.txt
cat ntlm.txt
```

Extraia apenas `usuario:hash` (primeira linha) e quebre o hash **NTLM**:
```bash
head -n 1 ntlm.txt > ntlm-alvo.hash
john --format=nt --wordlist=$WL ntlm-alvo.hash
john --show --format=nt ntlm-alvo.hash

# Equivalente no Hashcat:
# hashcat -m 1000 -a 0 --username ntlm-alvo.hash $WL --force
```

---

### Exercício 1.5 — Console de auditoria (`4444/tcp`) e Listener Netcat (`nc -lvnp`)

1. Em um **segundo terminal** (no mesmo ambiente atacante), suba um listener Netcat na porta `5555` salvando tudo em arquivo:
   ```bash
   nc -lvnp 5555 > entrega-final.txt
   ```
   *(No Kali, o listener precisa aceitar conexões na porta `5555/tcp`; use como `MEU_IP` o endereço do Kali na interface KaliNAT. No container opcional, use o endereço mostrado por `hostname -i`.)*

2. No **primeiro terminal**, conecte-se ao console na porta `4444/tcp` com o usuário/senha encontrados no `shadow` (`Exercício 1.3`):
   ```bash
   nc -nv $ALVO 4444
   ```
   Ao autenticar, você recebe a **Flag 3**. Explore com `help`, `whoami`, `ls` e `cat README-defesa.txt`.

3. Dispare a entrega final para o seu listener informando a senha NTLM quebrada no Exercício 1.4:
   ```text
   enviar <MEU_IP> 5555 <SENHA_NTLM>
   ```
   Verifique o arquivo `entrega-final.txt` no segundo terminal para ler a **Flag 4 (final)**!

---

## Cola rápida de Netcat & Hashes

| Objetivo | Comando |
|---|---|
| Varredura de portas TCP | `nc -zv -w 2 ALVO PORTA_INICIO-PORTA_FIM` |
| Conexão interativa / banner | `nc -nv ALVO PORTA` |
| Enviar payload UDP | `printf 'PING\n' \| nc -u -w 2 ALVO 9090` |
| Receber arquivo binário | `nc -w 3 ALVO 9002 > arquivo.zip` |
| Listener para receber conexão | `nc -lvnp 5555 > recebido.txt` |
| Quebrar MD5 com regras (John) | `john --format=Raw-MD5 --wordlist=$WL --rules arquivo.txt` |
| Quebrar PIN 4 dígitos (John) | `john --format=Raw-MD5 --mask='?d?d?d?d' pin.txt` |
| Quebrar ZIP | `zip2john arquivo.zip > zip.hash && john --wordlist=$WL zip.hash` |
| Quebrar NTLM | `john --format=nt --wordlist=$WL ntlm.hash` (Hashcat: `-m 1000`) |

---

## Validação automática do laboratório

Para testar rapidamente se todas as 6 portas do alvo estão respondendo como esperado:
```bash
python3 testes/validar_lab.py --host 127.0.0.1 --callback-ip 127.0.0.1
# no Kali, com o listener/callback acessível:
# python3 testes/validar_lab.py --host "$ALVO" --callback-ip "$MEU_IP"
# ou de dentro do container atacante:
# python3 /labs/01-netcat-hashes/testes/validar_lab.py --host alvo-rede --callback-ip "$(hostname -i | awk '{print $1}')"
```

As respostas completas ficam em [gabarito.md](gabarito.md) — consulte apenas se travar.
