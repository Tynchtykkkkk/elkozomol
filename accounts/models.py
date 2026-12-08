from django.conf import settings
from django.db import models

ROLES = [("user", "user"), ("moderator", "moderator"), ("admin", "admin")]


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=12, choices=ROLES, default="user")
    city = models.CharField(max_length=80, blank=True)

    def __str__(self):
        return f"{self.user} ({self.role})"
