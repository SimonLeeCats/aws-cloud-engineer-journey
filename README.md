# AWS Cloud Engineer

![Terraform](https://img.shields.io/badge/Terraform-844FBA?logo=terraform&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![ECS Fargate](https://img.shields.io/badge/ECS-Fargate-FF9900?logo=amazonecs&logoColor=white)
![RDS MySQL](https://img.shields.io/badge/RDS-MySQL-527FFF?logo=amazonrds&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-OIDC-2088FF?logo=githubactions&logoColor=white)

This is everything I did over 12 weeks of learning AWS, from September to
December 2026. Instead of building something new every week, I kept using
the same app the whole time, PropertyLite, which is a small Flask API that
serves real estate listings. In Week 3 it ran on one EC2 instance I set up
by hand, and by Week 12 it's a container on ECS Fargate behind a load
balancer, reading from RDS MySQL and redeploying itself whenever I push to
`main`. The whole environment is built with Terraform, so none of it is
clicked together in the console anymore.

Every week has its own folder in [`weeks/`](weeks/) with my notes, a
runbook or write-up for the lab, and screenshots.

## Where it ended up

![Final architecture](weeks/week-12/architecture-diagram.png)

The only thing you can reach from the internet is the ALB. It forwards
traffic to the ECS tasks in the private subnets, and those talk to RDS,
which is also private. Each security group only lets in traffic from the
one in front of it, so it's chained like this:

```
internet → alb-sg → ecs-task-sg → rds-sg
```

The database password comes from Secrets Manager, and GitHub Actions logs
into AWS with OIDC, so there's no access keys sitting in GitHub. If you
want the full breakdown of the final build, it's in the
[Week 12 README](weeks/week-12/README.md).

## Week by week

| Week | Topic | What I did |
|---|---|---|
| [1](weeks/week-01/) | IAM basics | Root account, IAM, and the shared responsibility model. Also turned on MFA and set up a zero-spend budget |
| [2](weeks/week-02/) | IAM policies and S3 | Wrote [`S3UploaderOnly`](weeks/week-02/policies/S3UploaderOnly-Simon.json), a policy that only allows `PutObject` and `GetObject`, and attached it to a test user |
| [3](weeks/week-03/) | EC2 | Launched an instance that installs and runs PropertyLite through a user data script, then snapshotted the volume |
| [4](weeks/week-04/) | Storage and databases | S3 storage classes, lifecycle rules, versioning, RDS Multi-AZ, DynamoDB, and getting used to the AWS CLI |
| [5](weeks/week-05/) | Networking | Built a VPC with public and private subnets, an internet gateway and a NAT gateway, then SSH'd into a private instance through a bastion |
| [6](weeks/week-06/) | Load balancing and scaling | Put PropertyLite behind an ALB with an Auto Scaling Group and load tested it with `stress-ng` |
| [7](weeks/week-07/) | Serverless | Lambda behind API Gateway reading from DynamoDB, plus SQS with a dead letter queue and SNS |
| [8](weeks/week-08/) | Terraform | Rebuilt the Week 5 VPC in code with the `terraform-aws-modules/vpc/aws` module |
| [9](weeks/week-09/) | Containers | Dockerized PropertyLite, pushed it to ECR and ran it on ECS Fargate with Terraform |
| [10](weeks/week-10/) | CI/CD | A [GitHub Actions workflow](.github/workflows/deploy.yml) that builds, pushes and redeploys every time I push to `main`, using OIDC |
| [11](weeks/week-11/) | Monitoring | CloudWatch dashboard, an alarm that emails me through SNS, and the Well-Architected pillars |
| [12](weeks/week-12/) | Capstone | Combined everything into one Terraform config and moved the data from a CSV into RDS. Also did a Secrets Manager deep dive and a backup and restore drill |

## How PropertyLite changed

| | Week 3 | Week 12 |
|---|---|---|
| Runs on | One EC2 instance | ECS Fargate |
| Set up with | A user data script | A Docker image in ECR |
| Data | A CSV file shipped with the app | RDS MySQL in a private subnet |
| Traffic comes in through | The instance's public IP | An Application Load Balancer |
| Getting a shell | SSH, later through a bastion | ECS Exec over SSM, no open ports |
| Deploys | By hand | GitHub Actions on push |
| Infrastructure | Console | Terraform |

## Running it

The setup and teardown steps are in the
[Week 12 README](weeks/week-12/README.md#setup). It costs around $2–3 a
day when everything's up, mostly from the NAT gateway, the ALB and RDS, so
I just run `terraform destroy` between sessions.

## What's next

I'm studying for the AWS Solutions Architect Associate right now. My
practice scores so far are 31/56 and 35/50, and my notes on what I got
wrong are in [examscores.md](weeks/week-12/examscores.md).
