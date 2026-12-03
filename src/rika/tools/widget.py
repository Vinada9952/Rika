import json
import os
import re
import subprocess
import threading
import time
from rika.compat.process import find_python
from rika.config import CACHE_PATH
from rika.config import DEBUG_PATH
from rika.config import THEME_COLOR
from rika.errors import FunctionEnd
from rika.errors import NoResponseError
from rika.jsonio import Json
from rika.logs import log
from rika.model import Model
from rika.notifications import sendNotification


# Nom de paquet PyPI (avec extras et version facultatifs) : rejette tout ce qui pourrait
# servir à injecter une option pip ou une commande
_PACKAGE_RE = re.compile( r"^[A-Za-z0-9][A-Za-z0-9._-]*(\[[A-Za-z0-9,._-]+\])?((==|>=|<=|~=|!=|<|>)[A-Za-z0-9.*+!_-]+)?$" )
MAX_DEPENDENCIES = 10


def install_dependencies( python: str, dependencies ) -> None:
    """Installe les paquets demandés par le script généré, sans passer par un shell.

    Les noms viennent du modèle de langage : ils sont validés avant d'être passés à pip.
    """
    if not isinstance( dependencies, list ):
        return
    for dependency in dependencies[:MAX_DEPENDENCIES]:
        if not isinstance( dependency, str ) or not _PACKAGE_RE.match( dependency ):
            log( "Widget dependency refused", str( dependency ), "warning" )
            continue
        print( f"Installing : {dependency}" )
        subprocess.run( [python, "-m", "pip", "install", dependency], check=False )


