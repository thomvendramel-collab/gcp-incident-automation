variable "project_id" {
  description = "GCP Project ID"
  type        = string
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{4,28}[a-z0-9]$", var.project_id))
    error_message = "Project ID deve seguir o padrão GCP."
  }
}

variable "region" {
  description = "GCP Region"
  type        = string
  default     = "us-central1"
}

