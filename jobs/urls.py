from django.urls import path
from .views import (
    RegisterView,
    JobListCreateView,
    JobDetailView,
    ApplyJobView,
    MyApplicationsView,
    JobApplicationsForEmployerView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),

    path("jobs/", JobListCreateView.as_view(), name="job_list_create"),
    path("jobs/<int:pk>/", JobDetailView.as_view(), name="job_detail"),
    path("jobs/<int:pk>/applications/", 
         JobApplicationsForEmployerView.as_view(), name="job_applications"),

    path("apply/", ApplyJobView.as_view(), name="apply_job"),
    path("myapplications/", MyApplicationsView.as_view(), name="my_applications"),
]
