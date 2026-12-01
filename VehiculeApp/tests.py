from django.urls import reverse
from rest_framework.test import APITestCase

from EntrepriseApp.models import Entreprise, Utilisateur


class VehiculeApiTests(APITestCase):
    def setUp(self):
        self.transporteur = Utilisateur.objects.create_user(
            username="transporteur-api",
            email="transporteur-api@gmail.com",
            password="test-password",
        )
        self.entreprise_transporteur = Entreprise.objects.create(
            raison_social="Transporteur API",
            matricule_fiscal="1234567APM001",
            adresse="Adresse suffisamment longue pour le transporteur",
            type_entreprise="t",
            gerant=self.transporteur,
        )

    def test_vehicle_api_rejects_capacity_outside_vehicle_type_range(self):
        response = self.client.post(
            reverse("vehicule-list"),
            {
                "immatriculation": "API-001",
                "type_vehicule": "camionnette",
                "capacite_kg": 5000,
                "disponible": True,
                "entreprise": self.entreprise_transporteur.pk,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("capacite_kg", response.data)
