from django.core.management.base import BaseCommand
from reports.models import Company, CloudCostReport


class Command(BaseCommand):
    help = "Create sample companies and cloud cost reports"

    def handle(self, *args, **kwargs):
        CloudCostReport.objects.all().delete()
        Company.objects.all().delete()

        company_a = Company.objects.create(id=1, name="Cliente A")
        company_b = Company.objects.create(id=2, name="Cliente B")

        CloudCostReport.objects.create(
            company=company_a,
            project_name="Proyecto ERP",
            cloud_provider="AWS",
            month="2026-05",
            total_cost=1250.50,
        )

        CloudCostReport.objects.create(
            company=company_a,
            project_name="Proyecto Analítica",
            cloud_provider="AWS",
            month="2026-05",
            total_cost=890.75,
        )

        CloudCostReport.objects.create(
            company=company_b,
            project_name="Proyecto CRM",
            cloud_provider="AWS",
            month="2026-05",
            total_cost=2100.00,
        )

        self.stdout.write(self.style.SUCCESS("Sample data created successfully."))