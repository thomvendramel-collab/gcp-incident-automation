"""
Cloud Function para auto-remediation de problemas

Esta função corrige automaticamente problemas comuns detectados,
como reiniciar instâncias não responsivas ou escalar recursos.
"""

import os
import json
import logging
import time
from google.cloud import compute_v1
from google.cloud import monitoring_v3

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT")
ZONE = os.environ.get("GCE_ZONE", "us-central1-a")


def auto_remediate(event, context):
    """
    Corrige automaticamente problemas detectados
    
    Args:
        event: CloudEvent com dados do incidente
        context: Contexto do evento
        
    Returns:
        dict: Resultado da ação de remediation
    """
    try:
        if not PROJECT_ID:
            raise ValueError("GOOGLE_CLOUD_PROJECT não configurado")
        
        # Parse do evento
        if hasattr(event, 'data'):
            data = json.loads(event.data.decode('utf-8'))
        else:
            data = event if isinstance(event, dict) else json.loads(event)
        
        alert_type = data.get("type")
        resource = data.get("resource")
        
        logger.info(f"Iniciando auto-remediation para: {alert_type} em {resource}")
        
        actions_taken = []
        
        # Reiniciar instância não responsiva
        if alert_type == "service_down" and "instance" in resource:
            action = restart_instance(resource)
            if action:
                actions_taken.append(action)
        
        # Escalar recursos em caso de alta latência
        elif alert_type == "high_latency":
            action = scale_resources(resource)
            if action:
                actions_taken.append(action)
        
        # Limpar recursos órfãos
        elif alert_type == "resource_cleanup":
            action = cleanup_orphaned_resources()
            if action:
                actions_taken.append(action)
        
        # Log da ação
        log_remediation_action(alert_type, resource, actions_taken)
        
        return {
            "status": "completed",
            "alert_type": alert_type,
            "resource": resource,
            "actions_taken": actions_taken,
            "timestamp": time.time()
        }
        
    except Exception as e:
        logger.error(f"Erro na auto-remediation: {e}", exc_info=True)
        return {
            "status": "error",
            "error": str(e)
        }


def restart_instance(instance_name):
    """Reinicia uma instância Compute Engine"""
    try:
        compute_client = compute_v1.InstancesClient()
        
        # Verificar status da instância
        instance = compute_client.get(
            project=PROJECT_ID,
            zone=ZONE,
            instance=instance_name
        )
        
        if instance.status == "RUNNING":
            # Verificar se realmente precisa reiniciar (health check)
            if not is_instance_healthy(instance_name):
                logger.info(f"Reiniciando instância: {instance_name}")
                
                operation = compute_client.reset(
                    project=PROJECT_ID,
                    zone=ZONE,
                    instance=instance_name
                )
                
                return {
                    "action": "restart_instance",
                    "instance": instance_name,
                    "operation": operation.name,
                    "status": "initiated"
                }
            else:
                logger.info(f"Instância {instance_name} está saudável, não é necessário reiniciar")
                return None
        else:
            logger.warning(f"Instância {instance_name} não está em estado RUNNING: {instance.status}")
            return None
            
    except Exception as e:
        logger.error(f"Erro ao reiniciar instância {instance_name}: {e}")
        return None


def is_instance_healthy(instance_name):
    """
    Verifica se uma instância está saudável
    Implementação básica - pode ser expandida com health checks customizados
    """
    try:
        # Verificar métricas de CPU e memória
        client = monitoring_v3.MetricServiceClient()
        project_name = f"projects/{PROJECT_ID}"
        
        filter_str = (
            f'resource.type="gce_instance" AND '
            f'resource.labels.instance_id="{instance_name}" AND '
            f'metric.type="compute.googleapis.com/instance/cpu/utilization"'
        )
        
        now = time.time()
        interval = monitoring_v3.TimeInterval({
            "end_time": {"seconds": int(now)},
            "start_time": {"seconds": int(now - 300)}
        })
        
        results = list(client.list_time_series(
            request={
                "name": project_name,
                "filter": filter_str,
                "interval": interval,
            }
        ))
        
        # Se não há métricas recentes, considerar não saudável
        if not results:
            return False
        
        # Verificar se CPU está respondendo (não 100% por muito tempo)
        for result in results:
            if result.points:
                cpu_util = result.points[0].value.double_value
                if cpu_util > 0.95:  # CPU muito alta pode indicar problema
                    return False
        
        return True
        
    except Exception as e:
        logger.error(f"Erro ao verificar saúde da instância: {e}")
        return False


def scale_resources(resource_name):
    """Escala recursos quando necessário (exemplo: node pools do GKE)"""
    try:
        # Esta é uma implementação de exemplo
        # Em produção, você implementaria a lógica específica de escalamento
        logger.info(f"Escalamento de recursos para {resource_name} seria implementado aqui")
        
        # Exemplo: Escalar node pool do GKE
        # from google.cloud import container_v1
        # client = container_v1.ClusterManagerClient()
        # ... lógica de escalamento ...
        
        return {
            "action": "scale_resources",
            "resource": resource_name,
            "status": "not_implemented"
        }
        
    except Exception as e:
        logger.error(f"Erro ao escalar recursos: {e}")
        return None


def cleanup_orphaned_resources():
    """Limpa recursos órfãos ou não utilizados"""
    try:
        logger.info("Limpeza de recursos órfãos seria implementada aqui")
        
        # Exemplo: Limpar snapshots antigos, discos não utilizados, etc.
        
        return {
            "action": "cleanup_orphaned_resources",
            "status": "not_implemented"
        }
        
    except Exception as e:
        logger.error(f"Erro na limpeza de recursos: {e}")
        return None


def log_remediation_action(alert_type, resource, actions_taken):
    """Registra ação de remediation no Cloud Logging"""
    try:
        from google.cloud import logging as cloud_logging
        
        client = cloud_logging.Client(project=PROJECT_ID)
        logger_cloud = client.logger("auto-remediation")
        
        logger_cloud.log_struct({
            "severity": "INFO",
            "alert_type": alert_type,
            "resource": resource,
            "actions_taken": actions_taken,
            "timestamp": time.time()
        })
        
    except Exception as e:
        logger.error(f"Erro ao registrar log: {e}")

