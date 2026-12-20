output "app_url" {
  description = "Open this in the browser"
  value       = "http://${aws_lb.app.dns_name}"
}

output "ecr_repository_url" {
  value = aws_ecr_repository.app.repository_url
}

output "ecs_cluster" {
  value = aws_ecs_cluster.main.name
}

output "ecs_service" {
  value = aws_ecs_service.app.name
}

output "uploads_bucket" {
  value = aws_s3_bucket.uploads.id
}

output "log_group" {
  value = aws_cloudwatch_log_group.app.name
}

output "dashboard_name" {
  value = aws_cloudwatch_dashboard.main.dashboard_name
}
