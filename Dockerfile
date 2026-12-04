
FROM python:3.11-slim

# Configuracoes do ambiente Python.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=5000

WORKDIR /app

# Instala as dependencias em uma camada separada.
COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

# Cria um usuario sem privilegios administrativos.
RUN groupadd --system eventpass \
    && useradd --system --gid eventpass eventpass \
    && chown eventpass:eventpass /app

# Copia somente o codigo necessario para a execucao.
COPY --chown=eventpass:eventpass app/ ./app/

# Executa a aplicacao sem privilegios de root.
USER eventpass

EXPOSE 5000

# Inicializa o SQLite e inicia o servidor ASGI.
CMD ["sh", "-c", "python -c 'from app.services import cadastrar_eventos_iniciais; cadastrar_eventos_iniciais()' && exec python -m uvicorn app.main:app --host 0.0.0.0 --port \"$PORT\""]
