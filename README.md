# AWS Cloud Engineer

![Terraform](https://img.shields.io/badge/Terraform-844FBA?logo=terraform&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![ECS Fargate](https://img.shields.io/badge/ECS-Fargate-FF9900?logo=amazonecs&logoColor=white)
![RDS MySQL](https://img.shields.io/badge/RDS-MySQL-527FFF?logo=amazonrds&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-OIDC-2088FF?logo=githubactions&logoColor=white)

Twelve weeks of learning AWS by building things, from September to December 2026.

I used one small app the whole way through. PropertyLite is a Flask API
that serves real-estate listings. In Week 3 it ran on a single EC2
instance that I set up by hand. By Week 12 it runs as a container on ECS
Fargate behind a load balancer, reads from RDS MySQL, and deploys itself
whenever I push to `main`. Terraform builds the whole environment.

Each week has a folder under [`weeks/`](weeks/) with my notes on the
concepts, a runbook or write-up of the lab, and screenshots.

## Where it ended up

![Final architecture](weeks/week-12/architecture-diagram.png)

The ALB is the only thing reachable from the internet. It forwards to
ECS tasks in private subnets, and those tasks talk to RDS, which is also
private. Each security group only accepts traffic from the security group
in front of it:

```
internet → alb-sg → ecs-task-sg → rds-sg
```

The database password comes from Secrets Manager. GitHub Actions gets
into AWS through OIDC, so there are no access keys stored in GitHub.

The full write-up of the final build is in the
[Week 12 README](weeks/week-12/README.md).

## Week by week

| Week | Topic | What I built or did |
|---|---|---|
| [1](weeks/week-01/) | IAM basics | Learned the root account, IAM, and the shared responsibility model |
| [2](weeks/week-02/) | IAM policies and S3 | Wrote [`S3UploaderOnly`](weeks/week-02/policies/S3UploaderOnly-Simon.json), a policy that only allows `PutObject` and `GetObject`, and attached it to a test user |
| [3](weeks/week-03/) | EC2 | Launched an instance that installs and starts PropertyLite through a user data script, then snapshotted its volume |
| [4](weeks/week-04/) | Storage and databases | S3 storage classes, lifecycle rules and versioning, RDS Multi-AZ, DynamoDB partition keys, and working from the AWS CLI |
| [5](weeks/week-05/) | Networking | Built a VPC with public and private subnets, an internet gateway and a NAT gateway, then reached a private instance through a bastion host using SSH agent forwarding |
| [6](weeks/week-06/) | Load balancing and scaling | Put PropertyLite behind an ALB with a launch template and Auto Scaling Group, then load tested it with `stress-ng` |
| [7](weeks/week-07/) | Serverless | Lambda behind an API Gateway HTTP API, plus SQS with a dead-letter queue and SNS |
| [8](weeks/week-08/) | Terraform | Rebuilt the Week 5 VPC in code using the `terraform-aws-modules/vpc/aws` module |
| [9](weeks/week-09/) | Containers | Wrote a Dockerfile for PropertyLite, pushed the image to ECR and ran it on ECS Fargate with Terraform |
| [10](weeks/week-10/) | CI/CD | Added a [GitHub Actions workflow](.github/workflows/deploy.yml) that builds, pushes and redeploys on every push to `main`, authenticating with OIDC |
| [11](weeks/week-11/) | Monitoring | CloudWatch dashboard, a CPU alarm that emails me through SNS, and the Well-Architected pillars |
| [12](weeks/week-12/) | Capstone | Put everything into one Terraform configuration and moved the data from a CSV into RDS. Also did a Secrets Manager deep dive and a backup and restore drill |

## How PropertyLite changed along the way

| | Week 3 | Week 12 |
|---|---|---|
| Runs on | One EC2 instance | ECS Fargate |
| Set up by | A user data script | A Docker image in ECR |
| Data | A CSV file shipped with the app | RDS MySQL in a private subnet |
| Traffic comes in through | The instance's public IP | An Application Load Balancer |
| Admin access | SSH, later through a bastion | ECS Exec over SSM, no open ports |
| Deploys | By hand | GitHub Actions on push |
| Infrastructure | Clicked together in the console | Terraform |

## Things that went wrong and what I learned

**The app I deployed in Week 3 didn't exist.** I couldn't curl my server
and spent a while on security groups before I noticed I never put any of
`app.py` into the startup script.

**Auto scaling jumped from 2 to 4 instances, not 3.** In Week 6 I ran
`stress-ng` on both instances, so group CPU hit 99% and the target
tracking policy added two at once. The timeline is in the
[load test report](weeks/week-06/load-test-report.md).

**My SQS message ended up in the dead-letter queue even though nothing
failed.** I was receiving messages by hand and never deleting them. Every
receive counted toward `maxReceiveCount`, and after three the message
moved to the DLQ.

**GitHub's OIDC subject wasn't what the docs said.** The pipeline failed
for hours with `Not authorized to perform sts:AssumeRoleWithWebIdentity`.
GitHub includes the numeric owner and repo IDs in the subject, and the
only place I could see the real value was the CloudTrail event:

```
repo:SimonLeeCats@124553466/aws-cloud-engineer-journey@1379383194:ref:refs/heads/main
```

**Restoring a database breaks Terraform state.** Restoring RDS from a
snapshot creates a new instance. Renaming it to take the old one's place
gets the app working again, but Terraform still points at the old
resource ID. Half the recovery time in my drill was this cutover, not the
restore itself (8m 17s to restore, then 9m 25s to rename and restart the
tasks).

## Repo layout

```
.
├── .github/workflows/deploy.yml   build, push to ECR, redeploy ECS
├── PropertyLite/                  the Flask app and its Dockerfile
└── weeks/
    ├── week-01/ … week-11/        notes, runbooks, screenshots
    └── week-12/
        ├── README.md              final architecture and setup
        ├── terraform/             the full environment
        └── depth-01, depth-02     Secrets Manager, backup and restore
```

## Running it

Setup and teardown steps are in the
[Week 12 README](weeks/week-12/README.md#setup). It costs about $2–3 a
day while it's up, mostly the NAT gateway, the ALB and RDS, so I tear it
down with `terraform destroy` between sessions.

## What's next

I'm studying for the AWS Solutions Architect Associate exam. My practice
scores so far are 31/56 and 35/50, and my notes on the questions I got
wrong are in [examscores.md](weeks/week-12/examscores.md).
