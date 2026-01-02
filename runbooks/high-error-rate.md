# Runbook: Alta Taxa de Erros

## Descrição

Este runbook descreve os procedimentos para investigar e resolver alta taxa de erros (5xx) em serviços.

## Sintomas

- Taxa de erros 5xx acima do threshold
- Usuários reportando erros
- Alertas do Cloud Monitoring
- Logs mostrando múltiplos erros

## Diagnóstico

### 1. Verificar Taxa de Erro no Cloud Monitoring

```bash
gcloud monitoring time-series list \
  --filter='metric.type="loadbalancing.googleapis.com/https/request_count" AND metric.labels.response_code_class="5xx"' \
  --limit=10
```

### 2. Analisar Logs de Erro

```bash
gcloud logging read "severity>=ERROR" \
  --limit=100 \
  --format=json
```

### 3. Identificar Padrões

```bash
# Agrupar erros por tipo
gcloud logging read "severity>=ERROR" \
  --format="table(timestamp,jsonPayload.message,resource.type)"
```

### 4. Verificar Saúde dos Backends

```bash
gcloud compute backend-services get-health BACKEND_SERVICE_NAME \
  --global
```

### 5. Verificar Recursos do Sistema

```bash
# CPU
gcloud monitoring time-series list \
  --filter='metric.type="compute.googleapis.com/instance/cpu/utilization"'

# Memória
gcloud monitoring time-series list \
  --filter='metric.type="compute.googleapis.com/instance/memory/utilization"'
```

## Ações de Remediation

### Automática

A função `auto-remediation` pode:
- Escalar recursos automaticamente
- Reiniciar instâncias problemáticas

### Manual

#### 1. Identificar Causa Raiz

Analisar logs para encontrar padrão:
- Erro específico recorrente?
- Recursos esgotados?
- Problema de dependência?

#### 2. Ações Específicas por Tipo de Erro

**502 Bad Gateway:**
- Backend não está respondendo
- Verificar saúde dos backends
- Reiniciar instâncias se necessário

**503 Service Unavailable:**
- Serviço sobrecarregado
- Escalar recursos
- Verificar rate limiting

**504 Gateway Timeout:**
- Timeout de requisições
- Aumentar timeout do load balancer
- Otimizar aplicação

#### 3. Escalar Recursos

```bash
# Aumentar capacidade
gcloud compute backend-services update BACKEND_SERVICE_NAME \
  --max-rate-per-instance=100 \
  --global
```

#### 4. Implementar Circuit Breaker

Se aplicável, ativar circuit breaker para isolar problemas.

#### 5. Rollback (se deploy recente)

```bash
gcloud run services update-traffic SERVICE_NAME \
  --to-revisions=REVISION_ANTERIOR=100
```

## Prevenção

1. Implementar health checks robustos
2. Configurar auto-scaling adequado
3. Monitorar métricas proativamente
4. Testes de carga regulares
5. Implementar retry logic com backoff

## Escalação

Se taxa de erro não diminuir em 10 minutos:
1. Ativar procedimento de incident response
2. Considerar degradação de serviço
3. Notificar stakeholders

## Pós-Incidente

1. Análise detalhada de causa raiz
2. Revisar e melhorar monitoramento
3. Atualizar runbooks
4. Implementar melhorias preventivas

