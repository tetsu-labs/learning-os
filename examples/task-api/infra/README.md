# AWS lab (not deployed)

Tokyo region, two AZs, public ECS subnets with no inbound access, isolated RDS subnets, ECR, CloudWatch Logs and Secrets Manager. ECS desired count defaults to zero. RDS still costs money even with zero ECS tasks. No public API endpoint or authentication is provided.

## Validation
terraform init -backend=false
terraform validate

## Deployment prerequisites
AWS credentials, cost review, explicit approval, remote state design, ECR image push, database TLS and least-privilege application DB user. Current lab uses the RDS master user and existing non-TLS MySQL profile; do not deploy as production. No AWS resources have been created by this change.

RDS deletion protection is enabled; removal requires a deliberate configuration change and final snapshot planning. Snapshots and ECR images may incur ongoing costs. Never commit credentials or state.
