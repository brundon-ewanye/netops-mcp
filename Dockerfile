FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Utilisateur non-root : bonne pratique de sécurité
RUN useradd -m app && chown -R app /app
USER app
CMD ["python", "-m", "server.mcp_server"]
