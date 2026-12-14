# Week 10 — CI/CD with GitHub Actions and OIDC

## Why OIDC is safer than storing access keys in GitHub

If you put an access key in GitHub Secrets, that's a permanent credential
stored outside of AWS, and there's a few problems with that.

First, it never expires. If it leaks, it keeps working until someone
notices and deletes it, while OIDC credentials come from STS and die after
about an hour. It's also stored somewhere I don't control, since GitHub is
the one storing and protecting it. With OIDC, GitHub doesn't store
anything, so there's no secret to leak in the first place.

Also, nobody actually rotates keys, but OIDC credentials rotate on every
run without me doing anything. And a key works from anywhere, because it
authenticates a principal and not a context. An OIDC trust policy checks
the `sub` claim, so only workflows from one specific repo can assume the
role.

So how does the exchange work? GitHub signs a JWT that describes the run
(repo, branch, workflow), and the workflow sends it to
`sts:AssumeRoleWithWebIdentity`. AWS checks the signature against GitHub's
public keys and compares the `aud` and `sub` claims to the role's trust
policy, and if they match, STS gives back temporary credentials.

This means GitHub and AWS don't share any secret, just a public key and a
policy condition.

## Pipeline steps

The [workflow](../../.github/workflows/deploy.yml) runs on every push to
`main`:

1. Checkout, which clones the repo onto a fresh Ubuntu runner
2. Assume role, which gets an OIDC token from GitHub and trades it with
   STS for temporary AWS credentials
3. ECR login, using `aws ecr get-login-password` piped into `docker login`
4. Build and push, which builds the image from `PropertyLite/`, tags it
   with the ECR URI, and pushes it to the `property-api` repo
5. Redeploy, using `aws ecs update-service --force-new-deployment`, which
   starts new tasks that pull `:latest` again

Step 5 is needed because pushing a new image to the same tag doesn't
change anything about the service's config. So ECS has no reason to do
anything, and the running tasks just keep using the image they pulled
when they started.
