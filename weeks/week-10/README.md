**Why OIDC is safer than storing AWS access keys as GitHub secrets.**

An access key in GitHub Secrets is a permanent credential stored outside AWS. Four problems with that:

- **It never expires.** If it leaks, it works until a human notices and
  deletes it. OIDC credentials come from STS and die in about an hour.
- **It lives somewhere I don't control.** GitHub stores and protects it.
  With OIDC, GitHub stores nothing — there is no secret to leak.
- **Nobody rotates keys.** OIDC credentials rotate on every run with no
  effort.
- **A key works from anywhere.** It authenticates a principal, not a
  context. An OIDC trust policy conditions on the `sub` claim, so only
  workflows in one named repository can assume the role.

The exchange: GitHub signs a JWT describing the run (repo, branch, workflow). The workflow sends it to `sts:AssumeRoleWithWebIdentity`. AWS verifies the signature against GitHub's public keys and checks the `aud`
and `sub` claims against the role's trust policy. On a match, STS returns temporary credentials.

GitHub and AWS share no secret — just a public key and a policy condition.


## Pipeline steps

Triggered by a push to `main`:

1. **Checkout** — clone the repo onto a fresh Ubuntu runner
2. **Assume role** — request an OIDC token from GitHub, exchange it with
   STS for temporary AWS credentials
3. **ECR login** — `aws ecr get-login-password` piped into `docker login`
4. **Build and push** — build the image from `PropertyLite/`, tag it with
   the ECR URI, push to the `property-api` repository
5. **Redeploy** — `aws ecs update-service --force-new-deployment`, which
   starts replacement tasks that re-pull `:latest`

Step 5 is required because pushing a new image to an existing tag changes
nothing about the service's configuration — ECS has no reason to act, and
running tasks keep serving the image they pulled at startup.