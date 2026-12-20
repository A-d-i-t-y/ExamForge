variable "aws_region" {
  description = "AWS region to deploy in"
  type        = string
  default     = "ap-south-1" # Mumbai
}

variable "project_name" {
  description = "Prefix used in all resource names"
  type        = string
  default     = "cbt-maker"
}

variable "container_port" {
  type    = number
  default = 5000
}

variable "task_cpu" {
  description = "Fargate CPU units (1024 = 1 vCPU)"
  type        = number
  default     = 1024
}

variable "task_memory" {
  description = "Fargate memory in MB (OCR needs some RAM)"
  type        = number
  default     = 2048
}

variable "desired_count" {
  type    = number
  default = 1
}

variable "min_capacity" {
  type    = number
  default = 1
}

variable "max_capacity" {
  type    = number
  default = 3
}

variable "image_tag" {
  type    = string
  default = "latest"
}

variable "alert_email" {
  description = "Email for CloudWatch alarms + budget alerts (leave empty to skip)"
  type        = string
  default     = ""
}

variable "monthly_budget_usd" {
  type    = number
  default = 20
}
