**31/56 - Practice Set 1**
(Was going to take a screenshot but then my browser crashed alongside the exam score) 

EBS volumes can be only attached to one EC2 instance at a time 
AWS EFS (Elastic File System) is a shared network drive for Linux servers.
S3: object storage over HTTP. Not a mounted filesystem.
CloudFront is a Content Delivery Network (CDN) used to distribute content globally with low latency.
Not used to store, uses it to CACHE
Network interfaces (ENIs) remain attached to the instance
Amazon Aurora is AWS's own high-performance relational database, offered through RDS.
RDS is Cheapest small relational database
DataSync is used for data transfer and migration between on‑premises storage and AWS or between AWS services. It is not designed for secure cross‑account sharing of existing S3 data.
IOPS stands for input/output operations per second
Amazon Redshift is AWS's data warehouse: a database built for analytics on huge amounts of data (terabytes to petabytes) using SQL.
running those huge analytics queries on the live app database would slow the website down for users. So companies copy the data into Redshift, which is built for that kind of query, and the app database keeps serving the site.
Aurora is RDS, DynamoDB is NoSQL
Amazon DynamoDB is a fully managed NoSQL database service optimized for key‑value and document data models.
Block storage splits data into fixed-size chunks for fast, in-place edits like a hard drive, while object storage saves data as self-contained bundles with rich metadata in a flat pool for massive scale and lower cost.
EBS snapshots are the native backup mechanism for EBS volumes.
Lambda is a serverless computer service, not a messaging or buffering service.
A cluster placement group places instances close together within a single Availability Zone.
A spread placement group places instances on distinct underlying hardware to reduce correlated failures.
Docker “Multi-Container” + Scaling +  path-based routing = Amazon ECS + Amazon ELB Application Load Balance
AWS CloudFormation simplifies provisioning and management on AWS = Terraform 
AWS PrivateLink allows private connectivity between VPC resources and supported AWS services (like SNS)
AWS Resource Access Manager (RAM) is used to share supported AWS resources across accounts
AWS Direct Connect is primarily used to establish dedicated network connectivity between an on-premises environment and AWS
An on-premises environment ("on-prem") is IT infrastructure a company owns and runs itself, in its own building or data center: its own servers, storage, network gear and power, managed by its own staff.
A presigned URL gives you access to the object identified in the URL, provided that the creator of the presigned URL has permissions to access that object.
your app uses its own IAM credentials to sign a URL for one specific action on one object (e.g. GET listing-photos/R100234.jpg), with an expiration time. Anyone holding that URL can do that one thing until it expires.
EC2 Auto scaling While it can handle variable traffic, it is less cost‑effective and slower to scale compared to Lambda for workloads that fluctuate rapidly between 0 and 500 requests per second.
Kinesis Data Firehose is designed for streaming data delivery to destinations like S3, Redshift, or Elasticsearch.
latency‑based routing is designed to direct traffic to the lowest‑latency endpoint, not to provide failover. 
Active-active: all copies serve traffic at the same time.
Traffic is split across them, e.g. two Regions each handling about 50%.
If one fails, the others are already running and take its share.
Active-passive: one copy (primary) serves traffic, and the other (secondary/standby) waits.
If the primary fails a health check, traffic switches over to the standby.
Benefit: simpler and cheaper. Drawback: the standby sits idle, and the switch takes some time.
Static files get served from CloudFront's edge locations, and EC2 is taken out of that path entirely, so its CPU load drops.
EC2 user data scripts are specifically designed to run at instance launch.
AWS Spot Instances offer up to 90% off On-Demand prices using spare EC2 capacity, but AWS can reclaim them with a 2-minute warning; On-Demand Instances cost more per hour or second (60-second minimum), but stay running reliably without interruption
ALBs and NLBs with IP target mode allow cross‑VPC routing.
ElastiCache is AWS's managed in-memory cache. It keeps data in RAM so reads take sub-millisecond time, compared with the few to tens of milliseconds a database query takes. You put it in front of a database (or use it as a fast store) to take load off the database and speed up the app.
AWS Key Management Service (AWS KMS) encryption
AWS Batch is a fully managed service that schedules, queues, and runs batch computing jobs at scale. It is suitable for recurring financial analysis tasks
Amazon Lex is a service for building conversational interfaces, such as chatbots and voice assistants
Amazon Athena is a serverless interactive query service that analyzes data stored in Amazon S3 using SQL
Transfer Acceleration is an Amazon S3 feature for speeding up uploads
Multi-master means several database nodes can all accept writes at the same time, instead of one writer plus read-only replicas. - AWS Aurora 
Amazon ElastiCache Redis is single‑threaded and optimized for advanced data structures, pub/sub, and persistence.
NAT gateway requires an internet gateway to route traffic to the internet.
Amazon Elastic Transcoder is designed to convert media files between formats and resolutions.
Amazon EMR (Elastic MapReduce) is AWS's managed big data processing platform. It runs popular open-source tools
Incorrect because ALB cannot selectively route based on file location.
ElastiCache is for caching database queries or application data in memory


**35/50 - Practice Set 2** 

