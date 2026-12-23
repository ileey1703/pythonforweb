from config.mcp import mcp
from config.mcp_auth import entreprise_courante
from .serializers import EntrepriseSerializer


@mcp.resource("transconnect://entreprises/moi", mime_type="application/json")
def mon_entreprise() -> dict:
    """Fiche de l'entreprise associée à l'utilisateur connecté (sans le compte gérant)."""
    entreprise = entreprise_courante()
    data = dict(EntrepriseSerializer(entreprise).data)
    data.pop("gerant", None)
    return data
