from django.db import models


class Company(models.Model):
    name = models.CharField(max_length=120)

    def __str__(self):
        return self.name


class CloudCostReport(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    project_name = models.CharField(max_length=120)
    cloud_provider = models.CharField(max_length=30)
    month = models.CharField(max_length=20)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.company.name} - {self.project_name} - {self.month}"


class AuditLog(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    email = models.CharField(max_length=200, blank=True, null=True)
    token_company_id = models.IntegerField(blank=True, null=True)
    requested_company_id = models.IntegerField(blank=True, null=True)
    endpoint = models.CharField(max_length=250)
    result = models.CharField(max_length=50)
    reason = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.created_at} - {self.email} - {self.result} - {self.reason}"