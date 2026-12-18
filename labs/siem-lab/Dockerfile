FROM python:3.12-slim

WORKDIR /opt/siem-lab

COPY siem_server.py /opt/siem-lab/siem_server.py

RUN useradd -r -s /usr/sbin/nologin siemuser && chown -R siemuser:siemuser /opt/siem-lab

USER siemuser

EXPOSE 8087

CMD ["python", "/opt/siem-lab/siem_server.py"]
