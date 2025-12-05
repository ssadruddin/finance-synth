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

# Ensure google-beta is present (Required for Firebase)
provider "google-beta" {
  project = var.project_id
  region  = var.region
}

# 1. Create the Hosting Site for Finance
# This creates a "sub-site" in your existing project (e.g., vylos-finance.web.app)
resource "google_firebase_hosting_site" "finance_app" {
  provider = google-beta
  project  = var.project_id
  site_id  = "vylos-finance"  # This will be your internal ID
}

# ... (Keep your existing Artifact Registry and Storage Buckets) ...
  location      = var.region
  force_destroy = false # Prevent accidental deletion of data

  uniform_bucket_level_access = true
}
