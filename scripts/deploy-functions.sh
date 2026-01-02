#!/bin/bash

# Script para fazer deploy de todas as Cloud Functions

set -e

PROJECT_ID=$(gcloud config get-value project 2>/dev/null)

if [ -z "$PROJECT_ID" ]; then
    echo "Erro: Nenhum projeto configurado"
    echo "Execute: gcloud config set project SEU-PROJECT-ID"
    exit 1
fi

REGION=${GCP_REGION:-us-central1}
RUNTIME="python311"

echo "=== Deploy de Cloud Functions ==="
echo "Projeto: ${PROJECT_ID}"
echo "Região: ${REGION}"
echo ""

# Função: health-check
echo "Deployando health-check..."
gcloud functions deploy health-check \
    --gen2 \
    --runtime=${RUNTIME} \
    --region=${REGION} \
    --source=./functions/health-check \
    --entry-point=check_service_health \
    --trigger-http \
    --allow-unauthenticated \
    --set-env-vars GOOGLE_CLOUD_PROJECT=${PROJECT_ID} \
    --memory=256MB \
    --timeout=540s

echo ""

# Função: auto-remediation
echo "Deployando auto-remediation..."
gcloud functions deploy auto-remediation \
    --gen2 \
    --runtime=${RUNTIME} \
    --region=${REGION} \
    --source=./functions/auto-remediation \
    --entry-point=auto_remediate \
    --trigger-topic=remediation-topic \
    --set-env-vars GOOGLE_CLOUD_PROJECT=${PROJECT_ID},GCE_ZONE=${GCE_ZONE:-us-central1-a} \
    --memory=512MB \
    --timeout=540s

echo ""

# Função: slack-notification
echo "Deployando slack-notification..."
gcloud functions deploy slack-notification \
    --gen2 \
    --runtime=${RUNTIME} \
    --region=${REGION} \
    --source=./functions/slack-notification \
    --entry-point=slack_notification_pubsub \
    --trigger-topic=incident-notifications \
    --set-env-vars GOOGLE_CLOUD_PROJECT=${PROJECT_ID} \
    --memory=256MB \
    --timeout=60s

echo ""
echo "=== Deploy concluído ==="
echo ""
echo "Para testar as funções:"
echo "  gcloud functions call health-check --gen2 --region=${REGION}"

