resource "google_service_account" "ingestion" {
  project      = "cdebite-data-platform-518415"
  account_id   = "cdebite-ingestion"
  display_name = "cdebite-ingestion"
}