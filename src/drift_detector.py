import boto3


def _check(name, resource, expected, actual, passed, details=""):
    return {
        "check": name,
        "resource": resource,
        "expected": expected,
        "actual": actual,
        "status": "PASS" if passed else "FAIL",
        "details": details,
    }


def detect_drift(config, outputs):
    region = config["aws_region"]
    ec2 = boto3.client("ec2", region_name=region)
    s3 = boto3.client("s3", region_name=region)

    vpc_id = outputs["vpc_id"]
    sg_id = outputs["security_group_id"]
    bucket = outputs["bucket_name"]
    rules = config["checks"]
    results = []

    # 1. VPC DNS support
    vpc_data = ec2.describe_vpc_attribute(
        VpcId=vpc_id, Attribute="enableDnsSupport"
    )
    dns_enabled = vpc_data["EnableDnsSupport"]["Value"]
    results.append(_check(
        "VPC DNS support", vpc_id, rules["vpc_dns_support"]["expected"],
        dns_enabled, dns_enabled is rules["vpc_dns_support"]["expected"]
    ))

    # 2. Security group: SSH must not be open to the world
    sg_data = ec2.describe_security_groups(GroupIds=[sg_id])["SecurityGroups"][0]
    forbidden = rules["security_group_ssh_not_public"]["forbidden_cidr"]
    port = rules["security_group_ssh_not_public"]["port"]
    public_ssh_rules = []
    for permission in sg_data.get("IpPermissions", []):
        protocol = permission.get("IpProtocol")
        from_port = permission.get("FromPort")
        to_port = permission.get("ToPort")
        if protocol == "tcp" and from_port <= port <= to_port:
            for ip_range in permission.get("IpRanges", []):
                if ip_range.get("CidrIp") == forbidden:
                    public_ssh_rules.append({
                        "protocol": protocol,
                        "from_port": from_port,
                        "to_port": to_port,
                        "cidr": forbidden,
                    })
    ssh_safe = len(public_ssh_rules) == 0
    results.append(_check(
        "Security Group SSH is not public", sg_id, "No TCP/22 rule from " + forbidden,
        public_ssh_rules, ssh_safe
    ))

    # 3. S3 public access block: all four controls must be true
    try:
        pab = s3.get_public_access_block(Bucket=bucket)["PublicAccessBlockConfiguration"]
        pab_actual = {
            "BlockPublicAcls": pab.get("BlockPublicAcls", False),
            "IgnorePublicAcls": pab.get("IgnorePublicAcls", False),
            "BlockPublicPolicy": pab.get("BlockPublicPolicy", False),
            "RestrictPublicBuckets": pab.get("RestrictPublicBuckets", False),
        }
        pab_ok = all(pab_actual.values())
    except s3.exceptions.NoSuchPublicAccessBlockConfiguration:
        pab_actual = None
        pab_ok = False
    results.append(_check(
        "S3 public access block", bucket, True, pab_actual, pab_ok,
        "All four public-access-block settings must be true."
    ))

    # 4. S3 versioning
    versioning = s3.get_bucket_versioning(Bucket=bucket).get("Status", "Disabled")
    versioning_expected = rules["s3_versioning"]["expected"]
    results.append(_check(
        "S3 versioning", bucket, versioning_expected, versioning,
        versioning == versioning_expected
    ))

    # 5. S3 default encryption
    try:
        encryption = s3.get_bucket_encryption(Bucket=bucket)
        algorithm = encryption["ServerSideEncryptionConfiguration"]["Rules"][0][
            "ApplyServerSideEncryptionByDefault"
        ]["SSEAlgorithm"]
    except s3.exceptions.ServerSideEncryptionConfigurationNotFoundError:
        algorithm = None
    encryption_expected = rules["s3_default_encryption"]["expected"]
    results.append(_check(
        "S3 default encryption", bucket, encryption_expected, algorithm,
        algorithm == encryption_expected
    ))

    return results
