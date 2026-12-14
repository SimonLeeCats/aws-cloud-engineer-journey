# Depth Item 1 — Secrets Manager

## The problem

PropertyLite needs the RDS master password to connect to the database.
However, all the obvious ways to give it the password end up leaking it
somewhere:

- Baking it into the image means anyone who can pull the image can read
  it, and `docker history` still shows it even if a later layer deletes
  the file
- Putting it as a plain `environment` entry in the task definition means
  anyone with `ecs:DescribeTaskDefinition` can see it, and that's a
  read-only permission most people have
- Passing it as a Terraform variable puts it in `terraform.tfstate` in
  plaintext, and state files get copied to S3, shared around, and
  sometimes committed

## What I did

I set this on `aws_db_instance`:

```hcl
manage_master_user_password = true
```

This makes RDS generate the password itself, write it to a Secrets
Manager secret, and only give back the secret's ARN. So Terraform never
actually gets the password, which means it never ends up in state.

Then the ECS task definition points to the secret instead of the value:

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

When the task starts, ECS grabs the secret and puts it in as a normal
environment variable before the app launches. The app just reads it with
`os.environ["DB_PASSWORD"]` and doesn't even know Secrets Manager exists,
so there's no SDK call or AWS library or anything.

## The `:password::` part

RDS stores the managed credential as JSON:

```json
{"username": "admin", "password": "..."}
```

Without that suffix, `DB_PASSWORD` would get the whole JSON blob and the
connection would fail with an authentication error. The suffix tells ECS
to pull out just the one key. The two colons at the end are the version
stage and version ID, and leaving them empty means "current".

## IAM scoping

The execution role only gets one action on one resource:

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

So it's not `secretsmanager:*` and not a wildcard resource. If this role
ever got compromised, it could only read this one secret.

Also, this goes on the execution role and not a task role. The execution
role is what the ECS agent uses before the container starts, like pulling
the image, writing logs, and fetching secrets. The task role is what the
app itself uses while it's running, and PropertyLite doesn't need one
since it connects to MySQL with a password instead of calling AWS APIs.

## Checking it worked

`describe-task-definition` shows an ARN where the password would be:

```json
"secrets": [
  {
    "name": "DB_PASSWORD",
    "valueFrom": "arn:aws:secretsmanager:us-east-2:870900716189:secret:rds!db-e2aaef8d-2a4e-4427-901b-6c91c1a82d90-lmGZdx:password::"
  }
]
```

The non-sensitive config like `DB_HOST`, `DB_USER` and `DB_NAME` sits next
to it as plain values, which is fine since those aren't secrets.

I also grepped `terraform.tfstate` for the password and it wasn't there.
And the app works, since `curl http://<alb>/properties` returns rows from
RDS, so the password that got to the container is the right one.

## What I'd add for production

Rotation. `manage_master_user_password` supports rotating the password
automatically on a schedule, and I left it off. Turning it on means the
password changes without anyone touching the config, so if it ever leaks
it only works for a limited time.

A customer-managed KMS key. Right now the secret is encrypted with the
default `aws/secretsmanager` key, which anyone in the account with the
right IAM can decrypt. A separate key with its own key policy would lock
that down more.

Secrets for anything else sensitive. Right now the database password is
the only secret, but if I added an API key or a third-party token it would
work the same way.

## One thing worth pointing out

Using Secrets Manager doesn't automatically mean the secret stays out of
plaintext. For example, this also "uses Secrets Manager":

```hcl
resource "aws_secretsmanager_secret_version" "db" {
  secret_string = var.db_password
}
```

But the password would still be sitting in `terraform.tfstate` in plain
text. The difference is who makes the password. Since RDS generates it,
nothing in the chain (Terraform, the task definition, the image, or my
laptop) ever handles the actual password.
