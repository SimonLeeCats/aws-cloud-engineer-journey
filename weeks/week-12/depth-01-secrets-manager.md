# Depth Item 1 — Secrets Manager

## The problem

PropertyLite needs the RDS master password to connect. The obvious ways
to supply it all leak it somewhere:

- **Baked into the image** — anyone who can pull the image can read it,
  and `docker history` shows it even if a later layer deletes the file
- **A plain `environment` entry in the task definition** — visible to
  anyone with `ecs:DescribeTaskDefinition`, which is a read-only
  permission most people have
- **A Terraform variable** — ends up in `terraform.tfstate` in plaintext,
  and state files get copied to S3, shared, and occasionally committed

## What I did

`aws_db_instance` is configured with:

```hcl
manage_master_user_password = true
```

RDS generates the password itself, writes it to a Secrets Manager secret,
and returns only the secret's ARN. Terraform never receives the value, so
it never enters state.

The ECS task definition references the secret rather than the value:

```hcl
environment = [
  { name = "DB_HOST", value = aws_db_instance.main.address },
  { name = "DB_USER", value = var.db_username },
  { name = "DB_NAME", value = var.db_name },
]

secrets = [
  {
    name      = "DB_PASSWORD"
    valueFrom = "${aws_db_instance.main.master_user_secret[0].secret_arn}:password::"
  }
]
```

ECS fetches the secret when the task starts and injects it as an ordinary
environment variable before the process launches. The application reads it
with `os.environ["DB_PASSWORD"]` and has no idea Secrets Manager exists —
no SDK call, no AWS library, no awareness of where the value came from.

## The `:password::` suffix

RDS stores the managed credential as JSON:

```json
{"username": "admin", "password": "..."}
```

Without the suffix, `DB_PASSWORD` would receive that entire JSON blob and
the connection would fail with an authentication error. The suffix tells
ECS to extract a single key. The two trailing colons are the version-stage
and version-id fields, left empty to mean "current."

## IAM scoping

The execution role gets one action on one resource:

```hcl
resource "aws_iam_role_policy" "ecs_secrets" {
  policy = jsonencode({
    Statement = [{
      Effect   = "Allow"
      Action   = "secretsmanager:GetSecretValue"
      Resource = aws_db_instance.main.master_user_secret[0].secret_arn
    }]
  })
}
```

Not `secretsmanager:*`, not a wildcard resource. If this role is ever
compromised, it can read exactly one secret.

Note this is on the **execution** role, not a task role. The execution
role is what the ECS agent uses before the container starts — pulling the
image, writing logs, fetching secrets. The task role is what the
application itself uses at runtime, and PropertyLite doesn't need one
because it talks to MySQL with a password rather than calling AWS APIs.

## Verification

`describe-task-definition` returns an ARN where the password would be:

```json
"secrets": [
  {
    "name": "DB_PASSWORD",
    "valueFrom": "arn:aws:secretsmanager:us-east-2:870900716189:secret:rds!db-e2aaef8d-2a4e-4427-901b-6c91c1a82d90-lmGZdx:password::"
  }
]
```

Non-sensitive config sits alongside it as plain values, which is correct —
`DB_HOST`, `DB_USER` and `DB_NAME` aren't secrets and don't need the
indirection.

A grep for the password value in `terraform.tfstate` finds nothing.

And the application works: `curl http://<alb>/properties` returns rows
from RDS, so the password that reached the container is the right one.

## What I'd add for production

**Rotation.** `manage_master_user_password` supports automatic rotation on
a schedule, which I left off. Enabling it means the password changes
without anyone touching the config, and a leaked credential has a bounded
lifetime.

**A customer-managed KMS key.** The secret is encrypted with the default
`aws/secretsmanager` key, which the whole account can decrypt given the
right IAM. A dedicated key with its own key policy would narrow that.

**Secrets for anything else sensitive.** Right now the database password
is the only secret in the system. An API key or a third-party token would
follow the same pattern.

## The thing worth noting

Using Secrets Manager is not the same as keeping the secret out of
plaintext. This would also have "used Secrets Manager":

```hcl
resource "aws_secretsmanager_secret_version" "db" {
  secret_string = var.db_password
}
```

and the password would sit in `terraform.tfstate` in the clear. The
difference is who generates the value. Letting RDS generate it means no
tool in the chain — Terraform, the task definition, the image, my laptop —
ever handles the plaintext.