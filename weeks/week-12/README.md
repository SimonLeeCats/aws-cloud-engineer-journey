# Week 12 — Capstone: PropertyLite in Production

![Terraform](https://img.shields.io/badge/Terraform-844FBA?logo=terraform&logoColor=white)
![ECS Fargate](https://img.shields.io/badge/ECS-Fargate-FF9900?logo=amazonecs&logoColor=white)
![RDS MySQL](https://img.shields.io/badge/RDS-MySQL-527FFF?logo=amazonrds&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-OIDC-2088FF?logo=githubactions&logoColor=white)
![Python](https://img.shields.io/badge/Flask-Python-3776AB?logo=python&logoColor=white)

This is the final version of PropertyLite, the Flask API for real estate
listings I've been using all along. Now it runs as a container on ECS
Fargate behind an Application Load Balancer, reads from RDS MySQL, and
gets its database password from Secrets Manager when it starts. Deploys go
through GitHub Actions, which logs into AWS with OIDC instead of stored
access keys. And the whole environment is in Terraform, so nothing here
was made by hand in the console.

| | |
|---|---|
| Region | `us-east-2` |
| Account | `870900716189` |
| Compute | ECS Fargate, 1 task |
| Database | RDS MySQL, private subnets |
| Secrets | Secrets Manager (RDS manages the password) |
| Deploys | GitHub Actions → ECR → ECS, through OIDC |
| Infra | Terraform, around 35 resources |
| Cost | About $2–3 a day while it's running |

---

## Architecture

![Final architecture](architecture-diagram.png)

Traffic comes in through the ALB in the public subnets, and it forwards to
the ECS tasks in the private subnets on port 8080. The tasks talk to RDS
(also in the private subnets) on 3306, and they get out to ECR, Secrets
Manager and CloudWatch through a NAT gateway.

### Security group chain

Instead of using CIDR blocks, each security group only allows traffic from
the security group in front of it:

```mermaid
flowchart LR
    I(["Internet<br/>0.0.0.0/0"]) -- ":80" --> A["alb-sg"]
    A -- ":8080" --> E["ecs-task-sg"]
    E -- ":3306" --> R["rds-sg"]
```

So the ALB is the only thing you can reach from the internet.

---

## What happened to Weeks 1–11

### Replaced

| Before | After | Notes |
|---|---|---|
| EC2 + Auto Scaling Group (Weeks 3, 6) | ECS Fargate | The launch template turned into a task definition and the ASG turned into an ECS service, so there's no EC2 instances left at all |
| CSV on disk | RDS MySQL | `load_properties()` used to read `rets_property_sample.csv` out of the image, and now it queries MySQL. This was the one app change I had to make, and it's also what makes the backup and restore drill worth doing, since there's nothing to lose if the data ships inside the image |
| Console-built VPC (Week 5) | Terraform VPC | Week 8 already rebuilt it with `terraform-aws-modules/vpc/aws`, so I kept the code version |
| API Gateway + Lambda (Week 7) | ALB | The ALB sits in front of the ECS service instead |
| Bastion host (Week 5) | ECS Exec | There's no instances left to SSH into, so shell access goes through SSM now. No SSH, no port 22, and no keys |

### Kept and rebuilt

| Component | From |
|---|---|
| VPC module | Week 8 |
| Dockerfile and ECS resources | Week 9 |
| GitHub Actions workflow and OIDC role | Week 10 |
| CloudWatch dashboard, alarm and SNS topic | Week 11 |

Before, these were spread across different Terraform folders and random
CLI commands, and now it's all one config.

The ALB from Week 6 is basically the same, but it points at something
different now. Its target group used `target_type = "instance"` to hold
EC2 instances. However, Fargate tasks in `awsvpc` mode each get their own
ENI and private IP, so the target group uses `target_type = "ip"` instead.

### Dropped

| Service | Why |
|---|---|
| DynamoDB | Both depth items use RDS, so there's no point having two databases |
| Lambda and API Gateway | It was just another way to read the data, and it's not part of the core app |
| SQS queues | The app doesn't do anything asynchronous |
| S3 bucket and lifecycle rule | That was a storage class exercise, not part of the app |
| `s3-test-user` | A least-privilege exercise from Week 2 |

### New in Week 12

- Secrets Manager holding the RDS master password, which RDS generates itself
- An RDS DB subnet group, which you need to put the database in private subnets
- An ECR lifecycle policy that keeps the last 10 images
- ECS Exec, with a task role that only has the four `ssmmessages` actions
- A second CloudWatch alarm on `UnHealthyHostCount`

### In short

```
EC2 / ASG       →  ECS Fargate
CSV on disk     →  RDS MySQL
console clicks  →  Terraform
bastion         →  ECS Exec
```

---

## Terraform layout

```
terraform/
├── main.tf          provider, VPC module, three security groups
├── rds.tf           DB subnet group, instance, RDS-managed secret
├── iam.tf           execution role, task role, scoped policies
├── ecr.tf           repository, lifecycle policy
├── alb.tf           load balancer, target group, listener
├── ecs.tf           cluster, log group, task definition, service
├── monitoring.tf    SNS topic and subscription, two alarms, dashboard
├── variables.tf
├── outputs.tf
└── terraform.tfvars.example
```

It's around 35 resources, and about 15 of those come from the VPC module.

---

## CI/CD

```mermaid
flowchart LR
    P["git push<br/>to main"] --> G["GitHub Actions"]
    G -- "OIDC" --> R["github-actions-deploy-role"]
    R --> B["docker build"]
    B --> E["push to ECR"]
    E --> S["ECS force<br/>new deployment"]
```

When I push to `main`, GitHub Actions assumes `github-actions-deploy-role`
through OIDC, builds the image, pushes it to ECR, and forces a new ECS
deployment. There's no AWS credentials stored in GitHub at all.

---

## Setup

### Prerequisites

- AWS CLI set up with credentials for account `870900716189`
- Terraform 1.5 or newer
- Docker Desktop running
- The AWS Session Manager plugin, for ECS Exec

### Deploy

<details>
<summary>1. Variables</summary>

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# edit alert_email
```

</details>

<details>
<summary>2. First apply, which creates the VPC, RDS, IAM, ECR and ALB</summary>

```bash
terraform init
terraform apply
```

RDS takes 5–10 minutes. The ECS service gets created, but its tasks will
fail to start since there's no image yet, and that's expected.

</details>

<details>
<summary>3. Build and push the image</summary>

```bash
cd ../../../PropertyLite

ACCT=$(aws sts get-caller-identity --query Account --output text)
REPO=$ACCT.dkr.ecr.us-east-2.amazonaws.com/property-api

aws ecr get-login-password --region us-east-2 \
  | docker login --username AWS --password-stdin $ACCT.dkr.ecr.us-east-2.amazonaws.com

docker build -t property-api .
docker tag property-api:latest $REPO:latest
docker push $REPO:latest
```

</details>

<details>
<summary>4. Restart the service so it picks up the image</summary>

```bash
aws ecs update-service --cluster training-cluster \
  --service property-api-service --force-new-deployment --region us-east-2

aws ecs wait services-stable --cluster training-cluster \
  --services property-api-service --region us-east-2
```

</details>

<details>
<summary>5. Confirm the SNS subscription</summary>

AWS sends a confirmation email to the address in `terraform.tfvars`, and
the subscription stays in `PendingConfirmation` until you click the link.
This is the one step `terraform apply` can't do for you.

</details>

<details>
<summary>6. Check it works</summary>

```bash
cd ../weeks/week-12/terraform
curl http://$(terraform output -raw alb_dns_name)/health
curl http://$(terraform output -raw alb_dns_name)/properties
```

`/health` returns a status and version, and `/properties` returns three
rows, which the app creates and seeds the first time it starts.

</details>

### Why apply twice?

ECS can't start a task from an image that doesn't exist, and ECR can't
hold an image until the repository exists. So the easiest fix was to split
the apply around the push. In production you'd build and push in CI before
any infrastructure apply, or use a placeholder image in the first task
definition.

---

## Teardown

```bash
cd terraform
terraform destroy
```

This takes 10–15 minutes, and RDS and the NAT gateway are the slow parts.
Since the ECR repository has `force_delete = true` and RDS has
`skip_final_snapshot = true`, destroy finishes without me having to do
anything by hand.

After that I check if anything got left behind:

```bash
aws ec2 describe-addresses --query "Addresses[?AssociationId==null]" --region us-east-2
aws rds describe-db-snapshots --snapshot-type manual --region us-east-2
```

> [!WARNING]
> Manual snapshots survive `terraform destroy` and keep billing until you delete them.

### Running cost

| Item | Roughly |
|---|---|
| NAT gateway | $32/month |
| ALB | $16/month |
| RDS instance | the third big one |
| Total with everything up | $2–3/day |

So I destroy it between sessions.

---

## Monitoring

| CloudWatch dashboard | Alarm history |
|---|---|
| ![Dashboard](screenshots/dashboard.png) | ![Alarm history](screenshots/alarm-history.png) |

| Alarm email | Pipeline run |
|---|---|
| ![Alarm email](screenshots/alarm-email.png) | ![Pipeline run](screenshots/pipeline-run.png) |

---

## Depth items

1. Secrets Manager: [depth-01-secrets-manager.md](depth-01-secrets-manager.md)
2. Backup and restore drill: [depth-02-backup-restore-drill.md](depth-02-backup-restore-drill.md)

---

## Things I found along the way

### GitHub's OIDC subject has numeric IDs in it

The pipeline kept failing for hours with `Not authorized to perform
sts:AssumeRoleWithWebIdentity`. I checked the role ARN, the trust policy
syntax, the identity provider ARN, the audience, and where I put
`id-token: write`, and each one was correct on its own.

However, the subject GitHub actually sends is this:

```
repo:SimonLeeCats@124553466/aws-cloud-engineer-journey@1379383194:ref:refs/heads/main
```

and not the name-only version from the docs. GitHub adds the owner ID and
repo ID because names can change, and otherwise a renamed repo or someone
re-registering the username would get the same trust.

The only place I could see that string was the CloudTrail
`AssumeRoleWithWebIdentity` event, since the AWS error doesn't say what it
compared against.

### Restoring the database breaks Terraform state

Restoring RDS from a snapshot creates a new instance. If you rename it to
take over the old name, the app works again, but Terraform's state still
points at the original `DbiResourceId`, so the next plan shows drift. More
on this in [depth-02](depth-02-backup-restore-drill.md).

### Half of the recovery time was the cutover

| Phase | Time |
|---|---|
| Snapshot restore | 8m 17s |
| Renaming instances + restarting tasks | 9m 25s |
| Total RTO | 17m 42s |

So the data was ready way before the app could actually get to it.

---

## Things I'd change for production

| What I did | Why | In production |
|---|---|---|
| `desired_count = 1` | It keeps the cost down, but any failure means a full outage until a new task starts | Run two tasks across both AZs |
| One NAT gateway | `single_nat_gateway = true` puts one NAT in `us-east-2a`, so if 2a goes down `private2` loses internet too. It saves about $32/month though | One NAT per AZ |
| HTTP only | I don't have a domain, so there's no ACM certificate | Terminate TLS at the ALB |
| `backup_retention_period = 1` | That's the max on the free tier | A longer retention window |
| `AmazonECS_FullAccess` and `AmazonEC2ContainerRegistryPowerUser` on the deploy role | These are way broader than the four API calls the pipeline actually makes | Scope it down to the one ECR repo and ECS service |
| The app creates and seeds its own schema when it starts | Easy for a demo you can rebuild anytime | Schema changes should be a migration step, not every container trying to change the database at boot |

---

## Walkthrough recording

https://www.loom.com/share/d0481b4c545a45988a8e7d2ba002c989
