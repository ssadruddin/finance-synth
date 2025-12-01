# infra/variables.tf

variable "project_id" {
  description = "The Google Cloud Project ID"
  type        = string
}

variable "region" {
  description = "GCP Region"
  default     = "us-east1"
}

variable "github_repo" {
  description = "The GitHub repo path (e.g., 'your-username/finance-synth')"
  type        = string
}