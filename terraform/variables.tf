variable "aws_region" {
  description = "AWS region for the demo resources"
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Lowercase project prefix"
  type        = string
  default     = "drift-demo"
}
