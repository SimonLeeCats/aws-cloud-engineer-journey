# Week 11 — Notes

## CloudWatch

Amazon CloudWatch monitors your AWS resources and applications.
- It has three distinct resources

### Metrics

Numbers over time. Every AWS service publishes them automatically — EC2 publishes CPU, an ALB publishes request counts and HTTP error codes, ECS publishes task CPU and memory, SQS publishes queue depth.

A metric is identified by namespace (`AWS/EC2`), name (`CPUUtilization`), and dimensions — the labels that say which thing this number is about (`InstanceId=i-abc123`, or `AutoScalingGroupName=Week6ASG`).

### Logs

Text output, organized in a hierarchy:

```
Log group    →  /ecs/property-api        (one per application)
Log stream   →  one per task/instance    (one per source)
Events       →  individual lines with timestamps
```

### Alarms

Watch a metric, change state when it crosses a threshold, take an action.

## Well-Architected Framework

The Well-Architected Framework is AWS’s guidance for building good cloud systems. Its six pillars are:

| Pillar | |
|---|---|
| Operational excellence | Run, monitor, and continually improve your systems. |
| Security | Protect data and control who has access. |
| Reliability | Keep systems available and recover from failures. |
| Performance efficiency | Choose resources that handle your workload efficiently. |
| Cost optimization | Meet your needs while avoiding unnecessary spending. |
| Sustainability | Reduce environmental impact by using resources efficiently. |

## Cost Explorer

AWS Cost Explorer helps you understand your AWS spending through charts and reports. You can see which services cost the most, compare spending over time, and forecast future costs.

## The metric for this week

Namespace `AWS/ECS`, metric `CPUUtilization`, dimensions `ServiceName=property-api-service` and `ClusterName=training-cluster`
