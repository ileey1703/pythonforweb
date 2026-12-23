from django.core.exceptions import ValidationError as DjangoValidationError
from mcp.server.mcpserver.exceptions import ToolError


def enregistrer(serializer):
    """Valide puis enregistre un serializer DRF ; une erreur de validation devient une ToolError."""
    if not serializer.is_valid():
        details = "; ".join(
            f"{champ} : {' '.join(str(m) for m in messages)}"
            for champ, messages in serializer.errors.items()
        )
        raise ToolError(f"Données refusées - {details}")
    try:
        serializer.save()
    except DjangoValidationError as exc:
        if hasattr(exc, "message_dict"):
            details = "; ".join(
                f"{champ} : {' '.join(str(m) for m in messages)}"
                for champ, messages in exc.message_dict.items()
            )
        else:
            details = "; ".join(str(m) for m in exc.messages)
        raise ToolError(f"Données refusées - {details}")
    return serializer.data
