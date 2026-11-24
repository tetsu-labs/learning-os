variable "alert_email" {
  type = string
  default = ""
}
resource "aws_sns_topic" "alerts" {
  name = "task-api-lab-alerts"
}
resource "aws_sns_topic_subscription" "email" {
  count = var.alert_email == "" ? 0 : 1
  topic_arn = aws_sns_topic.alerts.arn
  protocol = "email"
  endpoint = var.alert_email
}
resource "aws_cloudwatch_metric_alarm" "ecs" {
  for_each = toset(["CPUUtilization", "MemoryUtilization"])
  alarm_name = "task-api-lab-${each.key}"
  namespace = "AWS/ECS"
  metric_name = each.key
  statistic = "Average"
  period = 60
  evaluation_periods = 3
  threshold = 80
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data = "notBreaching"
  dimensions = {
    ClusterName = aws_ecs_cluster.lab.name
    ServiceName = aws_ecs_service.app.name
  }
  alarm_actions = [aws_sns_topic.alerts.arn]
}
resource "aws_cloudwatch_metric_alarm" "db_storage" {
  alarm_name = "task-api-lab-db-low-storage"
  namespace = "AWS/RDS"
  metric_name = "FreeStorageSpace"
  statistic = "Minimum"
  period = 300
  evaluation_periods = 2
  threshold = 2147483648
  comparison_operator = "LessThanThreshold"
  treat_missing_data = "missing"
  dimensions = { DBInstanceIdentifier = aws_db_instance.lab.identifier }
  alarm_actions = [aws_sns_topic.alerts.arn]
}
