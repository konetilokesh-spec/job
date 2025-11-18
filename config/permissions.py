from rest_framework.permissions import BasePermission


class IsEmployer(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "employer"


class IsApplicant(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "applicant"


class IsJobOwner(BasePermission):
    """Only employer who created the job can update/delete it."""

    def has_object_permission(self, request, view, obj):
        return request.user == obj.posted_by
