import boto3


def remediate_failed_checks(results, config, outputs):
    """Apply only the five explicitly supported remediations."""
    ec2 = boto3.client("ec2", region_name=config["aws_region"])
    s3 = boto3.client("s3", region_name=config["aws_region"])
    actions = []

    for item in results:
        if item["status"] == "PASS":
            continue

        check = item["check"]
        try:
            if check == "VPC DNS support":
                ec2.modify_vpc_attribute(
                    VpcId=outputs["vpc_id"], EnableDnsSupport={"Value": True}
                )
                action = "Enabled VPC DNS support"

            elif check == "Security Group SSH is not public":
                # Remove only the exact public TCP/22 permission.
                ec2.revoke_security_group_ingress(
                    GroupId=outputs["security_group_id"],
                    IpPermissions=[{
                        "IpProtocol": "tcp",
                        "FromPort": 22,
                        "ToPort": 22,
                        "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
                    }],
                )
                action = "Revoked public TCP/22 ingress rule"

            elif check == "S3 public access block":
                s3.put_public_access_block(
                    Bucket=outputs["bucket_name"],
                    PublicAccessBlockConfiguration={
                        "BlockPublicAcls": True,
                        "IgnorePublicAcls": True,
                        "BlockPublicPolicy": True,
                        "RestrictPublicBuckets": True,
                    },
                )
                action = "Enabled all four S3 public-access-block settings"

            elif check == "S3 versioning":
                s3.put_bucket_versioning(
                    Bucket=outputs["bucket_name"],
                    VersioningConfiguration={"Status": "Enabled"},
                )
                action = "Enabled S3 bucket versioning"

            elif check == "S3 default encryption":
                s3.put_bucket_encryption(
                    Bucket=outputs["bucket_name"],
                    ServerSideEncryptionConfiguration={
                        "Rules": [{
                            "ApplyServerSideEncryptionByDefault": {
                                "SSEAlgorithm": "AES256"
                            }
                        }]
                    },
                )
                action = "Enabled S3 default AES256 encryption"
            else:
                action = "No remediation function is defined"

            actions.append({
                "check": check, "status": "SUCCESS", "action": action
            })
        except Exception as exc:
            actions.append({
                "check": check, "status": "FAILED",
                "action": "Remediation API call failed",
                "error": str(exc),
            })

    return actions
