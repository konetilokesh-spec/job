from django.shortcuts import render

# Create your views here.
from django.contrib.auth import get_user_model
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView

from .models import Job, Application
from .serializers import (
    RegisterSerializer,
    JobSerializer,
    ApplicationSerializer,
    ApplySerializer,
)
from .permissions import IsEmployer, IsApplicant, IsJobOwner

User = get_user_model()


# ---------- Auth ----------
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


# ---------- Jobs ----------
class JobListCreateView(generics.ListCreateAPIView):
    queryset = Job.objects.all().order_by("-created_at")
    serializer_class = JobSerializer

    def get_permissions(self):
        if self.request.method == "GET":
            return []  # authenticated required by default settings
        return [IsEmployer()]

    def get_queryset(self):
        qs = super().get_queryset()
        title = self.request.query_params.get("title")
        location = self.request.query_params.get("location")
        search = self.request.query_params.get("search")

        if title:
            qs = qs.filter(title__icontains=title)
        if location:
            qs = qs.filter(location__icontains=location)
        if search:
            qs = qs.filter(models.Q(title__icontains=search) |
                           models.Q(location__icontains=search))
        return qs

    def perform_create(self, serializer):
        serializer.save(posted_by=self.request.user)


class JobDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer

    def get_permissions(self):
        if self.request.method in ["PUT", "PATCH", "DELETE"]:
            return [IsEmployer(), IsJobOwner()]
        return []

# Employer: view applicants for a job
class JobApplicationsForEmployerView(generics.ListAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsEmployer]

    def get_queryset(self):
        job_id = self.kwargs["pk"]
        return Application.objects.filter(job__id=job_id,
                                          job__posted_by=self.request.user)
    

# ---------- Applications ----------
class ApplyJobView(generics.CreateAPIView):
    serializer_class = ApplySerializer
    permission_classes = [IsApplicant]

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["request"] = self.request
        return ctx


class MyApplicationsView(generics.ListAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsApplicant]

    def get_queryset(self):
        return Application.objects.filter(applicant=self.request.user).order_by(
            "-applied_at"
        )
