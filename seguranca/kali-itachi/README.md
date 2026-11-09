# Tema Itachi para o Kali — passo a passo

Personalização **só visual** do Kali (XFCE + QTerminal + zsh) inspirada no Itachi: Mangekyō Sharingan, lua vermelha,
corvos e nuvens da Akatsuki. Muda as cores do terminal, o prompt, o papel de parede, as janelas, as pastas, o painel, a
sua foto, a tela de login e o ícone do atalho no Windows, e traz o **genjutsu** (o resultado de cada comando chega como
um bando de corvos), o modo `tsukuyomi` e o descanso de tela `corvos`. Não instala programas nem muda ferramentas, rede
ou segurança, e tudo volta com um comando.

![Prévia do tema](previa.jpg)

![Prévia do corvos e do modo tsukuyomi](previa-extras.jpg)

*Montagens feitas com os arquivos do tema, não são capturas de tela do Kali. Em cima: papel de parede, painel e
terminal, com o papel alternativo "Tsukuyomi" no canto. Embaixo: o descanso de tela `corvos` e o terminal no modo
`tsukuyomi`.*

As artes são originais, desenhadas por código no [gerar-itachi.py](gerar-itachi.py); nenhuma imagem do anime foi
copiada. O tema das janelas e as pastas vermelhas são os oficiais do Kali (Kali-Red-Dark e Flat-Remix-Red-Dark, que
já vêm instalados).

## O que cada passo muda

| Passo | Comando | O que muda |
|---|---|---|
| 3 | `terminal` | Cores do QTerminal: preto, carmim e osso (o root ganha fundo mais avermelhado) |
| 4 | `prompt` | Prompt `┌──(◉ kali㉿kali)─[~]`, cores do que você digita e do `man`, o Sharingan com os dados da máquina ao abrir o terminal, o genjutsu nos resultados e os comandos `tsukuyomi`, `corvos` e `tema` (troca com a Máscara verde) |
| 5 | `papel` | Papel de parede: lua vermelha com o Mangekyō, corvos, poste e vila (ou `papel tsukuyomi`, o invertido) |
| 6 | `tema` | Janelas, botões, menus e seleção em vermelho (Kali-Red-Dark) |
| 7 | `icones` | Pastas vermelhas (Flat-Remix-Red-Dark) |
| 8 | `painel` | Painel quase preto, gráfico da CPU em vermelho, Sharingan no botão do menu |
| 9 | `foto` | Sua foto de usuário vira o Sharingan (topo do menu e tela de login) |
| 10 | `login` | Tela de login do LightDM e janela de login do xrdp com as mesmas cores |
| 12 | (no Windows) | O atalho "Kali Linux" ganha o ícone do Sharingan |

## Passo 0 — Antes de começar

- O Kali precisa estar com o XFCE (o padrão) e atualizado (`sudo apt update && sudo apt full-upgrade`).
- Recomendado: um ponto de verificação no Hyper-V, para voltar com um clique se quiser
  (PowerShell como administrador):
  ```powershell
  Checkpoint-VM -Name Kali -SnapshotName "antes do tema Itachi"
  ```
- Se o tema **Máscara verde** ([../kali-visual/](../kali-visual/)) estiver instalado, ele fica pausado: o prompt, a
  chuva e o comando `cores` param de carregar. O comando `tema matrix` (passo 4) traz a Máscara de volta na hora, e
  `tema itachi` volta ao Itachi; o `desfazer` (fim desta página) tira o Itachi e deixa só a Máscara.

## Passo 1 — Levar a pasta para o Kali

**Pelo Windows** (o jeito mais fácil), no PowerShell, nesta pasta:

```powershell
.\enviar-para-kali.ps1                  # máquina "Kali", usuário "kali"; outros: -Maquina "Nome" -Usuario nome
```

Ele usa o [../kali-acesso/aplicar-no-kali.ps1](../kali-acesso/): pede administrador, desliga o Kali (pergunta antes),
copia a pasta para `/home/kali/kali-itachi` com o disco montado no WSL e liga o Kali de novo. Só copia; nada é aplicado
ainda. `-Simular` mostra o que faria.

