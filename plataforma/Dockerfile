# Estágio 1: compila o frontend React + Vite
FROM node:22-slim AS frontend-builder

WORKDIR /frontend
COPY plataforma/frontend/package.json plataforma/frontend/package-lock.json* ./
RUN npm install
COPY plataforma/frontend ./
RUN npm run build

# Estágio 2: imagem final Python (FastAPI) servindo a API + frontend compilado
FROM python:3.12-slim

WORKDIR /app

COPY plataforma/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY plataforma/app ./app
COPY plataforma/run.py ./run.py
COPY --from=frontend-builder /static ./static
COPY labs /labs

ENV SECTOOLS_LABS_DIR=/labs
ENV LAB_TARGET_HOST=alvo-rede
EXPOSE 8000

CMD ["python", "run.py", "--host", "0.0.0.0", "--porta", "8000"]
