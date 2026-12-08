from rest_framework import serializers

from .models import Report


class ReportSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()
    votes = serializers.SerializerMethodField()
    photo_url = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = ["id", "number", "title", "category", "status", "city", "district", "address",
                  "lat", "lng", "urgency", "created", "url", "votes", "photo_url"]

    def get_url(self, obj):
        return obj.get_absolute_url()

    def get_votes(self, obj):
        return obj.vote_total if hasattr(obj, "vote_total") else obj.votes.count()

    def get_photo_url(self, obj):
        return obj.photo.url if obj.photo else ""
