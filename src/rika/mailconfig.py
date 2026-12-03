"""Valeurs de réglages mail et test « le mail est-il configuré ? »."""

# valeur écrite par `rika setup` quand l'utilisateur ne configure pas de boîte mail
NO_EMAIL = "No Email Available"


def is_configured(address, password) -> bool:
    """Vrai si l'adresse et le mot de passe sont de vraies valeurs (pas le texte factice)."""
    return (
        isinstance(address, str) and isinstance(password, str)
        and "@" in address and address != NO_EMAIL
        and password.strip() != "" and password != NO_EMAIL
    )
