"""
labs_catalog.py — Catálogo modular por laboratório carregado da pasta labs/.

Cada lab concentra tudo sobre si mesmo:
- Roteiro (README.md)
- Como rodar em Docker (comandos, host/IP, portas específicas)
- Flags validáveis via SHA-256 (lidas de flags.json do próprio lab)
- Dicas progressivas
- Gabarito (gabarito.md)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

TRILHAS: list[dict[str, Any]] = [
    {
        "id": "trilha-fundamentos",
        "titulo": "Trilha 1 — Fundamentos de Rede & Hashes",
        "descricao": "Comece pelo Lab 01 em Docker isolado (Netcat + Hashes) e avance para o primeiro CTF investigativo.",
        "nivel": "Iniciante",
        "cor": "#b84dff",
    },
    {
        "id": "trilha-investigacao",
        "titulo": "Trilha 2 — Web, Logs & Tráfego de Rede",
        "descricao": "Pratique higiene de publicação web, revisão de metadados, triagem de logs e leitura de capturas de rede.",
        "nivel": "Intermediário",
        "cor": "#22d3ee",
    },
    {
        "id": "trilha-caixa-preta",
        "titulo": "Trilha 3 — Desafio Caixa-Preta",
        "descricao": "Teste sua metodologia completa sem roteiro passo a passo e consolide suas descobertas.",
        "nivel": "Desafio",
        "cor": "#fbbf24",
    },
]

_COMO_RODAR_LAB01 = {
    "resumo": "Suba a stack Docker completa da Amanhecer Labs para iniciar o alvo isolado (alvo-rede / 172.29.0.20) e o container atacante (172.29.0.10).",
    "comandos": [
        {
            "titulo": "1. Subir a plataforma + Lab 01 (Windows PowerShell)",
            "codigo": ".\\plataforma\\subir.ps1",
        },
        {
            "titulo": "1b. Ou via Docker Compose (Linux / macOS / qualquer terminal)",
            "codigo": "cd plataforma\ndocker compose up --build -d",
        },
        {
            "titulo": "2. Entrar no terminal atacante conectado à rede do lab",
            "codigo": "docker exec -it amanhecer-lab01-atacante bash",
        },
        {
            "titulo": "3. Variáveis úteis dentro do container atacante",
            "codigo": "export ALVO=alvo-rede\nexport MEU_IP=172.29.0.10\nexport WL=/labs/comum/wordlist-lab.txt\nmkdir -p /tmp/lab01 && cd /tmp/lab01",
        },
    ],
    "portas": [
        {"porta": 2121, "nome": "Banner / Descoberta (TCP)"},
        {"porta": 8080, "nome": "Servidor HTTP do Lab (TCP)"},
        {"porta": 9001, "nome": "Portão de PIN (TCP)"},
        {"porta": 9002, "nome": "Entrega de Artefato ZIP (TCP)"},
        {"porta": 4444, "nome": "Console de Auditoria (TCP)"},
    ],
}

_COMO_RODAR_CTF_BASE = {
    "resumo": "Este cenário utiliza o mesmo ambiente Docker isolado da plataforma. Suba os containers e trabalhe a partir do terminal atacante.",
    "comandos": [
        {
            "titulo": "1. Subir os containers da Amanhecer Labs",
            "codigo": "cd plataforma\ndocker compose up --build -d",
        },
        {
            "titulo": "2. Abrir o shell atacante",
            "codigo": "docker exec -it amanhecer-lab01-atacante bash",
        },
    ],
    "portas": [
        {"porta": 2121, "nome": "Banner / Descoberta (TCP)"},
        {"porta": 8080, "nome": "Servidor HTTP do Lab (TCP)"},
    ],
}

LABS_CATALOGO: list[dict[str, Any]] = [
    {
        "id": "lab-01-principal",
        "codigo": "LAB 01",
        "trilha_id": "trilha-fundamentos",
        "titulo": "Lab 01 — Netcat + Quebra de Hashes",
        "resumo": "Laboratório completo com 6 serviços locais em rede isolada para praticar banners, HTTP manual, UDP e formatos de hash.",
        "modo": "Base",
        "readme_rel": "01-netcat-hashes/README.md",
        "gabarito_rel": "01-netcat-hashes/gabarito.md",
        "flags_rel": "01-netcat-hashes/flags.json",
        "como_rodar": _COMO_RODAR_LAB01,
        "dicas": [
            "Comece verificando quais portas TCP estão respondendo no alvo e leia o banner inicial na porta 2121/tcp.",
            "No serviço HTTP (8080/tcp), consulte a página principal e anote os caminhos de backup citados em /notas.txt.",
            "Combine cada artefato (PIN na 9001, ZIP na 9002, UDP 9090 e console 4444) na ordem da trilha para coletar as 4 flags.",
        ],
    },
    {
        "id": "ctf-01-dossie",
        "codigo": "CTF 01",
        "trilha_id": "trilha-fundamentos",
        "titulo": "CTF 01 — O Dossiê da Corporação",
        "resumo": "Reconhecimento de superfície exposta, coleta de pistas em serviço web e avaliação de arquivos protegidos.",
        "modo": "Guiado",
        "readme_rel": "01-netcat-hashes/ctfs/ctf-01-dossie/README.md",
        "gabarito_rel": "01-netcat-hashes/ctfs/ctf-01-dossie/gabarito.md",
        "flags_rel": "01-netcat-hashes/ctfs/ctf-01-dossie/flags.json",
        "como_rodar": _COMO_RODAR_CTF_BASE,
        "dicas": [
            "Mapeie primeiro as portas abertas e observe mensagens de boas-vindas (banners) que revelem serviços.",
            "Inspecione as respostas HTTP em busca de arquivos de notas ou backups deixados acessíveis.",
            "Ao encontrar um arquivo compactado protegido, avalie a força da senha offline e documente as mitigações.",
        ],
    },
    {
        "id": "ctf-02-mensagens",
        "codigo": "CTF 02",
        "trilha_id": "trilha-investigacao",
        "titulo": "CTF 02 — Mensagens Interceptadas",
        "resumo": "Enumeração de caminhos web, arquivos temporários esquecidos e análise de metadados com exiftool e strings.",
        "modo": "Guiado",
        "readme_rel": "01-netcat-hashes/ctfs/ctf-02-mensagens/README.md",
        "gabarito_rel": "01-netcat-hashes/ctfs/ctf-02-mensagens/gabarito.md",
        "flags_rel": "01-netcat-hashes/ctfs/ctf-02-mensagens/flags.json",
        "como_rodar": _COMO_RODAR_CTF_BASE,
        "dicas": [
            "Leia os cabeçalhos HTTP e o código-fonte da página inicial antes de buscar diretórios extras.",
            "Verifique arquivos comuns de orientação como robots.txt ou pastas de rascunho/backup.",
            "Inspecione arquivos baixados com file, strings e exiftool para localizar metadados fora do conteúdo visível.",
        ],
    },
    {
        "id": "ctf-03-caixa-postal",
        "codigo": "CTF 03",
        "trilha_id": "trilha-investigacao",
        "titulo": "CTF 03 — A Caixa Postal Fantasma",
        "resumo": "Triagem de registros de acesso, identificação de contas legadas e análise de controle de acesso.",
        "modo": "Guiado",
        "readme_rel": "01-netcat-hashes/ctfs/ctf-03-caixa-postal/README.md",
        "gabarito_rel": "01-netcat-hashes/ctfs/ctf-03-caixa-postal/gabarito.md",
        "flags_rel": "01-netcat-hashes/ctfs/ctf-03-caixa-postal/flags.json",
        "como_rodar": _COMO_RODAR_CTF_BASE,
        "dicas": [
            "Filtre os registros por palavras-chave como erro, login, falha ou horários fora do expediente.",
            "Liste os nomes de contas que aparecem nos logs e compare com os serviços ativos no alvo.",
            "Avalie se há políticas de bloqueio ou reaproveitamento de credenciais entre serviços e registre a correção.",
        ],
    },
    {
        "id": "ctf-04-trafego",
        "codigo": "CTF 04",
        "trilha_id": "trilha-investigacao",
        "titulo": "CTF 04 — Tráfego na Rede Interna",
        "resumo": "Inspeção de capturas .pcap com tshark/tcpdump e identificação de dados trafegando sem criptografia.",
        "modo": "Guiado",
        "readme_rel": "01-netcat-hashes/ctfs/ctf-04-trafego/README.md",
        "gabarito_rel": "01-netcat-hashes/ctfs/ctf-04-trafego/gabarito.md",
        "flags_rel": "01-netcat-hashes/ctfs/ctf-04-trafego/flags.json",
        "como_rodar": _COMO_RODAR_CTF_BASE,
        "dicas": [
            "Comece listando o resumo de protocolos e conversas presentes no arquivo de captura.",
            "Filtre separadamente fluxos sem criptografia (como HTTP simples ou mensagens UDP).",
            "Observe blocos codificados (como Base64 ou hexadecimal) e documente por que TLS/SSH evitaria a exposição.",
        ],
    },
    {
        "id": "ctf-05-operacao-sombra",
        "codigo": "CTF 05",
        "trilha_id": "trilha-caixa-preta",
        "titulo": "CTF 05 — Operação Sombra",
        "resumo": "Cenário caixa-preta reunindo reconhecimento, enumeração, correlação de pistas e relatório defensivo final.",
        "modo": "Caixa-Preta",
        "readme_rel": "01-netcat-hashes/ctfs/ctf-05-operacao-sombra/README.md",
        "gabarito_rel": "01-netcat-hashes/ctfs/ctf-05-operacao-sombra/gabarito.md",
        "flags_rel": "01-netcat-hashes/ctfs/ctf-05-operacao-sombra/flags.json",
        "como_rodar": _COMO_RODAR_CTF_BASE,
        "dicas": [
            "Siga a ordem de metodologia: reconhecimento de portas, enumeração de serviços e coleta de artefatos.",
            "Correlacione contas, rotas e metadados encontrados em cada etapa para avançar no cenário.",
            "Ao concluir, revise cada falha descoberta e a respectiva recomendação defensiva.",
        ],
    },
]


def carregar_flags_brutas(labs_dir: Path, flags_rel: str) -> list[dict[str, Any]]:
    """Carrega a lista de flags (incluindo sha256) do arquivo flags.json do lab, se existir."""
    path = labs_dir / flags_rel
    if not path.exists():
        return []
    try:
        dados = json.loads(path.read_text(encoding="utf-8"))
        flags = dados.get("flags", [])
        return [f for f in flags if isinstance(f, dict) and f.get("id") and f.get("sha256")]
    except (OSError, json.JSONDecodeError):
        return []


def mapa_flags_todos_labs(labs_dir: Path) -> dict[str, list[dict[str, Any]]]:
    """Retorna { lab_id: [ {id, titulo, descricao, pontos, sha256}, ... ] } para validação server-side."""
    return {
        meta["id"]: carregar_flags_brutas(labs_dir, meta["flags_rel"])
        for meta in LABS_CATALOGO
    }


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

        flags_brutas = carregar_flags_brutas(labs_dir, meta["flags_rel"])
        # Nunca expõe o hash sha256 na resposta pública do catálogo
        flags_publicas = [
            {
                "id": f["id"],
                "titulo": f.get("titulo", f["id"]),
                "descricao": f.get("descricao", ""),
                "pontos": int(f.get("pontos", 0)),
            }
            for f in flags_brutas
        ]
        total_pontos = sum(f["pontos"] for f in flags_publicas)

        labs_carregados.append(
            {
                "id": meta["id"],
                "codigo": meta["codigo"],
                "trilha_id": meta["trilha_id"],
                "titulo": meta["titulo"],
                "resumo": meta["resumo"],
                "modo": meta["modo"],
                "pontos": total_pontos,
                "flags": flags_publicas,
                "flags_caminho": meta["flags_rel"],
                "como_rodar": meta["como_rodar"],
                "dicas": meta["dicas"],
                "conteudo": conteudo,
                "gabarito": gabarito,
                "gabarito_caminho": meta["gabarito_rel"],
            }
        )
    return {"trilhas": TRILHAS, "labs": labs_carregados}
