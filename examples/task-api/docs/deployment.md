# AWS deployment lab
Manual dispatch only, main branch, confirmation DEPLOY. Ordinary pushes never deploy. Tests run first. GitHub OIDC exchanges a token for temporary AWS credentials.
Prerequisites: existing AWS GitHub OIDC provider ARN, exact repository subject (verify immutable ID format if enabled), configured Terraform state, cost approval, provisioned infrastructure, repository variable TASK_API_DEPLOY_ROLE_ARN from Terraform output.
Set desired_count=1 only after an image exists and before validating service health; default zero means service stability is not proof of running API. Terraform and CD must coordinate task-definition ownership.
Current DB profile uses development settings and master user: do not deploy before TLS and least-privilege DB user are configured. No public API ingress.
Inspect ECS service events and CloudWatch logs; verify actual running task and health separately. No AWS execution performed.
