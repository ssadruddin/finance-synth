# infra/main.tf

provider "google" {
  project = var.project_id
  region  = var.region
}

# 1. Enable Critical APIs
resource "google_project_service" "apis" {
  for_each = toset([
    "run.googleapis.com",              # Cloud Run
    "iam.googleapis.com",              # Identity
    "cloudresourcemanager.googleapis.com",
    "iamcredentials.googleapis.com",   # For GitHub Auth
    "artifactregistry.googleapis.com", # Docker Store
    "secretmanager.googleapis.com"     # Storing API Keys
  ])
  service            = each.key
  disable_on_destroy = false
}

# 2. Artifact Registry (Where we store your Streamlit & Airflow images)
resource "google_artifact_registry_repository" "repo" {
  location      = var.region
  repository_id = "finance-synth-repo"
  description   = "Docker repository for Finance Synthesis App"
  format        = "DOCKER"
  
  depends_on = [google_project_service.apis]
}

# 3. Storage Bucket (The "Hard Drive" for DuckDB & Data Lake)
resource "google_storage_bucket" "data_lake" {
  name          = "${var.project_id}-data-lake"
  location      = var.region
  force_destroy = false
  uniform_bucket_level_access = true
}
# ... (Keep existing provider/backend blocks) ...

# ... (Your existing provider and bucket code) ...
# Ensure this provider block exists for us-east1
provider "google-beta" {
  project = "ai-stock-scrapingtoolset"
  region  = "us-east1"
}

# 1. Enable Firebase API
resource "google_project_service" "firebase" {
  provider = google-beta
  service  = "firebase.googleapis.com"
  disable_on_destroy = false
}

# 2. Register the Web App (Generates App ID)
resource "google_firebase_web_app" "finance" {
  provider = google-beta
  project  = "ai-stock-scrapingtoolset"
  display_name = "Finance App"
  depends_on = [google_project_service.firebase]
}

# 3. Create the Hosting Site
resource "google_firebase_hosting_site" "finance_site" {
  provider = google-beta
  project  = "ai-stock-scrapingtoolset"
  site_id  = "vylos-finance"
  depends_on = [google_firebase_web_app.finance]
}
