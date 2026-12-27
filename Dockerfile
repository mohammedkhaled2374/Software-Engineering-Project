FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN --mount=type=secret,id=ca,target=/etc/ssl/certs/ca-certificates.crt python -m pip install --no-cache-dir -r requirements.txt && useradd --create-home quizzo && mkdir instance && chown quizzo instance
COPY --chown=quizzo:quizzo . .
ENV PYTHONPATH=/srv/src DATABASE_PATH=/srv/instance/quizzo.db
USER quizzo
EXPOSE 8000
HEALTHCHECK --interval=5s --timeout=5s CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/login')"
CMD ["gunicorn","--bind=0.0.0.0:8000","--threads=8","run:app"]
