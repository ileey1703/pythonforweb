from datetime import date, datetime, time
from typing import Annotated

from django.utils import timezone
from mcp.server.mcpserver.exceptions import ResourceNotFoundError, ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from config.mcp import mcp
from config.mcp_auth import entreprise_courante
from config.mcp_utils import enregistrer
from OffreApp.serializers import OffreSerializer
from .models import Expedition
from .serializers import ExpeditionSerializer


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def rechercher_expeditions(
    ville_depart: Annotated[str | None, Field(description="Ville de départ, ex. Sfax")] = None,
    ville_arrivee: Annotated[str | None, Field(description="Ville d'arrivée, ex. Tunis")] = None,
    date_min: Annotated[date | None, Field(description="Date souhaitée au plus tôt (AAAA-MM-JJ)")] = None,
    date_max: Annotated[date | None, Field(description="Date souhaitée au plus tard (AAAA-MM-JJ)")] = None,
    poids_max_kg: Annotated[float | None, Field(description="Poids maximal transportable, en kg", gt=0)] = None,
) -> list[dict]:
    """Recherche les expéditions publiées sur TransConnect (au plus 20, triées par date souhaitée).

    Tous les filtres sont optionnels et se combinent (ET logique).
    """
    qs = Expedition.objects.filter(statut="publiee").order_by("date_souhaitee")
    if ville_depart:
        qs = qs.filter(ville_depart__iexact=ville_depart)
    if ville_arrivee:
        qs = qs.filter(ville_arrive__iexact=ville_arrivee)
    if date_min:
        qs = qs.filter(date_souhaitee__date__gte=date_min)
    if date_max:
        qs = qs.filter(date_souhaitee__date__lte=date_max)
    if poids_max_kg is not None:
        qs = qs.filter(poids_kg__lte=poids_max_kg)
    return ExpeditionSerializer(qs[:20], many=True).data


@mcp.tool()
def publier_expedition(
    ville_depart: Annotated[str, Field(description="Ville de départ de l'expédition, ex. Tozeur")],
    ville_arrivee: Annotated[str, Field(description="Ville d'arrivée (différente du départ), ex. Sfax")],
    poids_kg: Annotated[float, Field(description="Poids total de la marchandise en kg", gt=0)],
    date_souhaitee: Annotated[date, Field(description="Date de livraison souhaitée (AAAA-MM-JJ)")],
    description: Annotated[str, Field(description="Description de la marchandise à transporter")],
    statut: Annotated[str, Field(description="Statut initial : 'publiee' (défaut) ou 'en_attente'")] = "publiee",
) -> dict:
    """Publie une nouvelle expédition au nom de l'entreprise chargeur connectée."""
    entreprise = entreprise_courante("chargeur")
    dt_souhaitee = timezone.make_aware(datetime.combine(date_souhaitee, time(9, 0)))
    serializer = ExpeditionSerializer(
        data={
            "ville_depart": ville_depart,
            "ville_arrive": ville_arrivee,
            "poids_kg": poids_kg,
            "date_souhaitee": dt_souhaitee.isoformat(),
            "description": description,
            "statut": statut,
            "entreprise": entreprise.pk,  # décidé côté serveur, jamais par l'IA
        }
    )
    return enregistrer(serializer)


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def mes_expeditions(
    statut: Annotated[
        str | None,
        Field(description="Filtre optionnel sur le statut (en_attente, publiee, attribuee, terminee, annulee)"),
    ] = None,
) -> list[dict]:
    """Liste les expéditions de l'entreprise chargeur connectée."""
    entreprise = entreprise_courante("chargeur")
    qs = entreprise.expeditions.order_by("-date_souhaitee")
    if statut:
        qs = qs.filter(statut=statut)
    return ExpeditionSerializer(qs[:20], many=True).data


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def offres_recues(
    reference: Annotated[str, Field(description="Référence de votre expédition, ex. EXP_26_00001")],
) -> list[dict]:
    """Liste les offres reçues sur une de vos expéditions, triées par prix puis par délai."""
    entreprise = entreprise_courante("chargeur")
    expedition = Expedition.objects.filter(reference=reference, entreprise=entreprise).first()
    if expedition is None:
        raise ToolError(f"Expédition {reference} introuvable.")
    offres = expedition.offres.order_by("prix", "delai_jours")
    return OffreSerializer(offres, many=True).data


@mcp.resource("transconnect://expeditions/{reference}", mime_type="application/json")
def fiche_expedition(reference: str) -> dict:
    """Fiche d'une expédition publiée, avec le nombre d'offres déjà reçues."""
    expedition = Expedition.objects.filter(reference=reference, statut="publiee").first()
    if expedition is None:
        raise ResourceNotFoundError(f"Aucune expédition publiée {reference}.")
    data = ExpeditionSerializer(expedition).data
    data["nombre_offres"] = expedition.offres.count()
    return data


@mcp.prompt(title="Trajets compatibles avec mon véhicule")
def trajets_compatibles(ville_depart: str, immatriculation: str) -> str:
    """Prépare la demande du transporteur décrite dans l'étude de cas."""
    return (
        f"Je suis transporteur sur TransConnect. Trouve-moi les expéditions au départ de "
        f"{ville_depart} cette semaine, compatibles avec mon véhicule {immatriculation}. "
        f"Utilise mes_vehicules pour connaître sa capacité, puis rechercher_expeditions. "
        f"Présente les résultats dans un tableau (référence, trajet, poids, date) "
        f"et ne propose aucune offre sans ma confirmation."
    )


@mcp.prompt(title="Comparer les offres reçues")
def comparer_offres(reference: str) -> str:
    """Prépare la demande du chargeur pour comparer les offres sur une expédition."""
    return (
        f"Je suis chargeur sur TransConnect. Consulte les offres reçues pour mon expédition "
        f"{reference} avec offres_recues. Compare-les selon le prix en TND, le délai de "
        f"livraison et le type de véhicule, puis recommande la meilleure option sans "
        f"accepter aucune offre."
    )
