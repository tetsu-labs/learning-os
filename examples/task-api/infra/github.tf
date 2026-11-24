variable "github_oidc_provider_arn" {
  type = string
}
variable "github_oidc_subject" {
  type = string
  default = "repo:tetsu-labs/learning-os:ref:refs/heads/main"
}
resource "aws_iam_role" "deploy" {
  name = "task-api-lab-github-deploy"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{Effect = "Allow", Principal = {Federated = var.github_oidc_provider_arn}, Action = "sts:AssumeRoleWithWebIdentity", Condition = {StringEquals = {
      "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
      "token.actions.githubusercontent.com:sub" = var.github_oidc_subject
    }}}]
  })
}
resource "aws_iam_role_policy" "deploy" {
  role = aws_iam_role.deploy.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {Effect = "Allow", Action = ["ecr:GetAuthorizationToken", "ecs:DescribeTaskDefinition", "ecs:RegisterTaskDefinition"], Resource = "*"},
      {Effect = "Allow", Action = ["ecr:BatchCheckLayerAvailability", "ecr:InitiateLayerUpload", "ecr:UploadLayerPart", "ecr:CompleteLayerUpload", "ecr:PutImage", "ecr:BatchGetImage", "ecr:DescribeImages"], Resource = aws_ecr_repository.app.arn},
      {Effect = "Allow", Action = ["ecs:UpdateService", "ecs:DescribeServices"], Resource = aws_ecs_service.app.id},
      {Effect = "Allow", Action = "iam:PassRole", Resource = aws_iam_role.execution.arn, Condition = {StringEquals = {"iam:PassedToService" = "ecs-tasks.amazonaws.com"}}}
    ]
  })
}
output "github_deploy_role_arn" {
  value = aws_iam_role.deploy.arn
}
