# Runbook: Problemas de Conexão com Banco de Dados

## Descrição

Este runbook descreve os procedimentos para diagnosticar e resolver problemas de conexão com Cloud SQL ou outros bancos de dados.

## Sintomas

- Erros de conexão na aplicação
- Timeouts ao conectar no banco
- Alta latência em queries
- Alertas de disponibilidade do Cloud SQL

## Diagnóstico

### 1. Verificar Status da Instância Cloud SQL

```bash
gcloud sql instances describe INSTANCE_NAME
```

### 2. Verificar Logs do Cloud SQL

```bash
gcloud logging read "resource.type=cloudsql_database AND severity>=ERROR" \
  --limit=50
```

### 3. Verificar Conexões Ativas

```bash
gcloud sql instances describe INSTANCE_NAME \
  --format="get(settings.ipConfiguration.authorizedNetworks)"
```

### 4. Testar Conectividade

```bash
# Verificar se a instância está acessível
gcloud sql connect INSTANCE_NAME --user=USER_NAME
```

### 5. Verificar Métricas

```bash
gcloud monitoring time-series list \
  --filter='resource.type="cloudsql_database" AND metric.type="cloudsql.googleapis.com/database/cpu/utilization"'
```

## Ações de Remediation

### Automática

A função `auto-remediation` pode:
- Reiniciar instância se não responsiva (com cuidado)
- Ajustar configurações de conexão

### Manual

#### 1. Verificar Autorizações de Rede

```bash
# Listar redes autorizadas
gcloud sql instances describe INSTANCE_NAME \
  --format="get(settings.ipConfiguration.authorizedNetworks)"

# Adicionar rede se necessário
gcloud sql instances patch INSTANCE_NAME \
  --authorized-networks=IP_RANGE/SUBNET_MASK
```

#### 2. Verificar Limites de Conexão

```bash
# Verificar max_connections
gcloud sql instances describe INSTANCE_NAME \
  --format="get(settings.databaseFlags)"
```

#### 3. Reiniciar Instância (último recurso)

```bash
gcloud sql instances restart INSTANCE_NAME
```

**ATENÇÃO**: Isso causará downtime. Use apenas se necessário.

#### 4. Verificar Backups

```bash
gcloud sql backups list --instance=INSTANCE_NAME
```

#### 5. Escalar Instância (se necessário)

```bash
gcloud sql instances patch INSTANCE_NAME \
  --tier=db-n1-standard-4
```

## Prevenção

1. Configurar connection pooling na aplicação
2. Usar Private IP quando possível
3. Monitorar número de conexões
4. Implementar retry logic com backoff
5. Configurar alertas proativos

## Escalação

Se problema persistir:
1. Verificar se é problema de capacidade (escalar)
2. Considerar failover para réplica
3. Ativar plano de disaster recovery se necessário

## Pós-Incidente

1. Revisar configurações de conexão
2. Otimizar queries lentas
3. Implementar melhor monitoramento
4. Documentar lições aprendidas

