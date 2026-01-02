terraform {
  required_version = ">= 1.0"
  
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# Pub/Sub Topics
resource "google_pubsub_topic" "incident_notifications" {
  name = "incident-notifications"
  
  labels = {
    managed_by = "terraform"
    purpose    = "incident-management"
  }
}

resource "google_pubsub_topic" "remediation" {
  name = "remediation-topic"
  
  labels = {
    managed_by = "terraform"
    purpose    = "auto-remediation"
  }
}

# Pub/Sub Subscriptions
resource "google_pubsub_subscription" "slack_notifications" {
  name  = "slack-notifications-sub"
  topic = google_pubsub_topic.incident_notifications.name
  
  ack_deadline_seconds = 60
  
  expiration_policy {
    ttl = "300000.5s"
  }
  
  labels = {
    managed_by = "terraform"
  }
}

# Secret Manager Secret (placeholder - valor deve ser adicionado manualmente)
resource "google_secret_manager_secret" "slack_webhook" {
  secret_id = "slack-webhook-url"
  
  replication {
    automatic = true
  }
  
  labels = {
    managed_by = "terraform"
  }
}

# IAM para Cloud Functions acessarem Secret Manager
resource "google_project_iam_member" "secret_accessor" {
  project = var.project_id
  role    = "roles/secretmanager.secretAccessor"
  member  = "serviceAccount:${var.project_id}@appspot.gserviceaccount.com"
}

# Cloud Scheduler Jobs (criados via script, mas documentados aqui)
# Para criar via Terraform, use o resource google_cloud_scheduler_job

