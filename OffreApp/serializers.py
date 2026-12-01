from rest_framework import serializers

from .models import offre


class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model = offre
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]

    