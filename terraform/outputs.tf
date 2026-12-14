output "vpc_id" {
  value = aws_vpc.project.id
}

output "security_group_id" {
  value = aws_security_group.project.id
}

output "bucket_name" {
  value = aws_s3_bucket.project.bucket
}

output "aws_region" {
  value = var.aws_region
}
