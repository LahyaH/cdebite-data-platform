output "state_bucket_name" {
  description = "Google Cloud Storage bucket for Terraform state"
  value       = google_storage_bucket.terraform_state.name
}