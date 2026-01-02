# Runbook: Serviço Indisponível

## Descrição

Este runbook descreve os procedimentos para diagnosticar e recuperar serviços que estão indisponíveis.

## Sintomas

- Uptime check falhando
- Erros 502, 503 ou 504
- Serviço não responde a requisições
- Alertas de disponibilidade no Cloud Monitoring

## Diagnóstico

### 1. Verificar Status do Uptime Check

```bash
gcloud monitoring uptime-check-configs list
```

### 2. Verificar Logs do Serviço

```bash
gcloud logging read "resource.type=cloud_run_revision AND severity>=ERROR" \
  --limit=100
```

### 3. Verificar Status de Instâncias/Containers

Para Cloud Run:
```bash
gcloud run services describe SERVICE_NAME \
  --region=REGION
```

Para GKE:
```bash
kubectl get pods -n NAMESPACE
kubectl describe pod POD_NAME -n NAMESPACE
```

Para Compute Engine:
```bash
gcloud compute instances list
gcloud compute instances describe INSTANCE_NAME --zone=ZONE
```

### 4. Verificar Health Checks

```bash
gcloud compute health-checks list
```

## Ações de Remediation

### Automática

A função `auto-remediation` pode:
- Reiniciar instâncias não responsivas automaticamente
- Recriar pods em GKE se configurado

### Manual

#### 1. Reiniciar Instância/Container

Cloud Run:
```bash
gcloud run services update SERVICE_NAME \
  --region=REGION \
  --no-traffic
```

GKE:
```bash
kubectl delete pod POD_NAME -n NAMESPACE
```

Compute Engine:
```bash
gcloud compute instances reset INSTANCE_NAME --zone=ZONE
```

#### 2. Verificar Dependências

- Banco de dados acessível?
- APIs externas respondendo?
- Secrets/configs corretos?

#### 3. Verificar Recursos

```bash
# CPU e memória
gcloud monitoring time-series list \
  --filter='resource.type="cloud_run_revision" AND metric.type="run.googleapis.com/container/cpu/utilizations"'
```

#### 4. Rollback (se aplicável)

Se houver deploy recente:
```bash
gcloud run services update-traffic SERVICE_NAME \
  --to-revisions=REVISION_ANTERIOR=100 \
  --region=REGION
```

## Escalação

Se serviço não recuperar em 10 minutos:
1. Ativar procedimento de incident response
2. Notificar stakeholders
3. Considerar ativação de plano de disaster recovery

## Pós-Incidente

1. Análise de causa raiz
2. Atualizar documentação
3. Melhorar monitoramento
4. Implementar redundância se necessário

