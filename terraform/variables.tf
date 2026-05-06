variable "aws_region" {
  description = "AWS Academy region"
  type        = string
  default     = "us-east-1"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.micro"
}

variable "my_ip_cidr" {
  description = "Your public IP in CIDR format. Example: 181.50.20.10/32"
  type        = string
}