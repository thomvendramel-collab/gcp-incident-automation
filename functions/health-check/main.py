"""
Cloud Function para health checks automatizados

Esta função monitora a saúde de serviços e recursos GCP,
verificando métricas como latência, taxa de erro e disponibilidade.
"""

import os
import json
import time
import logging
from google.cloud import monitoring_v3
from google.cloud import compute_v1

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT")
LATENCY_THRESHOLD_MS = float(os.environ.get("LATENCY_THRESHOLD_MS", "1000"))
ERROR_RATE_THRESHOLD = float(os.environ.get("ERROR_RATE_THRESHOLD", "10"))


def check_service_health(request):
    """
    Verifica saúde de serviços e envia alertas quando necessário
    
    Args:
        request: HTTP request (Flask) ou CloudEvent
        
    Returns:
        dict: Status da verificação e lista de alertas
    """
    try:
        if not PROJECT_ID:
            raise ValueError("GOOGLE_CLOUD_PROJECT não configurado")
        
        logger.info(f"Iniciando health check para projeto: {PROJECT_ID}")
        
        alerts = []
        
        # Verificar latência de load balancers
        latency_alerts = check_load_balancer_latency()
        alerts.extend(latency_alerts)
        
        # Verificar taxa de erro
        error_alerts = check_error_rate()
        alerts.extend(error_alerts)
        
        # Verificar disponibilidade de serviços
        availability_alerts = check_service_availability()
        alerts.extend(availability_alerts)
        
        # Se houver alertas, enviar notificações
        if alerts:
            logger.warning(f"Encontrados {len(alerts)} problemas")
            send_notifications(alerts)
        else:
            logger.info("Todos os serviços estão saudáveis")
        
        return {
            "status": "completed",
            "timestamp": time.time(),
            "alerts_count": len(alerts),
            "alerts": alerts
        }
        
    except Exception as e:
        logger.error(f"Erro no health check: {e}", exc_info=True)
        return {
            "status": "error",
            "error": str(e)
        }


def check_load_balancer_latency():
    """Verifica latência de load balancers HTTP(S)"""
    alerts = []
    
    try:
        client = monitoring_v3.MetricServiceClient()
        project_name = f"projects/{PROJECT_ID}"
        
        filter_str = (
            'resource.type="http_load_balancer" AND '
            'metric.type="loadbalancing.googleapis.com/https/total_latency"'
        )
        
        now = time.time()
        interval = monitoring_v3.TimeInterval({
            "end_time": {"seconds": int(now)},
            "start_time": {"seconds": int(now - 300)}  # Últimos 5 minutos
        })
        
        results = client.list_time_series(
            request={
                "name": project_name,
                "filter": filter_str,
                "interval": interval,
                "view": monitoring_v3.ListTimeSeriesRequest.TimeSeriesView.FULL,
            }
        )
        
        for result in results:
            if result.points:
                latest_value = result.points[0].value.double_value
                if latest_value > LATENCY_THRESHOLD_MS:
                    alerts.append({
                        "type": "high_latency",
                        "resource": result.resource.labels.get("backend_name", "unknown"),
                        "metric": "latency",
                        "value": latest_value,
                        "threshold": LATENCY_THRESHOLD_MS,
                        "severity": "warning"
                    })
        
    except Exception as e:
        logger.error(f"Erro ao verificar latência: {e}")
    
    return alerts


def check_error_rate():
    """Verifica taxa de erro 5xx em load balancers"""
    alerts = []
    
    try:
        client = monitoring_v3.MetricServiceClient()
        project_name = f"projects/{PROJECT_ID}"
        
        filter_str = (
            'resource.type="http_load_balancer" AND '
            'metric.type="loadbalancing.googleapis.com/https/request_count" AND '
            'metric.labels.response_code_class="5xx"'
        )
        
        now = time.time()
        interval = monitoring_v3.TimeInterval({
            "end_time": {"seconds": int(now)},
            "start_time": {"seconds": int(now - 300)}
        })
        
        results = client.list_time_series(
            request={
                "name": project_name,
                "filter": filter_str,
                "interval": interval,
                "view": monitoring_v3.ListTimeSeriesRequest.TimeSeriesView.FULL,
            }
        )
        
        total_errors = 0
        for result in results:
            if result.points:
                total_errors += result.points[0].value.int64_value
        
        if total_errors > ERROR_RATE_THRESHOLD:
            alerts.append({
                "type": "high_error_rate",
                "metric": "error_rate",
                "value": total_errors,
                "threshold": ERROR_RATE_THRESHOLD,
                "severity": "critical"
            })
        
    except Exception as e:
        logger.error(f"Erro ao verificar taxa de erro: {e}")
    
    return alerts


def check_service_availability():
    """Verifica disponibilidade de serviços via uptime checks"""
    alerts = []
    
    try:
        client = monitoring_v3.MetricServiceClient()
        project_name = f"projects/{PROJECT_ID}"
        
        filter_str = (
            'resource.type="uptime_url" AND '
            'metric.type="monitoring.googleapis.com/uptime_check/check_passed"'
        )
        
        now = time.time()
        interval = monitoring_v3.TimeInterval({
            "end_time": {"seconds": int(now)},
            "start_time": {"seconds": int(now - 300)}
        })
        
        results = client.list_time_series(
            request={
                "name": project_name,
                "filter": filter_str,
                "interval": interval,
                "view": monitoring_v3.ListTimeSeriesRequest.TimeSeriesView.FULL,
            }
        )
        
        for result in results:
            if result.points:
                check_passed = result.points[0].value.bool_value
                if not check_passed:
                    alerts.append({
                        "type": "service_down",
                        "resource": result.resource.labels.get("host", "unknown"),
                        "metric": "uptime_check",
                        "value": False,
                        "severity": "critical"
                    })
        
    except Exception as e:
        logger.error(f"Erro ao verificar disponibilidade: {e}")
    
    return alerts


def send_notifications(alerts):
    """Envia notificações via Pub/Sub para função de notificação"""
    try:
        from google.cloud import pubsub_v1
        
        publisher = pubsub_v1.PublisherClient()
        topic_path = publisher.topic_path(PROJECT_ID, "incident-notifications")
        
        message_data = {
            "alerts": alerts,
            "timestamp": time.time(),
            "source": "health-check"
        }
        
        future = publisher.publish(
            topic_path,
            json.dumps(message_data).encode("utf-8")
        )
        
        logger.info(f"Notificação enviada: {future.result()}")
        
    except Exception as e:
        logger.error(f"Erro ao enviar notificação: {e}")


# Para Cloud Functions HTTP trigger
def health_check_http(request):
    """HTTP entry point para Cloud Function"""
    return check_service_health(request)

