# infra/auth.tf

# 1. Create a Service Account for GitHub Actions
resource "google_service_account" "github_deployer" {
  account_id   = "github-deployer"
  display_name = "GitHub Actions Deployer"
}

# 2. Grant Permissions
resource "google_project_iam_member" "deployer_roles" {
  for_each = toset([
    "roles/run.admin",
    "roles/storage.admin",
    "roles/iam.serviceAccountUser",
    "roles/artifactregistry.writer"
  ])
  role    = each.key
  member  = "serviceAccount:${google_service_account.github_deployer.email}"
  project = var.project_id
}

# 3. Create Workload Identity Pool
resource "google_iam_workload_identity_pool" "github_pool" {
  workload_identity_pool_id = "github-actions-pool"
  display_name              = "GitHub Actions Pool"
  description               = "Identity pool for GitHub Actions"
}

# 4. Create the Provider (FIXED)
resource "google_iam_workload_identity_pool_provider" "github_provider" {
  workload_identity_pool_id          = google_iam_workload_identity_pool.github_pool.workload_identity_pool_id
  workload_identity_pool_provider_id = "github-provider"
  display_name                       = "GitHub Provider"
  
  # Map the claims from GitHub (OIDC) to Google attributes
  attribute_mapping = {
    "google.subject"       = "assertion.sub"
    "attribute.actor"      = "assertion.actor"
    "attribute.repository" = "assertion.repository"
  }

  # THE FIX: Explicitly restrict access using a CEL expression.
  # This satisfies the "reference provider's claims" error.
  attribute_condition = "assertion.repository == \"${var.github_repo}\""
  
  oidc {
    issuer_uri = "https://token.actions.githubusercontent.com"
  }
}

# 5. Allow impersonation
resource "google_service_account_iam_member" "workload_identity_user" {
  service_account_id = google_service_account.github_deployer.name
  role               = "roles/iam.workloadIdentityUser"
  
  # We bind to the specific repository attribute in the pool
  member = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github_pool.name}/attribute.repository/${var.github_repo}"
}