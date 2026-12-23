from django.utils import timezone
from rest_framework import serializers

from .models import Expedition

class ExpeditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expedition
        fields = '__all__'
        read_only_fields = ['reference', 'created_at', 'updated_at']

    def validate_poids_kg(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le poids doit être un nombre positif.")
        return value

    def validate_entreprise(self, value):
        if value.type_entreprise != 'c':
            raise serializers.ValidationError("Une expédition ne peut être créée que par un chargeur.")
        return value

    def validate(self, attrs):
        ville_depart = attrs.get('ville_depart', getattr(self.instance, 'ville_depart', None))
        ville_arrive = attrs.get('ville_arrive', getattr(self.instance, 'ville_arrive', None))
        if ville_depart and ville_arrive and ville_depart.strip().lower() == ville_arrive.strip().lower():
            raise serializers.ValidationError({
                'ville_arrive': "La ville d'arrivée doit être différente de la ville de départ."
            })
        date_souhaitee = attrs.get('date_souhaitee')
        if self.instance is None and date_souhaitee is not None:
            if date_souhaitee.date() < timezone.localdate():
                raise serializers.ValidationError({
                    'date_souhaitee': "La date souhaitée ne peut pas être dans le passé."
                })
        return attrs