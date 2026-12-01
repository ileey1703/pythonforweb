from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from config.permissions import IsOwnerOrAdmin

from .models import offre
from .serializers import OffreSerializer


class OffreViewSet(viewsets.ModelViewSet):
    queryset = offre.objects.all()
    serializer_class = OffreSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrAdmin]
