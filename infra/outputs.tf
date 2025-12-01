# infra/outputs.tf

output "gcp_project_id" {
  value = var.project_id
}

output "workload_identity_provider" {
  description = "The full name of the Workload Identity Provider resource"
  value       = google_iam_workload_identity_pool_provider.github_provider.name
}

output "service_account_email" {
  description = "The email of the Service Account for GitHub Actions"
  value       = google_service_account.github_deployer.email
}