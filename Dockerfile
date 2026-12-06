FROM python:3.12-slim
WORKDIR /app
COPY . /app
ENV PYTHONPATH=/app/src
ENTRYPOINT ["python", "-m", "nbrain_mena_esg.mcp_server"]
