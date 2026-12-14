# Depth Item 2 — Backup and Restore Drill

Deliberately destroyed data in the production RDS instance and recovered
it from a snapshot.(UTC)

## Setup

- `training-db`, MySQL 8.0, `db.t3.micro`, 20 GB gp3, encrypted
- `backup_retention_period = 1` — the maximum the free tier plan allows;
  production would use 7–35 depending on the compliance requirement
- Single-AZ, no read replica
- Three rows in `Properties`

## Timeline

| Time (UTC) | Event | Elapsed |
|---|---|---|
| 20:36:17 | Baseline verified — 3 rows via `GET /properties` | |
| 20:36:55 | `create-db-snapshot` issued | |
| 20:39:36 | Snapshot available | 2m 41s |
| ~20:54:00 | `DELETE FROM Properties WHERE L_City = 'Sacramento'` — 2 rows removed | **T-zero** |
| 20:54:25 | Loss confirmed through the app — 1 row returned | |
| 20:54:39 | `restore-db-instance-from-db-snapshot` issued | |
| 21:02:56 | `training-db-restored` available with all 3 rows | 8m 17s |
| 21:03:10 | Rename issued — `training-db` → `training-db-old` | |
| 21:06:20 | Rename issued — `training-db-restored` → `training-db` | |
| 21:09:45 | Both renames complete, endpoint resolves to the restored instance | 6m 35s |
| 21:12:30 | Tasks recycled, 3 rows confirmed through the app | 2m 45s |

**Measured RTO: 18m 30s** — T-zero 20:54:00 to verified recovery 21:12:30.

**RPO: ~14 minutes** — the gap between the snapshot completing at 20:39:36
and the deletion at ~20:54. Any write in that window would have been
permanently lost.

## Getting access to break it

The database sits in private subnets with no bastion host, so there was no
direct SQL path. Rather than standing up a temporary EC2 instance, I
enabled ECS Exec:

```hcl
# ecs.tf
enable_execute_command = true
task_role_arn          = aws_iam_role.ecs_task.arn
```

with a task role granting only the four `ssmmessages:*` actions the SSM
agent needs. That gives a shell inside the running container with no SSH,
no open port 22, no key material, IAM-governed access, and every session
logged in CloudTrail.

This is the modern replacement for the Week 5 bastion pattern. The bastion
was one more internet-facing host to harden, patch and monitor; ECS Exec
removes it entirely.

The deletion then ran with the credentials already in the container's
environment — the ones ECS injected from Secrets Manager at task start.

## Finding 

**A restore does not repair the existing database. It creates a new one.**

`restore-db-instance-from-db-snapshot` produced `training-db-restored`
with its own endpoint. At 21:02:56 the data was fully recovered and the
application was still returning one row, because it was still connected to
the damaged instance.

Recovery isn't complete when the data is back. It's complete when traffic
reaches it.

I resolved this by renaming: `training-db` → `training-db-old`, then
`training-db-restored` → `training-db`. The endpoint hostname follows the
identifier, so the value already baked into the ECS task definition
resolved to the restored instance with no config change. Tasks were then
recycled with `--force-new-deployment` to force reconnection.

The alternative — updating Terraform to reference the new endpoint and
redeploying — is cleaner to read but slower, because it adds a full
apply-and-deploy cycle to the critical path.

## Second finding: recovery desynchronizes Terraform state

After the rename, `terraform plan` shows drift. State records
`aws_db_instance.main` as `training-db`, and the instance now holding that
identifier is a different physical database with a different
`DbiResourceId`.

This is inherent to recovering outside the tool that provisioned the
infrastructure. Options:

- `terraform import` the restored instance to re-adopt it
- Perform the restore through Terraform in the first place, using
  `snapshot_identifier` on the `aws_db_instance` resource
- Destroy and rebuild, acceptable here because the data is now the
  authoritative artifact rather than the instance

For a real incident the second option is the right one: a restore executed
as a Terraform change keeps state and reality in agreement, at the cost of
a slower and less flexible recovery path.

## What the numbers mean for this system

**RTO is dominated by provisioning and cutover, not data.** The snapshot
held three rows and the restore still took 8m 17s, because RDS builds a
complete new instance regardless of content. The rename and redeploy added
another 9m 25s — roughly half the total outage — for work that had nothing
to do with recovering the data.

That means RTO is close to fixed for any single-instance MySQL restore on
this class. Restoring 500 GB would not take meaningfully longer, and no
amount of keeping the dataset small would make this faster. Useful to know
before committing to a number in an SLA.

**RPO is entirely a function of snapshot frequency.** Mine was ~14 minutes
only because the drill ran quickly. A daily automated backup and nothing
else would mean up to 24 hours of loss.

## What I would change for production

**Use point-in-time recovery instead of manual snapshots.** With automated
backups enabled, RDS retains transaction logs and can restore to any second
within the retention window, cutting RPO from hours to about five minutes.
I didn't use it here because the drill was built around an explicit manual
snapshot, but it is strictly better for unplanned loss.

**Multi-AZ.** It solves a different failure — instance or AZ loss, with
automatic failover in 60–120 seconds and zero data loss. It does nothing
for the failure I simulated: a bad `DELETE` replicates to the standby
instantly. Backups and Multi-AZ are not substitutes for each other, which
is worth being explicit about.

**Raise `backup_retention_period`.** Capped at 1 by the free tier plan.
Seven days would be the minimum I'd accept for anything real.

**Script the cutover.** Nine of my eighteen minutes went on renaming
instances and recycling tasks by hand. That sequence is deterministic and
could be a script, which would roughly halve the RTO.

**Rehearse on a schedule.** The gap between "we take backups" and "we have
recovered from a backup" is where most real outages live. Before this drill
I could have told you the steps. I could not have told you that the restore
creates a new endpoint, or that recovery breaks Terraform state.