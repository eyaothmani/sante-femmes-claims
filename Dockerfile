FROM node:22-slim AS site
WORKDIR /web
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir "numpy>=1.26" "duckdb>=1.0" "fastapi>=0.115" "uvicorn>=0.30" "fastembed>=0.4"
COPY src/top10/ src/top10/
COPY data/top10/ data/top10/
COPY --from=site /web/dist web/dist
# Le modèle (environ 200 Mo) se télécharge à la première idée, dans un dossier que l'utilisateur peut écrire.
RUN useradd --system --create-home app && mkdir -p data/private && chown app data/private
USER app
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/sante')"
CMD ["uvicorn", "top10.api:app", "--app-dir", "src", "--host", "0.0.0.0", "--port", "8000"]
