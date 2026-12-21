variable "project_name" {
  description = "Name of the data engineering project"
  type        = string
  default     = "cdebite-data-platform"
}

variable "environment" {
  description = "Project environment"
  type        = string
  default     = "dev"
}