@echo off
cd /d %~dp0terraform
echo Ye AWS ka sab kuch delete kar dega (paisa bachane ke liye). Ctrl+C = cancel.
pause
terraform destroy -auto-approve -input=false -var "aws_region=ap-south-1"
