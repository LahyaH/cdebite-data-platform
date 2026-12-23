terraform {
  backend "gcs" {
    bucket = "cdebite-tfstate-518415"
    prefix = "terraform/state"
  }
}