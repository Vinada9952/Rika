import webbrowser
from rika.config import MAX_RETRIES
from rika.errors import NoResponseError
from rika.model import Model


# def webSearch( query: str ):
#     for i in range( MAX_RETRIES ):
#         try:
#             result = Model.askModel(
#                 WEB_MODEL,
#                 [
#                     {
#                         "role": "system",
#                         "content": "Va chercher sur internet la réponse à la question de l'utilisateur."
#                     },
#                     {
#                         "role": "user",
#                         "content": query
#                     }
#                 ],
#                 "high",
#                 MAX_RETRIES,
#                 Model.Verification.rawResponse
#             )
#             print( result )
#             return result, True
#         except NoResponseError as e:
#             result = str( e )
#     return result, True

def webSearch(query):
    """
    Recherche web pour une IA.

    Args:
        query (str): Recherche à effectuer
        max_results (int): Nombre de résultats retournés

    Returns:
        list: Résultats avec titre, lien et description
    """

    return Model.askWebModel( query ), True

# =====================
# TOOL: openLink
# =====================
def openLink( query: str, is_direct_link ):
    if is_direct_link:
        success = webbrowser.open( query )
        if success:
            return f"ouverture de {query} réussie", False
        return f"ouverture de {query} raté", True
    
    for i in range( MAX_RETRIES ):
        try:
#             link = Model.askModel(
#                 WEB_MODEL,
#                 [
#                     {
#                         "role": "system",
#                         "content": """
# Ton role est de donner un lien web à entrer dans un navigateur.
# Tu dois uniquement donner le lien web et rien d'autre.
# Le lien que tu vas donner doit corresprondre le plus possible à la demande de l'utilisateur
# """
#                     },
#                     {
#                         "role": "user",
#                         "content": query
#                     }
#                 ],
#                 "high",
#                 MAX_RETRIES,
#                 Model.Verification.isLink
#             )
            # FIXME : Make ai search for real link, not just guess
            link = Model.askModel(
                [
                    {
                        "role": "system",
                        "content": """
Ton role est de donner un lien web à entrer dans un navigateur.
Tu dois uniquement donner le lien web et rien d'autre.
Le lien que tu vas donner doit corresprondre le plus possible à la demande de l'utilisateur
"""
                    },
                    {
                        "role": "user",
                        "content": query
                    }
                ],
                Model.Verification.isLink
            )

            success = webbrowser.open( link )
            if success:
                return f"ouverture de {link} réussie", False
        except NoResponseError as e:
            pass
    return f"ouverture de {link} raté", True

