output "pubsub_topics" {
  description = "Nomes dos tópicos Pub/Sub criados"
  value = {
    incident_notifications = google_pubsub_topic.incident_notifications.name
    remediation            = google_pubsub_topic.remediation.name
  }
}

output "pubsub_subscriptions" {
  description = "Nomes das subscriptions criadas"
  value = {
    slack_notifications = google_pubsub_subscription.slack_notifications.name
  }
}

output "secret_name" {
  description = "Nome do secret criado"
  value       = google_secret_manager_secret.slack_webhook.secret_id
}