**Pelo git**, se esta pasta já estiver no GitHub: dentro do Kali,
`git clone https://github.com/Massu10/SecTools ~/SecTools` e use `~/SecTools/seguranca/kali-itachi` no lugar de
`~/kali-itachi` nos passos abaixo.

## Passo 2 — Abrir o terminal na pasta

No Kali, abra o **QTerminal pelo menu** (precisa ser dentro da sessão gráfica, como o seu usuário, não como root):

```bash
cd ~/kali-itachi
```

Os passos que mexem em arquivos do sistema pedem a senha do `sudo` (a sua senha do Kali). Não ponha `sudo` na frente
do comando: o script recusa, porque as configurações do XFCE são do seu usuário.

> **Com pressa?** `bash instalar-itachi.sh tudo` faz os passos 3 a 10 de uma vez. Abaixo, um de cada vez, para ver
> cada mudança acontecer.

## Passo 3 — Cores do terminal

```bash
bash instalar-itachi.sh terminal
```

Instala os esquemas `Itachi`, `ItachiRoot` e `Tsukuyomi` e escolhe o `Itachi` para você e o `ItachiRoot` para o root. O
QTerminal não troca as cores de uma aba já aberta: abra uma aba nova (**Ctrl+Shift+T**) para ver.

À mão: QTerminal > Arquivo > Preferências > Aparência > Esquema de cores > **Itachi**.

## Passo 4 — Prompt, o Sharingan, genjutsu, `tsukuyomi` e `corvos`

```bash
bash instalar-itachi.sh prompt
exec zsh                                # ou abra um terminal novo
```

Aparecem o olho (Mangekyō Sharingan em blocos coloridos) e, ao lado, usuário, sistema, núcleo, tempo ligado,
memória, disco e IPs. O prompt fica em carmim; o do root tem moldura vermelha, `#` e avisa
"cada comando tem um preço".

| No terminal | O que faz |
|---|---|
| `itachi` | mostra o olho de novo |
| `itachi desligar` / `itachi ligar` | não mostrar / voltar a mostrar o olho ao abrir o terminal |
| `genjutsu` | liga e desliga os corvos nos resultados (abaixo; vem ligado) |
| `genjutsu <comando>` | só este comando com os corvos (mesmo com o genjutsu desligado) |
| **Alt+Enter** | roda a linha digitada ao contrário: sem os corvos quando o genjutsu está ligado, com eles quando está desligado |
| `tsukuyomi` | liga e desliga o modo invertido (abaixo) |
| `corvos` | descanso de tela no terminal (abaixo) |
| `tema matrix` / `tema itachi` | troca para a Máscara verde / volta ao Itachi (abaixo); `tema` sozinho alterna |
| **Ctrl+P** | alterna o prompt entre duas linhas e uma (o atalho do Kali continua igual) |

Com uma fonte japonesa instalada, o título vira **うちは イタチ** (e **月読** no modo tsukuyomi):
`sudo apt install fonts-noto-cjk` (opcional). Em janelas com menos de 92 colunas, o olho fica em cima e os dados
embaixo.

**Genjutsu nos resultados** (a versão Itachi da chuva de código da Máscara): o que cada comando escreve chega como um
bando de corvos carmim vindo da direita, com penas caindo, e cada corvo vira a letra em que pousa (um clarão branco e
depois a cor que o comando usou). A tela final fica igual à do comando sem o efeito. Quanto maior o resultado, mais
rápido o bando: cerca de 1 s numa linha e 2,4 s numa tela cheia (`GENJUTSU_TEMPO=2` deixa 2x mais lento; `0.5`, 2x mais
rápido). Qualquer tecla pula para o fim. Enquanto um comando demorado roda, uma linha de espera mostra quantas linhas
já chegaram e a última (perguntas como "[s/n]" aparecem ali). No modo tsukuyomi, os corvos são pretos.

![O genjutsu no meio do voo](previa-genjutsu.jpg)

