#!/bin/bash

# Script para criar Cloud Scheduler jobs

set -e

PROJECT_ID=$(gcloud config get-value project 2>/dev/null)

if [ -z "$PROJECT_ID" ]; then
    echo "Erro: Nenhum projeto configurado"
    exit 1
fi

REGION=${GCP_REGION:-us-central1}
TIMEZONE="America/Sao_Paulo"

echo "=== Criando Cloud Scheduler Jobs ==="
echo "Projeto: ${PROJECT_ID}"
echo ""

# Obter URL da função health-check
FUNCTION_URL=$(gcloud functions describe health-check --gen2 --region=${REGION} --format="value(serviceConfig.uri)" 2>/dev/null || echo "")

if [ -z "$FUNCTION_URL" ]; then
    echo "Erro: Função health-check não encontrada. Execute deploy-functions.sh primeiro."
    exit 1
fi

# Job: Health Check a cada 5 minutos
echo "Criando job: health-check-periodic..."
gcloud scheduler jobs create http health-check-periodic \
    --location=${REGION} \
    --schedule="*/5 * * * *" \
    --uri="${FUNCTION_URL}" \
    --http-method=POST \
    --time-zone=${TIMEZONE} \
    --description="Health check periódico a cada 5 minutos" \
    --attempt-deadline=600s \
    --max-retry-attempts=3 \
    || echo "Job já existe, pulando..."

echo ""

# Job: Limpeza de recursos (diário às 2h)
echo "Criando job: daily-cleanup..."
gcloud scheduler jobs create http daily-cleanup \
    --location=${REGION} \
    --schedule="0 2 * * *" \
    --uri="${FUNCTION_URL}" \
    --http-method=POST \
    --time-zone=${TIMEZONE} \
    --description="Limpeza diária de recursos órfãos" \
    --attempt-deadline=600s \
    || echo "Job já existe, pulando..."

echo ""
echo "=== Jobs criados ==="
echo ""
echo "Para listar jobs:"
echo "  gcloud scheduler jobs list --location=${REGION}"

