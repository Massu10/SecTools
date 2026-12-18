FROM python:3.12-slim

WORKDIR /opt/web-labs
COPY servidor_web_labs.py rotas_expansao.py rotas_novas_divisoes.py rotas_expansao_final.py rotas_trilhas_avancadas.py rotas_abrangencia_total.py rotas_capstone_final.py gerador_artefatos_web.py rotas_legado.py /opt/web-labs/

EXPOSE 8085
CMD ["python3", "/opt/web-labs/servidor_web_labs.py", "--host", "0.0.0.0", "--porta", "8085"]