Rodam sem os corvos: programas de tela cheia e interativos (vim, less, man, top, ssh, nc, msfconsole, git, apt...),
shells, comandos que mexem no próprio shell (cd, exit...), `tail -f` e linhas com `&`. Ctrl+C e Ctrl+Z funcionam como
sempre. Por baixo é o mesmo mecanismo da chuva da Máscara: antes de cada comando o zsh liga a saída dele a um terminal
falso criado pelo `genjutsu --capturar` (o comando continua vendo um terminal, com as mesmas cores e colunas) e, quando
ele acaba, solta os corvos. A lista do que fica de fora está em `_GENJUTSU_FORA`, no [itachi.zsh](itachi.zsh).
`comando | genjutsu` também funciona com qualquer saída.

**`tsukuyomi`** inverte tudo de uma vez: o terminal fica vermelho com letras claras e molduras pretas, o olho vira
preto com o desenho vermelho e o papel de parede passa para o do Tsukuyomi (depois do passo 5). A aba se reabre
sozinha já com as cores novas (só quando nada está rodando nela). Rodar `tsukuyomi` de novo volta ao Itachi. A escolha
fica salva, então os terminais novos já abrem no modo escolhido. O root tem o modo dele, separado, e não mexe no papel
de parede.

**`corvos`**: um bando de corvos atravessa a lua vermelha, penas caem sobre a vila e, de vez em quando, uma revoada sai
de dentro da lua. **q**, **Esc** ou **Ctrl+C** saem; **+** e **−** mudam a velocidade; **espaço** pausa. No modo
tsukuyomi, o céu fica vermelho e a lua preta. Precisa de pelo menos 30 colunas e 10 linhas.

**`tema`** troca entre o Itachi e a Máscara verde ([../kali-visual/](../kali-visual/)) sem reinstalar nada; precisa
das duas instaladas. `tema matrix` traz o prompt verde, a máscara com os dados da máquina, a chuva de código no lugar
dos corvos (com os comandos `chuva`, `cores` e `matrix` da Máscara), as cores verdes do terminal e o papel de parede
verde, e devolve as janelas, os ícones e o painel de antes do Itachi (o painel pisca uma vez). `tema itachi` volta tudo
ao Itachi, no modo em que estava (Itachi ou Tsukuyomi). Como no `tsukuyomi`, a aba se reabre sozinha já no tema novo
(quando não dá, o terminal se recarrega na mesma aba), as outras abas abertas mudam quando forem reabertas e a escolha
fica salva para os terminais novos. O root tem a escolha dele, separada, e não mexe no papel nem nas janelas. Ficam
como estão nos dois temas: a sua foto, a tela de login e o ícone do atalho no Windows.

## Passo 5 — Papel de parede

```bash
bash instalar-itachi.sh papel                # lua vermelha com o Mangekyō
bash instalar-itachi.sh papel tsukuyomi      # o mesmo nas cores invertidas: céu vermelho, lua preta
```

Gera as imagens (alguns segundos), guarda em `/usr/share/backgrounds/itachi/` e troca o papel em todas as telas e áreas de
trabalho. Pode alternar entre os dois quando quiser (o comando `tsukuyomi` também alterna).

À mão: botão direito na área de trabalho > Configurações da área de trabalho > escolha a imagem em
`/usr/share/backgrounds/itachi/`.

## Passo 6 — Janelas, botões e menus em vermelho

```bash
bash instalar-itachi.sh tema
```

Troca o tema Kali-Dark (azul) pelo **Kali-Red-Dark**, que vem com o Kali: seleção, botões, abas, barras de rolagem e as
bordas das janelas. Muda na hora nos programas abertos (o QTerminal, que é Qt, tem as cores do passo 3). Num Kali
antigo, sem o Kali-Red-Dark, o script faz uma cópia do tema atual trocando o azul por carmim
([recolorir.py](recolorir.py)) e instala como `Kali-Itachi`.

À mão: Configurações > Aparência > Estilo > **Kali-Red-Dark**; Configurações > Gerenciador de janelas > Estilo >
**Kali-Red-Dark**.

