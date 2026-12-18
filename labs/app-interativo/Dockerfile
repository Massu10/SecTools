FROM python:3.12-slim

WORKDIR /opt/app-interativo
COPY app_interativo.py /opt/app-interativo/

EXPOSE 8086
CMD ["python3", "/opt/app-interativo/app_interativo.py", "--host", "0.0.0.0", "--porta", "8086"]
