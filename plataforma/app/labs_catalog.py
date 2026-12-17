"""
labs_catalog.py — Catálogo de trilhas e laboratórios carregados dinamicamente
da pasta labs/ do repositório, pronto para crescer conforme novos labs forem criados.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

TRILHAS: list[dict[str, Any]] = [
    {
        "id": "trilha-fundamentos",
        "titulo": "Trilha 1 — Fundamentos de Rede & Hashes",
        "descricao": "Comece pelo laboratório base de Netcat e análise de hashes, depois avance para o primeiro cenário investigativo guiado.",
        "nivel": "Iniciante",
        "cor": "#38bdf8",
    },
    {
        "id": "trilha-investigacao",
        "titulo": "Trilha 2 — Web, Logs & Tráfego de Rede",
        "descricao": "Pratique higiene de publicação web, revisão de metadados, triagem de logs e leitura de capturas de rede em texto claro.",
        "nivel": "Intermediário",
        "cor": "#a78bfa",
    },
    {
        "id": "trilha-caixa-preta",
        "titulo": "Trilha 3 — Desafio Caixa-Preta",
        "descricao": "Teste sua metodologia completa sem roteiro passo a passo e consolide suas descobertas em um relatório defensivo.",
        "nivel": "Desafio",
        "cor": "#f59e0b",
    },
]

LABS_CATALOGO: list[dict[str, Any]] = [
    {
        "id": "lab-01-principal",
        "trilha_id": "trilha-fundamentos",
        "titulo": "Lab 01 — Guia Principal (Netcat + Hashes)",
        "resumo": "Laboratório base com 6 serviços locais em rede isolada para praticar banners, HTTP manual, UDP e formatos de hash.",
        "modo": "Base",
        "pontos": 100,
        "readme_rel": "01-netcat-hashes/README.md",
        "gabarito_rel": "01-netcat-hashes/gabarito.md",
        "dicas": [
            "Comece verificando quais portas TCP estão respondendo no alvo e leia o banner inicial.",
            "No serviço HTTP, consulte a página principal e anote os caminhos de backup citados nas notas.",
            "Relacione cada tipo de hash ao formato correto antes de avaliá-lo offline com a wordlist do lab.",
        ],
    },
    {
        "id": "ctf-01-dossie",
        "trilha_id": "trilha-fundamentos",
        "titulo": "CTF 01 — O Dossiê da Corporação",
        "resumo": "Reconhecimento de superfície exposta, coleta de pistas em serviço web e avaliação de arquivos protegidos.",
        "modo": "Guiado",
        "pontos": 120,
        "readme_rel": "01-netcat-hashes/ctfs/ctf-01-dossie/README.md",
        "gabarito_rel": "01-netcat-hashes/ctfs/ctf-01-dossie/gabarito.md",
        "dicas": [
            "Mapeie primeiro as portas abertas e observe mensagens de boas-vindas (banners) que revelem serviços.",
            "Inspecione as respostas HTTP em busca de arquivos de notas ou backups deixados acessíveis.",
            "Ao encontrar um arquivo compactado protegido, avalie a força da senha offline e documente as mitigações.",
        ],
    },
    {
        "id": "ctf-02-mensagens",
        "trilha_id": "trilha-investigacao",
        "titulo": "CTF 02 — Mensagens Interceptadas",
        "resumo": "Enumeração de caminhos web, arquivos temporários esquecidos e análise de metadados com exiftool e strings.",
        "modo": "Guiado",
        "pontos": 140,
        "readme_rel": "01-netcat-hashes/ctfs/ctf-02-mensagens/README.md",
        "gabarito_rel": "01-netcat-hashes/ctfs/ctf-02-mensagens/gabarito.md",
        "dicas": [
            "Leia os cabeçalhos HTTP e o código-fonte da página inicial antes de buscar diretórios extras.",
            "Verifique arquivos comuns de orientação como robots.txt ou pastas de rascunho/backup.",
            "Inspecione arquivos baixados com file, strings e exiftool para localizar metadados fora do conteúdo visível.",
        ],
    },
    {
        "id": "ctf-03-caixa-postal",
        "trilha_id": "trilha-investigacao",
        "titulo": "CTF 03 — A Caixa Postal Fantasma",
        "resumo": "Triagem de registros de acesso, identificação de contas legadas e análise de controle de acesso.",
        "modo": "Guiado",
        "pontos": 150,
        "readme_rel": "01-netcat-hashes/ctfs/ctf-03-caixa-postal/README.md",
        "gabarito_rel": "01-netcat-hashes/ctfs/ctf-03-caixa-postal/gabarito.md",
        "dicas": [
            "Filtre os registros por palavras-chave como erro, login, falha ou horários fora do expediente.",
            "Liste os nomes de contas que aparecem nos logs e compare com os serviços ativos no alvo.",
            "Avalie se há políticas de bloqueio ou reaproveitamento de credenciais entre serviços e registre a correção.",
        ],
    },
    {
        "id": "ctf-04-trafego",
        "trilha_id": "trilha-investigacao",
        "titulo": "CTF 04 — Tráfego na Rede Interna",
        "resumo": "Inspeção de capturas .pcap com tshark/tcpdump e identificação de dados trafegando sem criptografia.",
        "modo": "Guiado",
        "pontos": 160,
        "readme_rel": "01-netcat-hashes/ctfs/ctf-04-trafego/README.md",
        "gabarito_rel": "01-netcat-hashes/ctfs/ctf-04-trafego/gabarito.md",
        "dicas": [
            "Comece listando o resumo de protocolos e conversas presentes no arquivo de captura.",
            "Filtre separadamente fluxos sem criptografia (como HTTP simples ou mensagens UDP).",
            "Observe blocos codificados (como Base64 ou hexadecimal) e documente por que TLS/SSH evitaria a exposição.",
        ],
    },
    {
        "id": "ctf-05-operacao-sombra",
        "trilha_id": "trilha-caixa-preta",
        "titulo": "CTF 05 — Operação Sombra",
        "resumo": "Cenário caixa-preta reunindo reconhecimento, enumeração, correlação de pistas e relatório defensivo final.",
        "modo": "Caixa-Preta",
        "pontos": 250,
        "readme_rel": "01-netcat-hashes/ctfs/ctf-05-operacao-sombra/README.md",
        "gabarito_rel": "01-netcat-hashes/ctfs/ctf-05-operacao-sombra/gabarito.md",
        "dicas": [
            "Siga a ordem de metodologia: reconhecimento de portas, enumeração de serviços e coleta de artefatos.",
            "Mantenha anotações organizadas conectando nomes de contas, rotas e metadados encontrados em cada etapa.",
            "Ao concluir, transforme suas anotações em um resumo defensivo listando cada falha e sua correção.",
        ],
    },
]


def mapa_pontos() -> dict[str, int]:
    return {lab["id"]: int(lab["pontos"]) for lab in LABS_CATALOGO}


def carregar_catalogo(labs_dir: Path) -> dict[str, Any]:
    labs_carregados: list[dict[str, Any]] = []
    for meta in LABS_CATALOGO:
        readme_path = labs_dir / meta["readme_rel"]
        gabarito_path = labs_dir / meta["gabarito_rel"]
        conteudo = (
            readme_path.read_text(encoding="utf-8")
            if readme_path.exists()
            else f"# {meta['titulo']}\n\nArquivo `{meta['readme_rel']}` não encontrado."
        )
        gabarito = (
            gabarito_path.read_text(encoding="utf-8")
            if gabarito_path.exists()
            else ""
        )
        labs_carregados.append(
            {
                "id": meta["id"],
                "trilha_id": meta["trilha_id"],
                "titulo": meta["titulo"],
                "resumo": meta["resumo"],
                "modo": meta["modo"],
                "pontos": meta["pontos"],
                "dicas": meta["dicas"],
                "conteudo": conteudo,
                "gabarito": gabarito,
                "gabarito_caminho": meta["gabarito_rel"],
            }
        )
    return {"trilhas": TRILHAS, "labs": labs_carregados}
