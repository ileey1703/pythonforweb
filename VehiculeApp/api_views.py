from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from config.permissions import IsOwnerOrAdmin

from .models import Vehicule
from .serializers import VehiculeSerializer


class VehiculeViewSet(viewsets.ModelViewSet):
    queryset = Vehicule.objects.all()
    serializer_class = VehiculeSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrAdmin]
    
