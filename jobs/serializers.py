from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Job, Application

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password", "role")

    def validate_role(self, value):
        if value not in ["employer", "applicant"]:
            raise serializers.ValidationError("Role must be 'employer' or 'applicant'.")
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "role")


class JobSerializer(serializers.ModelSerializer):
    posted_by = UserSerializer(read_only=True)

    class Meta:
        model = Job
        fields = ("id", "title", "description", "salary", "location",
                  "posted_by", "created_at")


class ApplicationSerializer(serializers.ModelSerializer):
    job = JobSerializer(read_only=True)
    applicant = UserSerializer(read_only=True)

    class Meta:
        model = Application
        fields = ("id", "job", "applicant", "resume_link", "status", "applied_at")


class ApplySerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ("job", "resume_link")

    def validate(self, attrs):
        request = self.context["request"]
        user = request.user

        if user.role != "applicant":
            raise serializers.ValidationError("Only applicants can apply for jobs.")

        job = attrs["job"]
        if job.posted_by == user:
            raise serializers.ValidationError("You cannot apply to your own job.")

        if Application.objects.filter(job=job, applicant=user).exists():
            raise serializers.ValidationError("You have already applied to this job.")

        return attrs

    def create(self, validated_data):
        user = self.context["request"].user
        return Application.objects.create(
            job=validated_data["job"],
            applicant=user,
            resume_link=validated_data["resume_link"],
        )