## Passo 7 — Pastas vermelhas

```bash
bash instalar-itachi.sh icones
```

Troca os ícones Flat-Remix-Blue-Dark pelos **Flat-Remix-Red-Dark** (mesmo desenho, pastas vermelhas). Sem eles, faz uma
cópia carmim só das pastas (`Kali-Itachi`).

À mão: Configurações > Aparência > Ícones > **Flat-Remix-Red-Dark**.

## Passo 8 — Painel e botão do menu

```bash
bash instalar-itachi.sh painel
```

Painel de cima quase preto, gráfico da CPU de azul e ciano para vermelho e o Sharingan no lugar do dragão no botão do
menu. O painel reinicia sozinho para pegar as cores (pisca uma vez; os programas abertos continuam).

À mão: botão direito no painel > Painel > Preferências do painel > Aparência; botão direito no botão do menu >
Propriedades > ícone.

## Passo 9 — Sua foto de usuário

```bash
bash instalar-itachi.sh foto
```

Troca a sua foto pelo Sharingan sobre fundo escuro ([foto-itachi.png](foto-itachi.png)) em dois lugares: o `~/.face` e
a foto da conta no AccountsService, de onde o topo do menu e a tela de login tiram a imagem. A foto de antes fica
guardada para o desfazer. Se o menu não mudar na hora, saia e entre de novo.

À mão: Configurações > Sobre mim (Mugshot), se estiver instalado, ou copie a imagem para `~/.face`.

## Passo 10 — Tela de login

```bash
bash instalar-itachi.sh login
```

Precisa do passo 5 antes (usa a mesma imagem). Vale a partir da próxima vez que o Kali ligar:

- **LightDM**, a tela que aparece quando você entra sem a sessão aprimorada do Hyper-V: o papel do Itachi, tema escuro
  vermelho e a sua foto do passo 9 (ou o Sharingan, se não houver foto). No Kali esse arquivo é um atalho para o do
  pacote `kali-themes`: o script troca o atalho por um arquivo próprio e não mexe no do pacote.
- **xrdp**, a janela de login que pisca na sessão aprimorada (antes do Enter automático do
  [abrir-kali.ps1](../kali-acesso/)): fundo preto, barra carmim e o título `KALI // ITACHI`. Só cores e título; porta,
  usuário e o resto do xrdp ficam como estão.

## Passo 11 — Conferir

```bash
bash instalar-itachi.sh estado
```

Mostra o tema, os ícones, o papel, o esquema do terminal, o modo (Itachi ou Tsukuyomi), a foto e quantos valores estão
guardados para o desfazer. Para ver tudo junto (inclusive a tela de login), saia e entre de novo no Kali, ou reinicie.

## Passo 12 — Ícone do atalho no Windows

No Windows, no PowerShell, nesta pasta:

```powershell
..\kali-acesso\instalar-atalho.ps1 -Icone .\kali-itachi.ico
```

Refaz o atalho **Kali Linux** do [kali-acesso](../kali-acesso/) com o ícone do Sharingan
([kali-itachi.ico](kali-itachi.ico), de 16 a 256 px): pede administrador uma vez, para copiar o ícone para
`C:\ProgramData\Blindagem\kali`. O resto do atalho continua igual. Se o Acesso controlado a pastas estiver ligado, ele
abre uma pasta com o atalho pronto: arraste para a área de trabalho e escolha **Substituir**. Para voltar à máscara
verde, rode o mesmo comando sem o `-Icone`.

## Desfazer

```bash
bash instalar-itachi.sh desfazer
```

Volta tudo como estava antes do primeiro passo: papel de parede, tema, ícones, bordas, painel, cores do terminal (seu e
do root), modo tsukuyomi, a escolha do `tema`, sua foto, `.zshrc` (a Máscara verde volta, se estava pausada), LightDM e xrdp. Depois apaga
os arquivos do tema, inclusive o `corvos`. Rode no terminal aberto pelo menu do Kali; fora da sessão gráfica, ele avisa
e deixa as configurações do XFCE para depois.

