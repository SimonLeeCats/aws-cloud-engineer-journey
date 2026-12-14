# Week 10 — Notes

## Redeploying

```bash
aws ecr create-repository --repository-name property-api --region us-east-2

cd ~/Documents/aws-cloud-engineer-journey/PropertyLite

ACCT=$(aws sts get-caller-identity --query Account --output text)
REPO=$ACCT.dkr.ecr.us-east-2.amazonaws.com/property-api

aws ecr get-login-password --region us-east-2 | docker login --username AWS --password-stdin $ACCT.dkr.ecr.us-east-2.amazonaws.com

docker build -t property-api .
docker tag property-api:latest $REPO:latest
docker push $REPO:latest

cd ~/Documents/aws-cloud-engineer-journey/weeks/week-09
terraform apply
```
