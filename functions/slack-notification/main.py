"""
Cloud Function para enviar notificações para Slack

Esta função recebe eventos de incidentes e envia notificações
formatadas para um canal do Slack via webhook.
"""

import os
import json
import logging
import time
import requests
from google.cloud import secretmanager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT")
SECRET_NAME = os.environ.get("SLACK_WEBHOOK_SECRET_NAME", "slack-webhook-url")


def get_slack_webhook_url():
    """Obtém URL do webhook do Slack do Secret Manager"""
    try:
        client = secretmanager.SecretManagerServiceClient()
        name = f"projects/{PROJECT_ID}/secrets/{SECRET_NAME}/versions/latest"
        
        response = client.access_secret_version(request={"name": name})
        return response.payload.data.decode("UTF-8")
        
    except Exception as e:
        logger.error(f"Erro ao obter webhook URL: {e}")
        return None


def send_slack_notification(request):
    """
    Envia notificação para Slack
    
    Args:
        request: HTTP request com dados do incidente
        
    Returns:
        dict: Status da notificação
    """
    try:
        # Parse do request
        if hasattr(request, 'get_json'):
            data = request.get_json()
        else:
            data = json.loads(request) if isinstance(request, str) else request
        
        webhook_url = get_slack_webhook_url()
        if not webhook_url:
            raise ValueError("Webhook URL do Slack não configurado")
        
        # Formatar mensagem
        message = format_slack_message(data)
        
        # Enviar para Slack
        response = requests.post(webhook_url, json=message, timeout=10)
        response.raise_for_status()
        
        logger.info("Notificação enviada para Slack com sucesso")
        
        return {
            "status": "sent",
            "timestamp": time.time()
        }
        
    except Exception as e:
        logger.error(f"Erro ao enviar notificação para Slack: {e}", exc_info=True)
        return {
            "status": "error",
            "error": str(e)
        }


def format_slack_message(data):
    """Formata mensagem para o formato do Slack"""
    alerts = data.get("alerts", [])
    source = data.get("source", "unknown")
    
    # Determinar cor baseado na severidade
    color = "good"  # verde
    if any(alert.get("severity") == "critical" for alert in alerts):
        color = "danger"  # vermelho
    elif any(alert.get("severity") == "warning" for alert in alerts):
        color = "warning"  # amarelo
    
    # Título
    title = "Alertas de Incidentes Detectados"
    if len(alerts) == 1:
        title = f"Alerta: {alerts[0].get('type', 'unknown')}"
    
    # Campos de alertas
    fields = []
    for alert in alerts:
        alert_type = alert.get("type", "unknown")
        resource = alert.get("resource", "unknown")
        value = alert.get("value", "N/A")
        threshold = alert.get("threshold", "")
        
        field_value = f"Valor: {value}"
        if threshold:
            field_value += f" | Threshold: {threshold}"
        
        fields.append({
            "title": f"{alert_type} - {resource}",
            "value": field_value,
            "short": False
        })
    
    message = {
        "text": title,
        "attachments": [
            {
                "color": color,
                "title": title,
                "fields": fields,
                "footer": f"GCP Incident Automation | {source}",
                "ts": int(time.time())
            }
        ]
    }
    
    return message


# Para Pub/Sub trigger
def slack_notification_pubsub(event, context):
    """Entry point para trigger via Pub/Sub"""
    try:
        if hasattr(event, 'data'):
            data = json.loads(event.data.decode('utf-8'))
        else:
            data = event
        
        return send_slack_notification(data)
        
    except Exception as e:
        logger.error(f"Erro no handler Pub/Sub: {e}")
        return {"status": "error", "error": str(e)}