O ícone do atalho no Windows volta com `..\kali-acesso\instalar-atalho.ps1` (sem o `-Icone`). Também dá para voltar o
ponto de verificação do passo 0 no Gerenciador do Hyper-V.

## Se algo não sair como esperado

| O que aconteceu | O que fazer |
|---|---|
| "este passo precisa da sessão do XFCE" | Rode no QTerminal aberto pelo menu do Kali, não por SSH nem com `sudo` |
| O terminal continua com as cores antigas | Abra uma aba ou janela nova (Ctrl+Shift+T) |
| O `tsukuyomi` não reabriu a aba | Havia algo rodando nela, ou o shell não é o da própria aba: abra uma aba nova (Ctrl+Shift+T) |
| Um programa ficou estranho com os corvos (não mostra a pergunta, não aceita teclas) | Rode a linha com **Alt+Enter** (sem os corvos) e acrescente o nome dele em `_GENJUTSU_FORA`, no `/usr/local/share/itachi/itachi.zsh` |
| Os corvos atrasam o trabalho | `genjutsu` desliga (volta com `genjutsu`); ou `export GENJUTSU_TEMPO=0.5` no `~/.zshrc`, para voarem 2x mais rápido |
| Quadradinhos no lugar de ◉ ❯ ㉿ | A fonte do terminal não tem esses símbolos: Preferências > Aparência > Fonte > Fira Code (a do Kali) |
| O olho ou o `corvos` saíram listrados ou com cores erradas | O terminal precisa de cores de 24 bits (o QTerminal tem); em outro terminal, use `itachi desligar` |
| "corvos: terminal pequeno demais" | Aumente a janela (pelo menos 30 colunas e 10 linhas) |
| Uma tela nova ficou com o papel antigo | O XFCE cria uma entrada por monitor e resolução: rode `bash instalar-itachi.sh papel` de novo |
| O botão do menu continua com o dragão | Rode `xfce4-panel -r` ou saia e entre de novo |
| A foto não mudou no menu | Saia e entre de novo; se o passo disse "sem o AccountsService", só o `~/.face` mudou |
| O atalho do Windows continua com a máscara | O Windows guarda os ícones: espere um pouco ou reinicie o Explorer |
| "tema: a Máscara verde não está instalada" | Instale pelo Windows ([../kali-visual/](../kali-visual/)) e rode `bash instalar-itachi.sh prompt` de novo |
| Depois de reinstalar a Máscara, o terminal mistura os dois temas | O instalador da Máscara pôs o bloco dela de volta no `.zshrc`: `bash instalar-itachi.sh prompt` pausa de novo (o `tema matrix` continua trazendo a Máscara) |
| Um passo do instalador diz "o tema matrix está ativo" | Rode `tema itachi` e depois o passo de novo |

## O que fica igual

GRUB (fica escondido pelo [aplicar-boot-rapido.sh](../kali-acesso/)), animação de inicialização, cursor, fontes,
atalhos de teclado, programas e configurações de rede e de segurança.

## Onde o tema mexe no Kali

