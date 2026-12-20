@echo off
setlocal
cd /d %~dp0
set REGION=ap-south-1
set CLUSTER=cbt-maker-cluster
set SERVICE=cbt-maker-service

echo.
echo ===== [0/5] Tools check =====
where docker >nul 2>&1
if errorlevel 1 ( echo ERROR: Docker install/start karo & exit /b 1 )
where terraform >nul 2>&1
if errorlevel 1 ( echo ERROR: Terraform install karo & exit /b 1 )
where aws >nul 2>&1
if errorlevel 1 ( echo ERROR: AWS CLI install karo & exit /b 1 )
aws sts get-caller-identity >nul 2>&1
if errorlevel 1 ( echo ERROR: pehle "aws configure" chalao & exit /b 1 )

echo.
echo ===== [1/5] Terraform init =====
cd terraform
terraform init -input=false
if errorlevel 1 exit /b 1

echo.
echo ===== [2/5] Pehle sirf ECR registry banao =====
terraform apply -auto-approve -input=false -var "aws_region=%REGION%" -target=aws_ecr_repository.app -target=aws_ecr_lifecycle_policy.app
if errorlevel 1 exit /b 1
for /f "delims=" %%i in ('terraform output -raw ecr_repository_url') do set ECR=%%i
for /f "tokens=1 delims=/" %%a in ("%ECR%") do set REGISTRY=%%a
cd ..

echo.
echo ===== [3/5] Docker build + push to ECR =====
aws ecr get-login-password --region %REGION% | docker login --username AWS --password-stdin %REGISTRY%
if errorlevel 1 exit /b 1
docker build -t cbt-maker .
if errorlevel 1 exit /b 1
docker tag cbt-maker:latest %ECR%:latest
docker push %ECR%:latest
if errorlevel 1 exit /b 1

echo.
echo ===== [4/5] Baaki poora AWS infra banao (VPC, ALB, ECS, S3, CloudWatch...) =====
cd terraform
terraform apply -auto-approve -input=false -var "aws_region=%REGION%"
if errorlevel 1 exit /b 1

echo.
echo ===== [5/5] Naya image deploy karwao =====
aws ecs update-service --cluster %CLUSTER% --service %SERVICE% --force-new-deployment --region %REGION% >nul

echo.
echo ===================== DONE =====================
terraform output app_url
echo (2-3 minute baad link khulega, jab tak ECS task start ho raha hai)
cd ..
endlocal
