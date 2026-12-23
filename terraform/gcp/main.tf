resource "google_storage_bucket" "raw_data" {
  name          = "cdebite-raw-518415"
  location      = "EUROPE-WEST3"
  storage_class = "STANDARD"

  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  force_destroy               = false

  labels = {
    project     = "cdebite"
    environment = "dev"
    purpose     = "raw-data"
  }
}