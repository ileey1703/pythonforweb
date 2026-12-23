from typing import Annotated

from django.utils import timezone
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from config.mcp import mcp
from config.mcp_auth import entreprise_courante
from config.mcp_utils import enregistrer
from ExpeditionApp.models import Expedition
from .models import offre
from .serializers import OffreSerializer


@mcp.tool()
def proposer_offre(
    reference: Annotated[str, Field(description="Référence de l'expédition, ex. EXP_26_00001")],
    vehicule_id: Annotated[int, Field(description="Identifiant d'un de vos véhicules (voir mes_vehicules)")],
    prix_tnd: Annotated[float, Field(description="Prix proposé en dinars tunisiens")],
    delai_jours: Annotated[int, Field(description="Délai de livraison en jours")],
) -> dict:
    """Propose une offre sur une expédition publiée, au nom de l'entreprise connectée."""
    entreprise = entreprise_courante("transporteur")
    expedition = Expedition.objects.filter(reference=reference).first()
    if expedition is None:
        raise ToolError(f"Aucune expédition {reference}.")
    serializer = OffreSerializer(
        data={
            "expedition": expedition.pk,
            "entreprise": entreprise.pk,  # décidé côté serveur, jamais par l'IA
            "vehicule": vehicule_id,
            "prix": prix_tnd,
            "delai_jours": delai_jours,
            "date_proposition": timezone.now().isoformat(),
        }
    )
    return enregistrer(serializer)


@mcp.tool(annotations=ToolAnnotations(destructive_hint=True))
def retirer_offre(
    offre_id: Annotated[int, Field(description="Identifiant de l'offre proposée à retirer")],
) -> dict:
    """Supprime une offre proposée appartenant à l'entreprise transporteur connectée."""
    entreprise = entreprise_courante("transporteur")
    cible = offre.objects.filter(pk=offre_id, entreprise=entreprise).first()
    if cible is None:
        raise ToolError(f"Offre {offre_id} introuvable.")
    if cible.statut != "p":
        raise ToolError("Seule une offre au statut proposee peut être retirée.")
    offre_supprimee = {"id": cible.pk, "expedition": cible.expedition.reference, "statut": "supprimee"}
    cible.delete()
    return offre_supprimee


@mcp.tool(annotations=ToolAnnotations(destructive_hint=True))
def accepter_offre(
    offre_id: Annotated[int, Field(description="Identifiant de l'offre à accepter pour votre expédition")],
) -> dict:
    """Accepte une offre reçue sur une de vos expéditions (attribue l'expédition et refuse les autres offres)."""
    entreprise = entreprise_courante("chargeur")
    cible = offre.objects.filter(pk=offre_id, expedition__entreprise=entreprise).first()
    if cible is None:
        raise ToolError(f"Offre {offre_id} introuvable.")
    serializer = OffreSerializer(cible, data={"statut": "a"}, partial=True)
    return enregistrer(serializer)
