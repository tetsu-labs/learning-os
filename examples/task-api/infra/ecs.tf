variable "image_tag" {
  type = string
  default = "lab-v1"
}
variable "desired_count" {
  type = number
  default = 0
}
resource "aws_ecs_cluster" "lab" { name = "task-api-lab" }
resource "aws_iam_role" "execution" {
  name = "task-api-lab-execution"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "ecs-tasks.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
}
resource "aws_iam_role_policy_attachment" "execution" {
  role = aws_iam_role.execution.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}
resource "aws_iam_role_policy" "secret" {
  role = aws_iam_role.execution.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = ["secretsmanager:GetSecretValue"], Resource = aws_db_instance.lab.master_user_secret[0].secret_arn }]
  })
}
resource "aws_ecs_task_definition" "app" {
  family = "task-api-lab"
  requires_compatibilities = ["FARGATE"]
  network_mode = "awsvpc"
  cpu = "512"
  memory = "1024"
  execution_role_arn = aws_iam_role.execution.arn
  container_definitions = jsonencode([{
    name = "app"
    image = "${aws_ecr_repository.app.repository_url}:${var.image_tag}"
    essential = true
    portMappings = [{ containerPort = 8080 }]
    healthCheck = {
      command = ["CMD-SHELL", "curl -fsS http://localhost:8080/actuator/health || exit 1"]
      interval = 30
      timeout = 5
      retries = 3
      startPeriod = 90
    }
    environment = [
      { name = "SPRING_PROFILES_ACTIVE", value = "mysql" },
      { name = "DB_HOST", value = aws_db_instance.lab.address },
      { name = "DB_USER", value = "taskadmin" },
      { name = "DB_NAME", value = "taskdb" }
    ]
    secrets = [{ name = "DB_PASSWORD", valueFrom = "${aws_db_instance.lab.master_user_secret[0].secret_arn}:password::" }]
    logConfiguration = {
      logDriver = "awslogs"
      options = {
        awslogs-group = aws_cloudwatch_log_group.app.name
        awslogs-region = var.region
        awslogs-stream-prefix = "ecs"
      }
    }
  }])
}
resource "aws_ecs_service" "app" {
  name = "task-api-lab"
  cluster = aws_ecs_cluster.lab.id
  task_definition = aws_ecs_task_definition.app.arn
  desired_count = var.desired_count
  deployment_circuit_breaker {
    enable = true
    rollback = true
  }
  lifecycle {
    ignore_changes = [task_definition]
  }
  launch_type = "FARGATE"
  platform_version = "1.4.0"
  network_configuration {
    subnets = aws_subnet.public[*].id
    security_groups = [aws_security_group.app.id]
    assign_public_ip = true
  }
  depends_on = [aws_iam_role_policy_attachment.execution, aws_iam_role_policy.secret]
}
