FROM python:3.12-slim

WORKDIR /app
COPY src ./src
COPY pyproject.toml .

ENV PYTHONPATH=/app/src
CMD ["python", "-c", "print('Motor de validacao de schema -- importe schema_validator no seu script.')"]
