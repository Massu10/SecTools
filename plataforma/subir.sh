#!/usr/bin/env bash
# subir.sh — Lançador Linux/macOS da Amanhecer Labs (equivalente ao subir.ps1).
# Uso:
#   ./plataforma/subir.sh
#   ./plataforma/subir.sh --rebuild
#   ./plataforma/subir.sh --atacante
#   ./plataforma/subir.sh --parar

set -euo pipefail

PLATAFORMA_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REBUILD=0
PARAR=0
ATACANTE=0

usage() {
  cat <<'EOF'
Uso: ./plataforma/subir.sh [opcoes]

Opcoes:
  -r, --rebuild   Recompila e recria a plataforma + MongoDB apos alterar codigo
  -a, --atacante  Tambem sobe o container opcional de ferramentas (profile atacante)
  -p, --parar     Encerra toda a stack Docker da Amanhecer Labs
  -h, --ajuda     Mostra esta ajuda

Variaveis opcionais:
  HOST_KALI_IP    Override manual do IP do host alcancavel pela VM Kali
  LAB_BIND_IP     Endereco de bind dos alvos (padrao: 0.0.0.0)
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -r|--rebuild)  REBUILD=1 ;;
    -p|--parar)    PARAR=1 ;;
    -a|--atacante) ATACANTE=1 ;;
    -h|--ajuda|--help) usage; exit 0 ;;
    *)
      echo "[erro] Opcao desconhecida: $1" >&2
      usage
      exit 1
      ;;
  esac
  shift
done

# Verificacao de pre-requisitos
if ! command -v docker >/dev/null 2>&1; then
  echo "[erro] Docker nao encontrado. Instale o Docker Engine (Linux) ou Docker Desktop (macOS)." >&2
  exit 1
fi

if ! docker compose version >/dev/null 2>&1; then
  echo "[erro] Plugin 'docker compose' (v2) nao encontrado. Atualize sua instalacao do Docker." >&2
  exit 1
fi

if ! docker info >/dev/null 2>&1; then
  echo "[erro] O daemon do Docker nao esta em execucao. Inicie o servico (ex.: sudo systemctl start docker)." >&2
  exit 1
fi

detectar_ip_kali() {
  local ips=""
  if command -v hostname >/dev/null 2>&1; then
    ips="$(hostname -I 2>/dev/null || true)"
  fi
  if [[ -z "${ips// }" ]] && command -v ip >/dev/null 2>&1; then
    ips="$(ip -4 -o addr show scope global 2>/dev/null | awk '{print $4}' | cut -d/ -f1 | tr '\n' ' ' || true)"
  fi
  if [[ -z "${ips// }" ]] && command -v ifconfig >/dev/null 2>&1; then
    ips="$(ifconfig 2>/dev/null | awk '/inet / && $2 != "127.0.0.1" {print $2}' | tr '\n' ' ' || true)"
  fi

  local ip
  for ip in $ips; do
    if [[ "$ip" == 192.168.56.* || "$ip" == 192.168.150.* ]]; then
      echo "$ip"
      return
    fi
  done
  for ip in $ips; do
    if [[ "$ip" == 192.168.* || "$ip" == 10.* ]]; then
      echo "$ip"
      return
    fi
  done
  echo "127.0.0.1"
}

cd "$PLATAFORMA_DIR"

if [[ "$PARAR" -eq 1 ]]; then
  echo "[info] Encerrando containers da Amanhecer Labs..."
  docker compose --profile atacante down
  exit 0
fi

export HOST_KALI_IP="${HOST_KALI_IP:-$(detectar_ip_kali)}"
export LAB_BIND_IP="${LAB_BIND_IP:-0.0.0.0}"

ALVOS=(alvo-rede web-labs app-interativo linux-box siem-lab cloud-api-lab)

echo "[info] Preparando imagens dos 6 alvos (standby) e da plataforma..."
docker compose build "${ALVOS[@]}" plataforma
docker compose create "${ALVOS[@]}" >/dev/null

if [[ "$REBUILD" -eq 1 ]]; then
  docker compose up --build -d mongodb plataforma
else
  docker compose up -d mongodb plataforma
fi

if [[ "$ATACANTE" -eq 1 ]]; then
  echo "[info] Subindo container opcional de ferramentas (amanhecer-lab01-atacante)..."
  docker compose --profile atacante up -d --build atacante
fi

echo ""
echo "[ok] Amanhecer Labs rodando em:  http://127.0.0.1:8000"
echo "[ok] IP alvo para sua VM Kali:   ${HOST_KALI_IP} (portas liberadas ao clicar em Iniciar Lab)"
echo "[ok] MongoDB ativo em:           mongodb://127.0.0.1:27017"
echo "[ok] Alvos dos labs em standby:  inicie/pare qualquer lab com 1 clique pelo botao Iniciar Lab"
if [[ "$ATACANTE" -eq 1 ]]; then
  echo "[ok] Shell atacante:             docker compose -f plataforma/docker-compose.yml --profile atacante exec atacante bash"
fi
