# Runbook: Alta Latência

## Descrição

Este runbook descreve os procedimentos para investigar e resolver problemas de alta latência em serviços.

## Sintomas

- Latência de requisições acima do threshold configurado (padrão: 1000ms)
- Timeouts de requisições
- Usuários reportando lentidão
- Alertas do Cloud Monitoring indicando alta latência

## Diagnóstico

### 1. Verificar Métricas no Cloud Monitoring

```bash
gcloud monitoring time-series list \
  --filter='metric.type="loadbalancing.googleapis.com/https/total_latency"' \
  --limit=10
```

### 2. Verificar Logs do Load Balancer

```bash
gcloud logging read "resource.type=http_load_balancer AND severity>=WARNING" \
  --limit=50 \
  --format=json
```

### 3. Verificar Saúde dos Backends

```bash
gcloud compute backend-services get-health BACKEND_SERVICE_NAME \
  --global
```

### 4. Verificar Utilização de Recursos

```bash
# CPU das instâncias
gcloud monitoring time-series list \
  --filter='metric.type="compute.googleapis.com/instance/cpu/utilization"'

# Memória
gcloud monitoring time-series list \
  --filter='metric.type="compute.googleapis.com/instance/memory/utilization"'
```

## Ações de Remediation

### Automática

A função `auto-remediation` pode:
- Escalar recursos automaticamente se configurado
- Reiniciar instâncias não responsivas

### Manual

#### 1. Aumentar Capacidade do Backend

```bash
gcloud compute backend-services update BACKEND_SERVICE_NAME \
  --max-rate-per-instance=100 \
  --global
```

#### 2. Adicionar Mais Instâncias

Se usando instance groups:
```bash
gcloud compute instance-groups managed resize INSTANCE_GROUP_NAME \
  --size=NOVO_TAMANHO \
  --zone=ZONE
```

#### 3. Verificar e Otimizar Aplicação

- Revisar queries de banco de dados
- Verificar cache
- Analisar código da aplicação para gargalos

#### 4. Verificar Rede

```bash
# Verificar latência de rede
gcloud compute instances describe INSTANCE_NAME \
  --zone=ZONE \
  --format="get(networkInterfaces[0].networkIP)"
```

## Escalação

Se o problema persistir por mais de 15 minutos após as ações de remediation:
1. Notificar time de engenharia
2. Considerar rollback se recente deploy
3. Ativar procedimento de incident response

## Pós-Incidente

Após resolução:
1. Documentar causa raiz
2. Atualizar runbook se necessário
3. Implementar melhorias preventivas
4. Revisar thresholds de alerta

