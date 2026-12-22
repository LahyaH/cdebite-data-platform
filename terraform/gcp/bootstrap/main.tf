terraform {
  required_version = ">= 1.10.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 7.0"
    }
  }
}

provider "google" {
  project = "cdebite-data-platform-518415"
  region  = "europe-west3"
}

resource "google_storage_bucket" "terraform_state" {
  name     = "cdebite-tfstate-518415"
  location = "EUROPE-WEST3"

  storage_class               = "STANDARD"
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  force_destroy               = false

  versioning {
    enabled = true
  }

  labels = {
    project     = "cdebite"
    environment = "dev"
    purpose     = "terraform-state"
  }
}