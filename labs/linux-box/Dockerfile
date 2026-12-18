FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends openssh-server iproute2 procps openssl \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /var/run/sshd /opt/linux-box /opt/auditoria /var/log/amanhecer

# Cria usuário não-root para prática defensiva via SSH local
RUN useradd -m -s /bin/bash analista \
    && echo "analista:amanhecer2026" | chpasswd

# Configura SSHD na porta 2222 sem login root
RUN printf "Port 2222\nPermitRootLogin no\nPasswordAuthentication yes\nPubkeyAuthentication yes\nAllowUsers analista\nPrintMotd no\n" > /etc/ssh/sshd_config.d/99-amanhecer.conf \
    && ssh-keygen -A

WORKDIR /opt/linux-box
COPY linux_box_fixtures.py entrypoint.py /opt/linux-box/

EXPOSE 2222 8088

CMD ["python", "/opt/linux-box/entrypoint.py"]
