#!/bin/sh
set -e

ENV="${ENVIRONMENT:-${NODE_ENV:-production}}"

echo "Iniciando aplicação no ambiente: $ENV"

if [ "$ENV" = "production" ] || [ "$ENV" = "staging" ]; then
  echo "Ainda não existe configuração para ambiente de Production ou Staging"
else
  exec python main.py
fi
