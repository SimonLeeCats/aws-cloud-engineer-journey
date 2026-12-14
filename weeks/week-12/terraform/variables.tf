variable "region" {
  description = "AWS region for all resources"
  type        = string
  default     = "us-east-2"
}

variable "project" {
  description = "Name prefix for resources"
  type        = string
  default     = "property-api"
}

variable "db_name" {
  description = "Initial database name"
  type        = string
  default     = "training_data"
}

variable "db_username" {
  description = "RDS master username"
  type        = string
  default     = "admin"
}

variable "alert_email" {
  description = "Email address subscribed to the alerts topic"
  type        = string
}