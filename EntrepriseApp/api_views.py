from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from .models import Entreprise
from .serializers import EntrepriseSerializer
from config.permissions import IsOwnerOrAdmin


class EntrepriseViewSet(viewsets.ModelViewSet):
    queryset = Entreprise.objects.all()
    serializer_class = EntrepriseSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrAdmin]
