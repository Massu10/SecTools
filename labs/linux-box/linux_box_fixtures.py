"""
linux_box_fixtures.py — Artefatos sintéticos read-only para o container defensivo
amanhecer-linux-box (SSH porta 2222 + HTTP Health/Manifest porta 8088).

Todos os arquivos são 100% fictícios, educacionais e voltados exclusivamente para
auditoria defensiva, hardening Linux e resposta a incidentes.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

# Mapa {caminho_relativo_no_container: conteudo}
# Todos ficam em /opt/auditoria/ ou /var/log/amanhecer/ (somente leitura para o aluno 'analista')
FIXTURE_FILES: dict[str, str] = {
    # --- Lab 459: Auditoria SSH & auth.log ---
    "/var/log/amanhecer/auth.log": (
        "Dec 18 07:40:01 linux-box sshd[1011]: Accepted publickey for deploy from 10.20.0.10 port 51204 ssh2: ED25519 SHA256:amnhKey01\n"
        "Dec 18 07:42:10 linux-box sshd[1045]: Failed password for invalid user admin from 198.51.100.44 port 44012 ssh2\n"
        "Dec 18 07:42:12 linux-box sshd[1046]: Failed password for invalid user root from 198.51.100.44 port 44018 ssh2\n"
        "Dec 18 07:42:15 linux-box sshd[1047]: Disconnecting authenticating user root 198.51.100.44 port 44018: Too many authentication failures [preauth] # FLAG{linux_authlog_spray_198_51_100_44}\n"
        "Dec 18 07:45:00 linux-box sshd[1090]: Accepted publickey for analista from 10.20.0.12 port 53110 ssh2: ED25519 SHA256:amnhAnalista\n"
    ),
    "/opt/auditoria/ssh/sshd_config.sample": (
        "# Amostra sintética de configuração SSHD para auditoria de hardening\n"
        "Port 2222\n"
        "PermitRootLogin no\n"
        "PasswordAuthentication yes  # ACHADO: migrar para chaves ED25519 -> FLAG{linux_sshd_hardening_pubkey}\n"
        "MaxAuthTries 3\n"
        "AllowUsers analista deploy\n"
        "ClientAliveInterval 300\n"
    ),
    "/opt/auditoria/ssh/auditoria_chaves.txt": (
        "Relatório de Auditoria de Chaves SSH — Amanhecer Labs\n"
        "Chaves autorizadas: ED25519 (recomendado), RSA-4096\n"
        "Chave legada encontrada para revogação: ssh-dss legacy-ops-2019\n"
        "Marcador de conformidade SSH: FLAG{linux_ssh_revogacao_dsa_ok}\n"
    ),
    # --- Lab 460: Permissões, Arquivos Sensíveis & Auditoria SUID Sintética ---
    "/opt/auditoria/permissoes/config_app_exemplo.conf": (
        "# Arquivo de configuração sintético com permissão excessiva (0644 em vez de 0600)\n"
        "APP_ENV=staging\n"
        "DB_HOST=172.29.0.40\n"
        "AUDIT_FINDING=chmod_600_requerido\n"
        "FLAG_PERMISSAO=FLAG{linux_perm_chmod_600_segredo}\n"
    ),
    "/opt/auditoria/permissoes/inventario_suid.txt": (
        "# Saída sintética de auditoria: find / -perm -4000 -type f 2>/dev/null\n"
        "/usr/bin/passwd        [esperado - baseline Debian]\n"
        "/usr/bin/su            [esperado - baseline Debian]\n"
        "/usr/local/bin/backup_custom_sim  [ANOMALIA - SUID fora do baseline -> FLAG{linux_suid_fora_baseline_audit}]\n"
    ),
    "/opt/auditoria/permissoes/politica_umask.txt": (
        "Política de Hardening de Filesystem:\n"
        "- umask recomendado para contas administrativas: 027\n"
        "- sticky bit (+t) obrigatório em diretórios compartilhados como /tmp\n"
        "- código de conformidade: FLAG{linux_umask_027_sticky_bit}\n"
    ),
    # --- Lab 461: Auditoria de Cron, Systemd & Persistência ---
    "/opt/auditoria/cron/backup-mensal.cron": (
        "# Arquivo cron sintético para exercício defensivo de caça a persistência\n"
        "0 3 * * * root /usr/local/sbin/rotacao_logs.sh\n"
        "*/5 * * * * deploy /usr/bin/curl -s http://198.51.100.99/ping-simulado # ANOMALIA CRON: FLAG{linux_cron_persistencia_5min}\n"
    ),
    "/opt/auditoria/systemd/telemetry-sync.service": (
        "[Unit]\n"
        "Description=Agente Sintetico de Telemetria (Exercicio de Auditoria Systemd)\n"
        "After=network.target\n\n"
        "[Service]\n"
        "User=analista\n"
        "ExecStart=/bin/echo \"servico_auditoria_nao_homologado: FLAG{linux_systemd_unit_nao_homologada}\"\n"
        "Restart=always\n\n"
        "[Install]\n"
        "WantedBy=multi-user.target\n"
    ),
    "/opt/auditoria/systemd/timers-audit.txt": (
        "Checklist de Revisão de Persistência Linux:\n"
        "1. Verificar /etc/cron*, /var/spool/cron e systemctl list-timers --all\n"
        "2. Validar hash SHA-256 de units em /etc/systemd/system/\n"
        "3. Confirmar selo defensivo: FLAG{linux_timers_auditoria_concluida}\n"
    ),
    # --- Lab 462: Auditoria de Processos, Portas & Logs de Serviço ---
    "/var/log/amanhecer/app-service.log": (
        "2026-12-18T10:15:01Z INFO  api-worker started pid=2104 bind=127.0.0.1:8088\n"
        "2026-12-18T10:16:12Z WARN  unexpected outbound probe to 203.0.113.55:4444 blocked by egress policy\n"
        "2026-12-18T10:16:13Z ALERT egress-guard marcador=FLAG{linux_log_egress_bloqueado_4444}\n"
        "2026-12-18T10:17:00Z INFO  healthcheck status=200 latency_ms=2\n"
    ),
    "/opt/auditoria/rede/ss-snapshot.txt": (
        "Netid State  Recv-Q Send-Q Local Address:Port Peer Address:Port Process\n"
        "tcp   LISTEN 0      128    0.0.0.0:2222       0.0.0.0:*         users:((\"sshd\",pid=101))\n"
        "tcp   LISTEN 0      128    0.0.0.0:8088       0.0.0.0:*         users:((\"python3\",pid=105))\n"
        "tcp   LISTEN 0      128    127.0.0.1:9999     0.0.0.0:*         users:((\"audit-stub\",pid=412)) # FLAG{linux_ss_porta_local_9999}\n"
    ),
    # --- Lab 463: Integridade SHA-256 + Artefatos Reais (PEM / EML / IaC) ---
    "/opt/auditoria/integridade/arquivo_alvo.txt": (
        "Configuração Crítica Protegida por Integridade SHA-256 — Amanhecer Labs\n"
        "Versão: 2026.12\n"
        "Selo: FLAG{linux_integridade_sha256_validada}\n"
    ),
    # --- Lab 464: BOSS Linux Hardening & Resposta a Incidentes ---
    "/opt/auditoria/boss/linha_tempo_incidente.log": (
        "T+00m [AUTH]    Spray SSH vindo de 198.51.100.44 bloqueado por MaxAuthTries=3\n"
        "T+04m [CRON]    Entrada suspeita detectada em /opt/auditoria/cron/backup-mensal.cron\n"
        "T+07m [SYSTEMD] Unit não homologada telemetry-sync.service catalogada para remoção\n"
        "T+10m [CONTAIN] Política de egress bloqueou destino 203.0.113.55:4444 -> FLAG{linux_boss_timeline_correlacionada}\n"
    ),
    "/opt/auditoria/boss/checklist_hardening.txt": (
        "=== CIS Linux Benchmark — Resumo de Hardening Aplicado ===\n"
        "[OK] PermitRootLogin no\n"
        "[OK] Permissões restritas (0600) em segredos e chaves privadas\n"
        "[OK] Auditoria de unidades systemd, timers e crontabs\n"
        "[OK] Firewall de saída (egress filtering) + verificação SHA-256\n"
        "Selo de Hardening CIS: FLAG{linux_boss_cis_hardening_ok}\n"
    ),
    "/opt/auditoria/boss/selo_final.txt": (
        "RELATÓRIO FINAL DE RESPOSTA A INCIDENTES LINUX — AMANHECER LABS\n"
        "Status: Ambiente auditado, contido e endurecido com sucesso.\n"
        "FLAG_BOSS_FINAL=FLAG{linux_boss_guardiao_servidor}\n"
    ),
}

HTTP_MANIFEST_FLAG = "FLAG{linux_http_manifest_8088_ok}"


def materializar_fixtures(raiz: Path | None = None) -> list[str]:
    """Escreve todos os arquivos sintéticos no filesystem (usado no build/start do container)."""
    criados: list[str] = []
    base = raiz or Path("/")
    for caminho_abs, conteudo in FIXTURE_FILES.items():
        destino = base / caminho_abs.lstrip("/")
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(conteudo, encoding="utf-8")
        criados.append(str(destino))

    # Gera manifesto SHA-256 real do arquivo_alvo.txt
    alvo_rel = "opt/auditoria/integridade/arquivo_alvo.txt"
    alvo_path = base / alvo_rel
    digest = hashlib.sha256(alvo_path.read_bytes()).hexdigest()
    manifesto_path = base / "opt/auditoria/integridade/manifesto.sha256"
    manifesto_path.write_text(f"{digest}  /opt/auditoria/integridade/arquivo_alvo.txt\n", encoding="utf-8")
    criados.append(str(manifesto_path))
    return criados
