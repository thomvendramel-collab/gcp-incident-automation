# GCP Incident Management & Automation

Sistema automatizado de gerenciamento de incidentes e resposta para Google Cloud Platform. Este projeto demonstra como implementar automação de incidentes, health checks, auto-remediation e notificações usando serviços serverless do GCP.

## Objetivo

Este projeto fornece uma solução completa de automação de incidentes que inclui:
- Health checks automatizados de serviços e recursos
- Auto-remediation de problemas comuns (reinício de instâncias, escalamento, limpeza)
- Notificações via Slack para alertas críticos
- Runbooks automatizados para cenários comuns
- Integração com Cloud Monitoring para detecção proativa
- Cloud Scheduler para tarefas periódicas de manutenção
- Sistema de incident response com playbooks documentados

## Arquitetura

O projeto utiliza os seguintes serviços do GCP:
- Cloud Functions: Funções serverless para automação
- Cloud Scheduler: Agendamento de tarefas periódicas
- Cloud Pub/Sub: Mensageria para eventos e notificações
- Cloud Monitoring: Detecção de problemas e métricas
- Cloud Logging: Logging estruturado de ações
- Secret Manager: Armazenamento seguro de credenciais
- Cloud Run: Opcional para funções mais complexas

## Pré-requisitos

- Conta Google Cloud Platform ativa com billing habilitado
- Google Cloud SDK (gcloud) instalado e configurado
- Node.js 16+ ou Python 3.8+ instalado
- Permissões necessárias no GCP:
  - Cloud Functions Admin
  - Cloud Scheduler Admin
  - Cloud Monitoring Admin
  - Compute Admin (para auto-remediation)
  - Secret Manager Admin
- Slack Webhook URL (opcional, para notificações)

## Estrutura do Projeto

```
gcp-incident-automation/
├── README.md
├── LICENSE
├── .gitignore
├── functions/
│   ├── health-check/
│   │   ├── main.py
│   │   ├── requirements.txt
│   │   └── .env.yaml.example
│   ├── auto-remediation/
│   │   ├── main.py
│   │   ├── requirements.txt
│   │   └── .env.yaml.example
│   └── slack-notification/
│       ├── main.py
│       ├── requirements.txt
│       └── .env.yaml.example
├── scripts/
│   ├── deploy-functions.sh
│   ├── create-scheduler-jobs.sh
│   └── setup-secrets.sh
├── runbooks/
│   ├── high-latency.md
│   ├── service-down.md
│   ├── database-connection.md
│   └── high-error-rate.md
├── terraform/
│   ├── main.tf
│   ├── variables.tf
│   └── outputs.tf
└── docs/
    └── incident-response.md
```

## Instalação

### 1. Clone o repositório

```bash
git clone https://github.com/thomvendramel-collab/gcp-incident-automation.git
cd gcp-incident-automation
```

### 2. Configure as variáveis de ambiente

```bash
export GOOGLE_CLOUD_PROJECT="seu-project-id"
export SLACK_WEBHOOK_URL="https://hooks.slack.com/..."  # Opcional
```

### 3. Configure os secrets

```bash
./scripts/setup-secrets.sh
```

### 4. Deploy das Cloud Functions

```bash
chmod +x scripts/deploy-functions.sh
./scripts/deploy-functions.sh
```

### 5. Configure os Cloud Scheduler jobs

```bash
chmod +x scripts/create-scheduler-jobs.sh
./scripts/create-scheduler-jobs.sh
```

## Funções Disponíveis

### Health Check Function

Monitora a saúde de serviços e recursos GCP:
- Verifica latência de load balancers
- Monitora taxa de erro de serviços
- Verifica disponibilidade de endpoints
- Envia alertas quando problemas são detectados

**Trigger**: Cloud Scheduler (a cada 5 minutos) ou Cloud Monitoring alerts

### Auto-Remediation Function

Corrige automaticamente problemas comuns:
- Reinicia instâncias Compute Engine não responsivas
- Escala recursos quando necessário (auto-scaling)
- Limpa recursos órfãos ou não utilizados
- Ajusta configurações baseado em métricas

**Trigger**: Cloud Pub/Sub (eventos de alerta) ou Cloud Monitoring

### Slack Notification Function

Envia notificações formatadas para Slack:
- Alertas de incidentes
- Status de auto-remediation
- Resumo de health checks
- Notificações de escalação

**Trigger**: Cloud Pub/Sub ou chamadas HTTP

## Runbooks

O projeto inclui runbooks documentados para cenários comuns:

### High Latency
Procedimentos para investigar e resolver problemas de alta latência.

### Service Down
Passos para diagnosticar e recuperar serviços indisponíveis.

### Database Connection Issues
Troubleshooting de problemas de conexão com banco de dados.

### High Error Rate
Análise e resolução de alta taxa de erros.

## Uso

### Executar Health Check Manualmente

```bash
gcloud functions call health-check --data '{}'
```

### Verificar Logs

```bash
gcloud functions logs read health-check --limit 50
```

### Testar Auto-Remediation

```bash
gcloud pubsub topics publish remediation-topic --message '{"instance_name":"test-instance","action":"restart"}'
```

## Configuração Avançada

### Customizar Alertas

Edite `functions/health-check/main.py` para adicionar novas verificações.

### Adicionar Ações de Remediation

Edite `functions/auto-remediation/main.py` para implementar novas correções automáticas.

### Configurar Notificações Adicionais

Adicione novos canais de notificação em `functions/slack-notification/main.py`.

## Segurança

- Credenciais armazenadas no Secret Manager
- Service accounts com permissões mínimas
- Logging de todas as ações para auditoria
- Validação de inputs em todas as funções

## Custos Estimados

Custos mensais aproximados (varia por uso):
- Cloud Functions: Primeiros 2 milhões de invocações grátis, depois $0.40/milhão
- Cloud Scheduler: Primeiros 3 jobs grátis, depois $0.10/job/mês
- Cloud Pub/Sub: Primeiros 10GB grátis, depois $40/TB

## Troubleshooting

### Função não está sendo executada
Verifique os logs:
```bash
gcloud functions logs read FUNCTION_NAME --limit 100
```

### Erro de permissões
Verifique se a service account tem as permissões necessárias:
```bash
gcloud projects get-iam-policy $GOOGLE_CLOUD_PROJECT
```

### Notificações não chegam no Slack
Verifique se o webhook URL está configurado corretamente no Secret Manager.

## Documentação Adicional

Consulte `docs/incident-response.md` para:
- Processo completo de incident response
- Escalação de incidentes
- Pós-mortem e lições aprendidas

## Boas Práticas Implementadas

1. **Automação proativa**: Detecção e correção antes que problemas afetem usuários
2. **Runbooks documentados**: Procedimentos claros para cenários comuns
3. **Logging estruturado**: Todas as ações são logadas para auditoria
4. **Idempotência**: Funções podem ser executadas múltiplas vezes sem efeitos colaterais
5. **Testes**: Funções incluem validação de inputs e tratamento de erros

## Contribuindo

Contribuições são bem-vindas. Por favor:
1. Faça fork do projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Abra um Pull Request

## Licença

MIT License - veja o arquivo LICENSE para detalhes.

## Autor

Criado como exemplo de implementação de automação de incidentes no GCP para fins educacionais e de referência.

