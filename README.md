# Drift Detection & Automated Compliance Remediation

A small AWS security-compliance demo built with Terraform, Python, Boto3 and YAML.

## What it checks

1. VPC DNS support is enabled.
2. Security Group does not expose TCP/22 to `0.0.0.0/0`.
3. All four S3 Block Public Access controls are enabled.
4. S3 bucket versioning is enabled.
5. S3 default encryption uses AES256.

The tool can detect drift, optionally remediate these five checks, re-check AWS, and write JSON/HTML reports.

## Prerequisites

- AWS account and an IAM identity for this demo
- AWS CLI v2
- Terraform >= 1.5
- Python 3.10+
- VS Code

## 1. Configure AWS CLI

In PowerShell:

```powershell
aws configure
aws sts get-caller-identity
```

Use an IAM user/role with only the permissions required for this demo. Do not paste AWS access keys into source files or commit them to GitHub.

## 2. Create infrastructure

```powershell
cd terraform
terraform init
terraform fmt
terraform validate
terraform plan
terraform apply
terraform output
cd ..
```

Review the plan before applying. This creates a VPC, Security Group and S3 bucket. AWS may charge for resources or usage; destroy them when finished.

## 3. Set up Python

From the project root:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this for the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 4. Run detection

```powershell
python src/main.py
```

The first run should show all five checks as PASS.

## 5. Introduce controlled drift

In the AWS Console, select the same region configured in `terraform/terraform.tfvars` (`ap-south-1` by default).

- VPC: disable DNS resolution/support for the project VPC.
- Security Group: add an inbound rule TCP port 22, source `0.0.0.0/0`.
- S3: disable bucket versioning.
- S3: remove the bucket's default server-side encryption configuration.
- S3: turn off one or more Block Public Access controls.

For a safe demo, use a disposable account and do not place real data in this bucket. Do not launch an EC2 instance or store credentials in the bucket. Public SSH exposure is intentionally a compliance failure; remove it promptly.

Run detection again:

```powershell
python src/main.py
```

Expected: the changed checks show FAIL.

## 6. Remediate and verify

```powershell
python src/main.py --remediate
```

The script fixes only the five supported settings, then fetches the configurations again. Inspect the after-remediation status and generated reports.

Reports:
- `reports/compliance-report.json`
- `reports/compliance-report.html`

## IAM permissions

For a demo identity, permissions must cover:
- EC2 read: `ec2:DescribeVpcs`, `ec2:DescribeVpcAttribute`, `ec2:DescribeSecurityGroups`
- EC2 write: `ec2:ModifyVpcAttribute`, `ec2:RevokeSecurityGroupIngress`
- S3 read: `s3:GetPublicAccessBlock`, `s3:GetBucketVersioning`, `s3:GetEncryptionConfiguration`
- S3 write: `s3:PutPublicAccessBlock`, `s3:PutBucketVersioning`, `s3:PutEncryptionConfiguration`
- Terraform provisioning: permissions to create/read/delete the VPC, Security Group, S3 bucket, bucket public access block, versioning and encryption configuration, plus `ec2:Describe*` and `sts:GetCallerIdentity`.

For a real deployment, scope permissions to the specific resources and separate Terraform provisioning permissions from runtime remediation permissions. Avoid attaching `AdministratorAccess`.

## CI/CD and Security Scanning

This project uses GitHub Actions for continuous integration.

The workflow automatically runs on pushes and pull requests to the main branch.

It performs:
- Python syntax validation
- Python unit tests
- Terraform formatting checks
- Terraform initialization and validation
- Terraform security scanning using Checkov

The pipeline validates code but does not automatically deploy infrastructure to AWS.

## Cost Management

- No EC2 instance is launched.
- AWS resources are created only for demonstration.
- Resources are tagged with the project name.
- Terraform destroy is used to clean up resources after the demo.
- AWS Pricing Calculator can be used to estimate infrastructure costs.

## Important behavior / limitations

- The SSH remediation revokes the exact TCP/22 `0.0.0.0/0` permission. If the AWS rule is represented differently (for example, a broader port range), inspect it and adjust the remediation safely.
- The detector treats missing S3 public access block or encryption configuration as FAIL.
- The demo uses AES256 default encryption. AWS also supports other encryption configurations; this project intentionally checks only AES256.
- Terraform state can contain infrastructure metadata. Keep it local and out of Git.
- This is a learning/demo implementation, not a production-grade continuous compliance service.

## Cleanup

After your demo, destroy the AWS resources:

```powershell
cd terraform
terraform destroy
```

Confirm the plan before typing `yes`. Ensure the S3 bucket is empty first; if you upload objects, delete them before destroying the bucket.
