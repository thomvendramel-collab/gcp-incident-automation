#!/bin/bash

# Script para configurar secrets no Secret Manager

set -e

PROJECT_ID=$(gcloud config get-value project 2>/dev/null)

if [ -z "$PROJECT_ID" ]; then
    echo "Erro: Nenhum projeto configurado"
    exit 1
fi

echo "=== Configurando Secrets ==="
echo "Projeto: ${PROJECT_ID}"
echo ""

# Habilitar Secret Manager API
echo "Habilitando Secret Manager API..."
gcloud services enable secretmanager.googleapis.com --project=${PROJECT_ID}

# Criar secret para Slack webhook (se não existir)
SECRET_NAME="slack-webhook-url"

if ! gcloud secrets describe ${SECRET_NAME} --project=${PROJECT_ID} &>/dev/null; then
    echo "Criando secret: ${SECRET_NAME}..."
    echo -n "Digite o webhook URL do Slack (ou pressione Enter para pular): "
    read WEBHOOK_URL
    
    if [ -n "$WEBHOOK_URL" ]; then
        echo -n "$WEBHOOK_URL" | gcloud secrets create ${SECRET_NAME} \
            --data-file=- \
            --project=${PROJECT_ID} \
            --replication-policy="automatic"
        
        echo "Secret criado com sucesso"
    else
        echo "Secret não criado. Você pode criá-lo depois com:"
        echo "  echo -n 'WEBHOOK_URL' | gcloud secrets create ${SECRET_NAME} --data-file=-"
    fi
else
    echo "Secret ${SECRET_NAME} já existe"
fi

echo ""
echo "=== Secrets configurados ==="
echo ""
echo "Para atualizar um secret:"
echo "  echo -n 'NOVO_VALOR' | gcloud secrets versions add ${SECRET_NAME} --data-file=-"

