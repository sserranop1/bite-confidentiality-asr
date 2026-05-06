output "public_ip" {
  description = "Public IP of the EC2 instance"
  value       = aws_instance.bite_asr_ec2.public_ip
}

output "ssh_command" {
  description = "Command to connect by SSH"
  value       = "ssh -i bite-asr-key ubuntu@${aws_instance.bite_asr_ec2.public_ip}"
}

output "health_url" {
  description = "Django health endpoint"
  value       = "http://${aws_instance.bite_asr_ec2.public_ip}:8000/api/health/"
}