def widget( prompt, script: str = "script.py" ):
    config = f"""
Tu es un expert Python qui génère des widgets graphiques avec PySide6 (Qt 6) pour Windows et Linux (Python 3.12).

## Fenêtre transparente — CRITIQUE

Le widget est une fenêtre sans bordure, avec un fond réellement transparent (canal alpha).
Seuls les éléments UI que tu dessines (barre de titre, boutons, texte) sont visibles.

### Règles absolues :
- QApplication créée une seule fois ; widget principal = QWidget
- self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
- self.setAttribute(Qt.WA_TranslucentBackground)
- Ne jamais peindre ou styler un fond plein sur la fenêtre elle-même : le corps reste transparent
- Les éléments UI utilisent des couleurs opaques (ou semi-transparentes volontairement)
- Aucune API spécifique à un système (pas de win32, pas de tkinter) : le script doit fonctionner sous Windows et Linux

### Déplacement et fermeture :
- Barre de titre en haut ; au clic gauche sur la barre : self.windowHandle().startSystemMove()
- Bouton X : ferme l'application (QApplication.quit())
- Après app.exec(), le script se termine par : raise SystemExit("script closed normally by user")

## Règles du widget

- Couleur thème : RGB{THEME_COLOR}
- Le fond (corps) du widget est transparent (WA_TranslucentBackground)
- Positionné dans un coin supérieur de l'écran (y > 0, x > 0, jamais à 0)
- Interface entièrement en français
- Déplaçable via une barre de titre en haut du widget
- Bouton X sur la barre de titre pour fermer le widget
- Animation d'entrée au lancement
- Widget toujours au premier plan (Qt.WindowStaysOnTopHint)
- Lever raise SystemExit("script closed normally by user") à la fermeture avec le bouton X
- Ajoute le plus d'informations utiles possibles dans le widget, tant qu'elles sont en rapport avec le but du widget

## Qualité du code

- Vérifier l'absence d'erreurs avant de retourner le script
- S'assurer que le déplacement, la fermeture et le z-order (topmost) fonctionnent correctement
- Aucune clé API requise

## Format de sortie — TOUJOURS retourner ce JSON exact, sans balises ```, tel quel :

{"{"}
    "message": "Réponse à l'utilisateur",
    "script": "Le script Python complet",
    "dependencies": ["nom_dep_1", "nom_dep_2"]
{"}"}

Règles du JSON :
- "dependencies" : noms bruts uniquement (ex: "psutil"), pas de commandes pip ; toujours inclure "PySide6-Essentials"
- Pas de markdown autour du JSON, pas de ```, retourner le JSON brut directement
"""

    sub_conversation = [
        {
            "role": "system",
            "content": config
        }
    ]

    # prompt = """
    # Le niveau de la batterie et les performances de l'ordi
    # """

    sub_conversation.append(
        {
            "role": "user",
            "content": "Fait moi ceci avec un fond transparent :\n" + prompt + "\nAssure toi que le widget soit interactif pour répondre aux demandes des configurations"
        }
    )
    python = find_python()
    if python is None:
        log( "Widget unavailable", "aucun interpréteur Python trouvé pour exécuter le widget", "error" )
        return
    try:
        while True:
            # raw_response = Model.askModel( CODE_MODEL, sub_conversation, "high", MAX_RETRIES, Model.Verification.isJson )
            raw_response = Model.askModel( sub_conversation, Model.Verification.isJson )
            
            # if raw_response == "":
            #     print( "ai finished task, exiting..." )
            #     raise FunctionEnd( "End of function" )
            log( "Widget creation", f"model raw response : {raw_response}", "info" )
            try:
                response = json.loads( raw_response )
                try:
                    if response["script-finished"]:
                        raise FunctionEnd( "End of function" )
                except KeyError:
                    pass


                # print( json.dumps( response, indent=4 ) )
                log( "Widget creation", {"message": "model formatted response", "response": response}, "info" )

                sub_conversation.append(
                    {
                        "role": "assistant",
                        "content": raw_response
                    }
                )
                # print( response["message"] )
                with open( script, "w", encoding="utf-8" ) as f:
                    f.write( "# -*- coding: utf-8 -*-\n" )
                    f.write( response["script"] )

                # la clé est « dependencies » ; l'ancienne faute « depedencies » reste acceptée
                install_dependencies( python, response.get( "dependencies", response.get( "depedencies", [] ) ) )

                # print( "executing" )
                try:
                    result = subprocess.run( [python, script], capture_output=True, text=True, check=True )
                    # Vérifier aussi s'il y a des erreurs dans stderr même si l'exécution a réussi
                    if result.stderr:
                        prompt = f"Avertissements ou erreurs lors de l'exécution:\n{result.stderr}\nSortie du programme:\n{result.stdout}"
                        if result.stderr.lower().find( "script closed normally by user" ) != -1:
                            raise FunctionEnd( "End of function" )
                        log( "Error for widget execution", {"error": result.stderr, "out": result.stdout}, "warning" )
                        # print( result.stderr )
                    else:
                        raise FunctionEnd( "End of function" )
                except subprocess.CalledProcessError as e:
                    prompt = f"Erreur lors de l'exécution du script (code {e.returncode}):\n{e.stderr}"
                    # print( e.stderr )
                    log( "Error for widget execution", {"error": str( e ), "info": e.stderr}, "warning" )
                    if e.stderr.lower().find( "script closed normally by user" ) != -1:
                        raise FunctionEnd( "End of function" )
                except FunctionEnd:
                    raise  # fin normale : ne pas la traiter comme une erreur du script
                except Exception as e:
                    prompt = f"Erreur lors de l'exécution du script : {e}"
                    log( "Error for widget execution", {"error": str( e )}, "warning" )
                
                sub_conversation.append(
                    {
                        "role": "user",
                        "content": prompt
                    }
                )
                # Json.write( sub_conversation, "a.json" )
                log( "Widget sub_conversation", sub_conversation, "info" )
            except json.JSONDecodeError:
                pass
            except KeyError:
                pass
    except FunctionEnd:
        return
    except KeyboardInterrupt:
        Json.write( sub_conversation, f"{DEBUG_PATH}conversation-debug-widget-{os.path.basename( script )}.json" )
    except NoResponseError as e:
        Json.write( sub_conversation, f"{DEBUG_PATH}conversation-debug-widget-{os.path.basename( script )}.json" )

def createWidget( description ):
    sendNotification( "Widget créé" )
    widget_thread = threading.Thread( target=widget, args=( description, f"{CACHE_PATH}{time.time()}.py" ) )
    widget_thread.start()
    return "Widget affiché avec succès", False

