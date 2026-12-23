from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver import MCPServer

from config.mcp_auth import JWTTokenVerifier

mcp = MCPServer(
    "TransConnect",
    instructions="Serveur MCP de la plateforme TransConnect (fret routier en Tunisie).",
    token_verifier=JWTTokenVerifier(),
    auth=AuthSettings(
        issuer_url="http://127.0.0.1:8000",
        resource_server_url="http://127.0.0.1:8000/mcp",
        validate_token_resource=False,
    ),
)

# Enregistrement des outils, ressources et prompts de chaque application
import ExpeditionApp.mcp_tools  # noqa: E402,F401
import VehiculeApp.mcp_tools  # noqa: E402,F401
import OffreApp.mcp_tools  # noqa: E402,F401
import EntrepriseApp.mcp_tools  # noqa: E402,F401
