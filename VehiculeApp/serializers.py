from rest_framework import serializers

from .models import CAPACITES_VEHICULE, Vehicule


class VehiculeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicule
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]

    def validate_capacite_kg(self, value):
        if value <= 0:
            raise serializers.ValidationError("La capacité doit être un nombre positif.")
        return value

    def validate_entreprise(self, value):
        if value.type_entreprise != "t":
            raise serializers.ValidationError(
                "Un véhicule ne peut être créé que pour une entreprise transporteur."
            )
        return value

    
