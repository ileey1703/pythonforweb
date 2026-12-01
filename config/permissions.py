from rest_framework import permissions


class IsChargeur(permissions.BasePermission):
    """Autorise uniquement les utilisateurs dont le rôle est chargeur."""

    message = "Réservé aux chargeurs."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in ("c", "chargeur")
        )


class IsTransporteur(permissions.BasePermission):
    """Autorise uniquement les utilisateurs dont le rôle est transporteur."""

    message = "Réservé aux transporteurs."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in ("t", "transporteur")
        )



class IsOwnerOrAdmin(permissions.BasePermission):
    message = "Vous n'êtes pas propriétaire de cette ressource."

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        if getattr(user, "is_staff", False) or getattr(user, "is_superuser", False):
            return True
        if getattr(user, "role", None) in ("admin", "administrateur"):
            return True

        if hasattr(obj, "gerant_id"):
            return obj.gerant_id == getattr(user, "pk", None)

        if hasattr(obj, "entreprise_id"):
            entreprise = getattr(obj, "entreprise", None)
            if entreprise is not None:
                if getattr(entreprise, "gerant_id", None) == getattr(user, "pk", None):
                    return True

            user_entreprise = getattr(user, "entreprise", None)
            return bool(
                user_entreprise is not None
                and obj.entreprise_id == user_entreprise.pk
            )

        return False
