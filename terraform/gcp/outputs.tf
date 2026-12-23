output "raw_bucket_name" {
  description = "Google Cloud Storage bucket for raw data"
  value       = google_storage_bucket.raw_data.name
}