Reserved Instances, it is necessary to commit to use for 1 or 3 years 
Aurora Global Database is a single Aurora database that spans multiple AWS Regions:
Global and Fast 
Identity federation is a trust setup between different systems or organizations that lets users sign in once and access apps across separate domains without creating new passwords every time
a trust setup between different systems or organizations that lets users sign in once and access apps across separate domains without creating new passwords every time. Instead of storing passwords everywhere, an Identity Provider (IdP) verifies who you are and passes proof of that login to a Service Provider (SP) or application.
Amazon Cognito is a managed AWS identity and access management service that handles sign-up, sign-in, and access control for web, mobile, and API applications without requiring you to run authentication servers.
SAML (Security Assertion Markup Language) is an XML-based open standard that lets you log in once and access multiple apps without typing your password again.
Cognito is for your app's customers signing into your website or mobile app. It isn't for employees signing into the AWS console
RDS can use read replicas, but DynamoDB cannot. 
SQS provides decoupling but doesn’t support real-time SQL queries
Real-time streaming means data arrives continuously, one event at a time, and gets processed right away, within seconds or less. It isn't saved up and handled later.
Website clickstreams: every click, as it happens
Kinesis Data Streams: takes in and holds the live stream, with replay
Kinesis Data Analytics (now Managed Service for Apache Flink): processes and queries the stream as it flows
Firehose: delivers the stream into S3, Redshift or OpenSearch in near real time (it buffers for about 60 seconds)
Batch processing means you collect data over a period of time and process it all at once later, instead of handling each event the moment it arrives.
AWS Glue is AWS's serverless data integration (ETL) service. It finds your data, figures out its structure, and moves and transforms it, without you managing any servers.
ETL stands for Extract (pull data out of a source), Transform (clean it, reshape it, join it), and Load (put it somewhere useful).
A data warehouse is a centralized system that collects, cleans, and stores current and historical data from multiple sources
Incorrect because Aurora supports global read replicas, but only one region can accept writes (primary region).
Direct Connect establishes a dedicated network connection between on‑premises and AWS.  
Gateway endpoints are used to connect VPCs to AWS services like S3 or DynamoDB. They do not provide VPC‑to‑VPC connectivity
AWS Transit Gateway is a central network hub that connects many VPCs and on-premises networks through one point, instead of linking each pair directly.
The problem it solves: VPC peering is one-to-one and not transitive.
Redshift queries cannot be queued in SQS for execution.
Network Load Balancer is designed for distributing traffic across compute instances. It is not relevant for static content hosting. (NLB)
Incorrect because scaling rules are handled by DynamoDB Auto Scaling, not DAX.
customer gateway is used for VPN connections to on‑premises networks
step/siple scaling reacts to CloudWatch alarms based on thresholds 
Amazon EFS provides NFS functionality and can be used from multiple EC2 instances
Amazon FSx for Windows is a fully managed, reliable, and scalable file storage service accessible via the SMB protocol standard for Windows file sharing.
Partition placement groups place EC2 instances in different racks by partition. Suitable for distributed processing.
AWS Snowball to archive large amounts of data to Glacier while avoiding line congestion
CloudFront geo-restriction (also called geoblocking) lets you allow or block viewers by country when they request your content through CloudFront.
DynamoDB fails one requirement: "joining multiple tables to retrieve data.
Service Control Policies (SCPs) are guardrails set at the AWS Organizations level. They cap the maximum permissions for every account they're attached to.
The point of the explanation: EC2 has a fixed capacity, and S3 scales automatically. So static files belong on S3.
Snowball device is a service that backs up on-premises data to an external physical device and migrates it to AWS. 
Storage Gateway connects your on-premises servers to AWS storage. It runs on-prem as a virtual machine or a hardware appliance.
On-prem servers see a normal network file share, over NFS (Linux) or SMB (Windows).
FSx for Lustre covers both:
It's built for HPC, ML and financial modeling, with sub-millisecond latency and massive throughput.
You link it to an S3 bucket (a data repository association). The S3 objects show up as files in the Lustre file system and load on first access. Results can be written back to S3.
Amazon Security Token Service (STS) is used for requesting temporary credentials.
Purple, resource-based policy: for example a bucket policy that names the user directly
Blue, permissions boundary: the ceiling on the user or role
Yellow, identity-based policy: the user's or role's own permissions
DynamoDB Streams capture item‑level changes in a DynamoDB table.
Aurora Global Database is one Aurora database stretched across several AWS Regions.
One primary Region handles all writes. You can add up to 5 secondary Regions, which are read-only copies.
encryption cannot be added directly to an unencrypted RDS instance or its replicas.
Take a snapshot of the unencrypted master.
Copy the snapshot and enable KMS encryption.
Restore a new encrypted master DB instance from that snapshot.
Create the cross‑region Read Replica from the encrypted master.
IAM policies only apply within a single account. 
AWS Resource Access Manager (RAM) Incorrect because RAM is used for sharing AWS resources (like VPC subnets or Route 53 Resolver rules)
SCP with an allow rule Incorrect because SCPs are deny‑based by design. They cannot grant permissions; they only restrict them. Allow rules in SCPs do not exist.