| Onde | O quê | Como volta |
|---|---|---|
| `/usr/local/share/itachi/` | `itachi.zsh`, `tema.zsh`, `itachi.ans`, `tsukuyomi.ans`, `sharingan.svg` | apagado no desfazer |
| `/usr/local/bin/corvos`, `/usr/local/bin/genjutsu` | o descanso de tela e o efeito nos resultados | apagados no desfazer |
| `/usr/share/backgrounds/itachi/` | os dois papéis de parede | apagado no desfazer |
| `/usr/share/qtermwidget6/color-schemes/` | `Itachi`, `ItachiRoot` e `Tsukuyomi` (`.colorscheme`) | apagados no desfazer |
| `~/.zshrc`, `/root/.zshrc` | um bloco de 3 linhas `# >>> itachi >>>` no fim, que lê o `tema.zsh`; o bloco da Máscara fica comentado com `#itachi# ` | bloco tirado; cópias `.zshrc.antes-itachi` ficam |
| `~/.config/qterminal.org/qterminal.ini` e o do root | `colorScheme=` | valor de antes, guardado em `~/.config/itachi-tema/` |
| `~/.itachi-tsukuyomi`, `/root/.itachi-tsukuyomi` | existem só com o modo tsukuyomi ligado | apagados no desfazer |
| `~/.itachi-genjutsu-desligado` (e o do root) | existe só com o genjutsu desligado | apagado no desfazer |
| `~/.kali-tema` (e o do root) | existe só com a Máscara escolhida pelo `tema matrix` | apagado no desfazer |
| `~/.config/itachi-tema/xfconf-itachi.tsv` | janelas, ícones e painel do Itachi, guardados enquanto o `tema matrix` está ativo | apagado no desfazer |
| `~/.face` e a foto da conta (AccountsService) | o Sharingan | fotos de antes, guardadas em `~/.config/itachi-tema/` |
| Configurações do XFCE (xfconf) | tema, ícones, bordas, papel, painel, botão do menu, gráfico da CPU | valores de antes, guardados em `~/.config/itachi-tema/xfconf.tsv` |
| `/etc/lightdm/lightdm-gtk-greeter.conf`, `/etc/xrdp/xrdp.ini` | fundo, tema, ícones e foto; cores e título do xrdp | cópias `.antes-itachi` |
| `/usr/share/themes/Kali-Itachi`, `/usr/share/icons/Kali-Itachi` | só no Kali antigo, sem os temas vermelhos oficiais | apagados no desfazer |

## Arquivos desta pasta

| Arquivo | O que é |
|---|---|
| [instalar-itachi.sh](instalar-itachi.sh) | o instalador, roda dentro do Kali (`bash instalar-itachi.sh <passo>`) |
| [enviar-para-kali.ps1](enviar-para-kali.ps1), [enviar-para-kali.sh](enviar-para-kali.sh) | levam a pasta do Windows para `~/kali-itachi` no Kali |
| [itachi.zsh](itachi.zsh) | prompt, cores da digitação e do `man`, o olho com os dados da máquina e o comando `tsukuyomi` |
| [tema.zsh](tema.zsh) | o comando `tema`: é ele que o `.zshrc` lê, e ele carrega o `itachi.zsh` ou o `mascara.zsh` da Máscara verde |
| [corvos](corvos) | o descanso de tela (Python, só a biblioteca padrão); `corvos --foto 100x30` gera um quadro sem abrir a animação |
| [genjutsu](genjutsu) | os corvos nos resultados (Python, só a biblioteca padrão), feito a partir do `matrix` da Máscara: a captura e a leitura da saída são as mesmas, a animação é nova |
| [itachi.ans](itachi.ans), [tsukuyomi.ans](tsukuyomi.ans) | o olho do terminal, normal e invertido (blocos com cores de 24 bits) |
| [Itachi.colorscheme](Itachi.colorscheme), [ItachiRoot.colorscheme](ItachiRoot.colorscheme), [Tsukuyomi.colorscheme](Tsukuyomi.colorscheme) | cores do QTerminal |
| [papel-itachi.svg](papel-itachi.svg), [papel-tsukuyomi.svg](papel-tsukuyomi.svg) | papéis de parede (1920x1080, viram PNG de 2560x1440 na instalação) |
| [sharingan.svg](sharingan.svg) | ícone do botão do menu e da tela de login |
| [foto-itachi.png](foto-itachi.png) | a sua foto de usuário (256 px) |
| [kali-itachi.ico](kali-itachi.ico) | ícone do atalho no Windows (16 a 256 px) |
| [gerar-itachi.py](gerar-itachi.py) | desenha o olho, os ícones, a foto e os papéis; para mudar a arte, edite e rode `python gerar-itachi.py` |
| [recolorir.py](recolorir.py) | cópia carmim de um tema ou das pastas, para Kali antigo sem o Kali-Red-Dark |
| [previa.jpg](previa.jpg), [previa-extras.jpg](previa-extras.jpg), [previa-genjutsu.jpg](previa-genjutsu.jpg) | as montagens desta página |
