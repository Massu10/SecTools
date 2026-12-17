#!/usr/bin/env bash
#
# subir-lab.sh — Gerencia o Lab 01 (Netcat + Quebra de Hashes) no Kali / Linux.
#
# Modos:
#   ./subir-lab.sh --docker              Sobe os containers (alvo + atacante)
#   ./subir-lab.sh --docker --rede-local Expoe portas do alvo em 0.0.0.0
#   ./subir-lab.sh --standalone          Roda o alvo diretamente com Python 3 (sem Docker)
#   ./subir-lab.sh --shell               Abre bash no container atacante
#   ./subir-lab.sh --status              Mostra status dos containers
#   ./subir-lab.sh --parar               Derruba os containers Docker
#
set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMPOSE_FILE="$LAB_DIR/docker-compose.yml"
ENV_FILE="$LAB_DIR/.env"

MODO="docker"
BIND_IP="127.0.0.1"
ACAO="subir"

while [ $# -gt 0 ]; do
  case "$1" in
    --docker)
      MODO="docker"
      shift
      ;;
    --standalone)
      MODO="standalone"
      shift
      ;;
    --rede-local)
      BIND_IP="0.0.0.0"
      shift
      ;;
    --host)
      if [ $# -lt 2 ]; then
        echo "[ERRO] --host exige um IP (ex.: --host 10.10.10.20)" >&2
        exit 1
      fi
      BIND_IP="$2"
      shift 2
      ;;
    --shell)
      ACAO="shell"
      shift
      ;;
    --status)
      ACAO="status"
      shift
      ;;
    --parar)
      ACAO="parar"
      shift
      ;;
    -h|--help)
      sed -n '2,15p' "$0"
      exit 0
      ;;
    *)
      echo "[ERRO] Opcao desconhecida: $1" >&2
      exit 1
      ;;
  esac
done

if [ "$MODO" = "standalone" ]; then
  if ! command -v python3 >/dev/null 2>&1; then
    echo "[ERRO] python3 nao encontrado. Instale python3 ou use --docker." >&2
    exit 1
  fi
  HOST_STANDALONE="$BIND_IP"
  if [ "$HOST_STANDALONE" = "127.0.0.1" ]; then
    HOST_STANDALONE="0.0.0.0"
  fi
  echo "[*] Iniciando Lab 01 em modo standalone (bind: $HOST_STANDALONE)..."
  exec python3 -u "$LAB_DIR/servidor/alvo_lab.py" --host "$HOST_STANDALONE" --dados "$LAB_DIR/dados"
fi

if ! command -v docker >/dev/null 2>&1; then
  echo "[ERRO] Docker nao encontrado. Use --standalone para rodar direto com Python 3." >&2
  exit 1
fi

case "$ACAO" in
  parar)
    docker compose -f "$COMPOSE_FILE" down
    ;;
  status)
    docker compose -f "$COMPOSE_FILE" ps
    ;;
  shell)
    docker exec -it sectools-lab01-atacante bash
    ;;
  subir)
    printf 'LAB_BIND_IP=%s\n' "$BIND_IP" > "$ENV_FILE"
    export LAB_BIND_IP="$BIND_IP"
    echo "[*] Subindo Lab 01 via Docker Compose (LAB_BIND_IP=$BIND_IP)..."
    docker compose -f "$COMPOSE_FILE" up -d --build
    echo "[ok] Lab pronto! Para abrir o terminal atacante:"
    echo "     ./subir-lab.sh --shell"
    ;;
esac
