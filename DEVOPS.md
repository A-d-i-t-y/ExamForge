# ExamForge (CBT Maker) - DevOps on AWS

```
                 Internet
                    |
          [ Application Load Balancer ]   (public subnets, 2 AZ, SG: 80 from anywhere)
                    |  port 5000 (SG: only from ALB)
          [ ECS Fargate service ]  <-- auto scaling 1..3 on CPU 60%
             Docker container (Flask + gunicorn + Tesseract OCR)
               |            |             |
          [ ECR image ] [ S3 uploads ] [ CloudWatch logs/dashboard/alarms ]
                           (IAM task role, least privilege)        |
                                                              [ SNS email ]
```

| AWS service | Use |
|---|---|
| VPC, Subnets, IGW, Security Groups | Network + firewall (container ko sirf ALB se access) |
| ECR | Private Docker registry (scan on push, keeps last 5 images) |
| ECS Fargate | Serverless container run, rolling deploy + auto rollback (circuit breaker) |
| ALB | Load balancing, health check `/api/health`, 300s timeout for long OCR |
| Application Auto Scaling | CPU based scale 1 to 3 tasks |
| S3 | Uploaded PDFs ka archive (encrypted, private, 30 din lifecycle) |
| IAM | Execution role + Task role (sirf s3:PutObject) |
| CloudWatch | Logs, Dashboard, 3 alarms, Container Insights |
| SNS | Alarm email |
| AWS Budgets | Monthly cost alert |
| Terraform | Sab kuch Infrastructure as Code (11 files) |

## Run
- Local Docker: `docker compose up --build` -> http://localhost:5000
- AWS deploy: `deploy.bat`
- AWS delete: `destroy.bat`
