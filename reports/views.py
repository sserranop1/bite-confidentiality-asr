from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from reports.models import CloudCostReport, AuditLog
from reports.auth0 import validate_auth0_token, Auth0Error


ALLOWED_ROLES = ["admin_cliente", "finanzas_cliente"]


def create_audit_log(request, payload, result, reason, requested_company_id=None):
    AuditLog.objects.create(
        email=payload.get("https://bite.co/email") if payload else None,
        token_company_id=payload.get("https://bite.co/company_id") if payload else None,
        requested_company_id=requested_company_id,
        endpoint=request.path,
        result=result,
        reason=reason,
    )


@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})


@api_view(["GET"])
def monthly_reports(request):
    requested_company_id = request.GET.get("company_id")

    if not requested_company_id:
        return Response(
            {"error": "company_id is required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        requested_company_id = int(requested_company_id)
    except ValueError:
        return Response(
            {"error": "company_id must be an integer"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        payload = validate_auth0_token(request)

    except Auth0Error as error:
        create_audit_log(
            request=request,
            payload={},
            result="BLOCKED",
            reason=str(error),
            requested_company_id=requested_company_id,
        )
        return Response(
            {"error": "Unauthorized", "reason": str(error)},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    roles = payload.get("https://bite.co/roles", [])
    token_company_id = payload.get("https://bite.co/company_id")
    email = payload.get("https://bite.co/email")

    if not any(role in ALLOWED_ROLES for role in roles):
        create_audit_log(
            request=request,
            payload=payload,
            result="BLOCKED",
            reason="ROLE_NOT_ALLOWED",
            requested_company_id=requested_company_id,
        )
        return Response(
            {"error": "Forbidden", "reason": "ROLE_NOT_ALLOWED"},
            status=status.HTTP_403_FORBIDDEN,
        )

    if token_company_id != requested_company_id:
        create_audit_log(
            request=request,
            payload=payload,
            result="BLOCKED",
            reason="COMPANY_MISMATCH",
            requested_company_id=requested_company_id,
        )
        return Response(
            {"error": "Forbidden", "reason": "COMPANY_MISMATCH"},
            status=status.HTTP_403_FORBIDDEN,
        )

    reports = CloudCostReport.objects.filter(company_id=requested_company_id)

    data = [
        {
            "company_id": report.company_id,
            "company_name": report.company.name,
            "project_name": report.project_name,
            "cloud_provider": report.cloud_provider,
            "month": report.month,
            "total_cost": str(report.total_cost),
        }
        for report in reports
    ]

    return Response(
        {
            "user": email,
            "company_id": token_company_id,
            "reports": data,
        },
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
def audit_logs(request):
    logs = AuditLog.objects.order_by("-created_at")[:100]

    data = [
        {
            "created_at": log.created_at,
            "email": log.email,
            "token_company_id": log.token_company_id,
            "requested_company_id": log.requested_company_id,
            "endpoint": log.endpoint,
            "result": log.result,
            "reason": log.reason,
        }
        for log in logs
    ]

    return Response(data)