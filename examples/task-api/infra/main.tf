terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.0" }
  }
}
provider "aws" {
  region = var.region
}
variable "region" {
  type = string
  default = "ap-northeast-1"
}
resource "aws_ecr_repository" "app" {
  name = "task-api-lab"
  image_tag_mutability = "IMMUTABLE"
  image_scanning_configuration {
    scan_on_push = true
  }
}
resource "aws_cloudwatch_log_group" "app" {
  name = "/task-api/lab"
  retention_in_days = 7
}
output "repository_url" {
  value = aws_ecr_repository.app.repository_url
}
