FROM python:3.12-slim

WORKDIR /opt/cloud-api-lab

COPY cloud_api_server.py /opt/cloud-api-lab/cloud_api_server.py

RUN useradd -r -s /usr/sbin/nologin clouduser && chown -R clouduser:clouduser /opt/cloud-api-lab

USER clouduser

EXPOSE 8089

CMD ["python", "/opt/cloud-api-lab/cloud_api_server.py"]
