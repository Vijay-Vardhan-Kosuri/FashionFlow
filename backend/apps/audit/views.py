from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from apps.rbac.permissions import HasRBACPermission
from .models import AuditLog
from .serializers import AuditLogSerializer


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related("user").all()
    serializer_class = AuditLogSerializer
    permission_classes = [HasRBACPermission]
    required_permission = "audit.view"
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["action", "module", "user", "record_type"]
    search_fields = ["description", "record_id", "module", "user__email"]
    ordering_fields = ["timestamp", "action", "module"]
    ordering = ["-timestamp"]
