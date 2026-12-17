# Trilha de CTFs — Lab 01 (Visão Geral)

Esta pasta organiza a expansão do [Lab 01](../README.md) em **5 cenários investigativos** voltados ao aprendizado de fundamentos de segurança em ambiente isolado: **4 cenários guiados** e **1 cenário caixa-preta**.

## Estrutura da trilha

| # | Pasta | Modalidade | Foco conceitual |
|---|---|---|---|
| 1 | [ctf-01-dossie](ctf-01-dossie/README.md) | Guiado | Reconhecimento de serviços, análise de arquivos protegidos e gestão de senhas |
| 2 | [ctf-02-mensagens](ctf-02-mensagens/README.md) | Guiado | Enumeração de rotas web, higiene de publicação e metadados de arquivos |
| 3 | [ctf-03-caixa-postal](ctf-03-caixa-postal/README.md) | Guiado | Triagem de logs, reutilização de credenciais e controle de acesso |
| 4 | [ctf-04-trafego](ctf-04-trafego/README.md) | Guiado | Inspeção de tráfego em texto claro e importância de criptografia em trânsito |
| 5 | [ctf-05-operacao-sombra](ctf-05-operacao-sombra/README.md) | Caixa-Preta | Correlação completa dos conceitos anteriores sem roteiro prévio |

## Referência rápida de recursos (para iniciantes)

- **Descoberta de rede (`nmap`, `nc`):** Servem para verificar quais portas e serviços estão ativos em um alvo do laboratório e observar banners públicos de identificação.
- **Inspeção web (`curl`, `gobuster`/`ffuf`):** Permitem consultar respostas HTTP diretamente pelo terminal e validar se há caminhos ou backups expostos indevidamente.
- **Análise de artefatos (`file`, `strings`, `exiftool`):** Ajudam a identificar o tipo real de um arquivo, extrair cadeias legíveis e revisar metadados que possam vazar informações internas.
- **Análise de pacotes (`tcpdump`, `tshark`):** Mostram o conteúdo de comunicações de rede capturadas, evidenciando o risco de protocolos sem TLS/SSH.
- **Avaliação de credenciais (`john`, `hashcat`, `hydra`):** Demonstram, em ambiente controlado com dados sintéticos, por que senhas curtas, dicionários comuns e hashes sem sal falham diante de auditorias.

## Plataforma web (Amanhecer Labs)

Para acompanhar os 5 CTFs com progresso, pontuação em MongoDB, dicas progressivas e analisador de hashes, suba a plataforma completa via Docker na pasta `plataforma/`:

```bash
cd plataforma
docker compose up --build -d
```

Depois, abra `http://127.0.0.1:8000` no navegador.

