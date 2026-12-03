import json
from rika import state
from rika.compat.process import spawn_detached
from rika.config import CACHE_PATH
from rika.config import MAX_RETRIES
from rika.errors import NoResponseError
from rika.jsonio import Json
from rika.logs import log
from rika.model import Model
from rika.notifications import sendNotification
from rika.system.apps import getAllApps
from rika.threads import Substitute


# apps settings
def getAllAppsThread():
    global APPLICATIONS
    APPLICATIONS = getAllApps()
    Json.write( APPLICATIONS, f"{CACHE_PATH}applications.json" )
    APPLICATIONS = None
    sendNotification( "Scan des applications installés terminées" )

# =====================
# TOOL: openApp
# =====================
def launchApp( app ):
    log( "Launching app", f"app {json.dumps( app, indent=4 )}", "info" )
    try:
        spawn_detached( [app["path"], *app.get( "args", [] )] )
    except PermissionError:
        log( "Lauching app", f"not enough authorization for app {json.dumps( app, indent=4 )}", "error" )
        return "Permission insuffisante pour lancer cette application", True
    except OSError as e:
        log( "Lauching app", f"cannot start app: {e}", "error" )
        return "Impossible de lancer cette application", True
    return "Application lancé avec succès", False

def searchApp( apps: list, name: str ):
    found = []
    for app in apps:
        for word in name.lower().split( ' ' ):
            if word in app["name"].lower():
                found.append( app )
                break
    return found

def appPath( apps, app: str ):
    print( f"{apps=}" )
    for i in range( MAX_RETRIES ):
        try:
#             path = Model.askModel(
#                 SIMPLE_MODEL,
#                 [
#                     {
#                         "role": "system",
#                         "content": f"""
# Voici une liste d'applications :
# {json.dumps(apps, indent=4, ensure_ascii=False)}
# L'utilisateur va te donner un nom d'application, et tu dois UNIQUEMENT ressortir le nom de l'application.
# Tu dois ressortir UNIQUEMENT le nom, rien d'autre.
# Le nom de l'application doit correspondre à un des noms dans la liste avec la clé "name".
# Les applications n'ont pas tout le temps le même nom, tu dois donc choisir l'application qui correspond le mieux à la demande de l'utilisateur, en te basant sur la liste d'applications que je t'ai donnée.
# Ne ressort RIEN D'AUTRE que le nom, absolument rien d'autre, pas ton raisonnement, par tes doutes, uniquement un nom valide pour l'exécution de l'application demandée par l'utilisateur.
# Si tu hésite entre plusieurs, donne uniquement UN nom entre ceux que tu hésites
#     """
#                     },
#                     {
#                         "role": "user",
#                         "content": app
#                     }
#                 ],
#                 "high",
#                 MAX_RETRIES,
#                 Model.Verification.rawResponse
#             )

            path = Model.askModel(
                [
                    {
                        "role": "system",
                        "content": f"""
Voici une liste d'applications :
{json.dumps(apps, indent=4, ensure_ascii=False)}
L'utilisateur va te donner un nom d'application, et tu dois UNIQUEMENT ressortir le nom de l'application.
Tu dois ressortir UNIQUEMENT le nom, rien d'autre.
Le nom de l'application doit correspondre à un des noms dans la liste avec la clé "name".
Les applications n'ont pas tout le temps le même nom, tu dois donc choisir l'application qui correspond le mieux à la demande de l'utilisateur, en te basant sur la liste d'applications que je t'ai donnée.
Ne ressort RIEN D'AUTRE que le nom, absolument rien d'autre, pas ton raisonnement, par tes doutes, uniquement un nom valide pour l'exécution de l'application demandée par l'utilisateur.
Si tu hésite entre plusieurs, donne uniquement UN nom entre ceux que tu hésites
    """
                    },
                    {
                        "role": "user",
                        "content": app
                    }
                ],
                Model.Verification.rawResponse
            )
            print( f"Found path: {path}" )
            found = False
            for i in range( len( apps ) ):
                if apps[i]["name"] == path:
                    found = True
                    return launchApp( apps[i] )
            if found:
                break
        except NoResponseError as e:
            pass
    return f"Impossible de trouver l'application {app}", True

def openApp( app ):
    global APPLICATIONS
    print( f"searching for {app}..." )
    state.get_all_apps_thread.join()
    state.get_all_apps_thread = Substitute()
    APPLICATIONS = Json.read( f"{CACHE_PATH}applications.json" )
    search = searchApp( APPLICATIONS, app )
    APPLICATIONS = None
    return appPath( search, app ), False

