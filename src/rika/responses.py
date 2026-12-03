from json import JSONDecodeError
import json
import os
import random
import re
import time
from rika import state
from rika.audio.sound import Sound
from rika.config import ASSISTANT_NAME
from rika.config import MAX_RETRIES
from rika.config import VOICE
from rika.config import file_extensions
from rika.errors import NoResponseError
from rika.ui.bridge import GUI
from rika.model import Model


def removeEmojis( text ):
    emoji_pattern = re.compile(
        '['
        "\U0001F600-\U0001F64F"
        "\U0001F300-\U0001F5FF"
        "\U0001F680-\U0001F6FF"
        "\U0001F1E0-\U0001F1FF"
        "\U00002700-\U000027BF"
        "\U0001F900-\U0001F9FF"
        "\U00002600-\U000026FF"
        "\U00002B50-\U00002B55"
        "]+",
        flags=re.UNICODE
    )
    return emoji_pattern.sub( r'', text )

# def splitForSpeach( text ):
#     """
#     Split une string selon '.', ',' et '`'
#     Retourne une liste de dict :
#     [{"word": mot, "lang": lang}, ...]

#     La langue est 'fr' par défaut.
#     Chaque fois que le séparateur est '`', la langue toggle entre 'fr' et 'en'.
#     """

#     separators = {'.', ',', '`'}
#     result = []

#     current_word = ""
#     current_lang = "fr"

#     for char in text:
#         if char in separators:
#             # Si on a un mot en cours, on l'ajoute
#             if current_word.strip():
#                 result.append( {
#                     "word": current_word.strip(),
#                     "lang": current_lang
#                 } )
#                 current_word = ""

#             # Si le séparateur est ` → toggle langue
#             if char == "`":
#                 current_lang = "en" if current_lang == "fr" else "fr"
#         else:
#             current_word += char

#     # Ajouter le dernier mot si présent
#     if current_word.strip():
#         result.append( {
#             "word": current_word.strip(),
#             "lang": current_lang
#         } )

#     return result

def summarized( response: str ):
    if len( response.split( ' ' ) ) < 50:
        return response
    print( "ask model for summary" )
    for i in range( MAX_RETRIES ):
        try:
#             summary = Model.askModel(
#                 SIMPLE_MODEL,
#                 [
#                     {
#                         "role": "system",
#                         "content": """
# Ressort moi uniquement du Json avec ce format exact, sans rien d'autre :
# {
#     "message": "résumé du texte à dire à l'utilisateur, en français, concis. Garde le contenu général pour le raccourcir",
# }
# Ne met pas de caractères de mise en forme dans le message, comme des astérisques, des accents, ou des emojis.
# Juste du texte brut, sans retour à la ligne.
# Ne coupe pas les phrases au milieu, garde les phrases entières.
# Raccourcis le message d'origine sans omettre d'informations importantes.
# Le résultat doit OBLIGATOIREMENT avoir moins de 50 mots
# Garde le plus d'informations importantes possible en respectant la limite de mots
#         """,
#                         "name": "instructions"
#                     },
#                     {
#                         "role": "user",
#                         "content": response
#                     }
#                 ],
#                 "none",
#                 MAX_RETRIES,
#                 Model.Verification.isJson
#             )
            summary = Model.askModel(
                [
                    {
                        "role": "system",
                        "content": """
Ressort moi uniquement du Json avec ce format exact, sans rien d'autre :
{
    "message": "résumé du texte à dire à l'utilisateur, en français, concis. Garde le contenu général pour le raccourcir",
}
Ne met pas de caractères de mise en forme dans le message, comme des astérisques, des accents, ou des emojis.
Juste du texte brut, sans retour à la ligne.
Ne coupe pas les phrases au milieu, garde les phrases entières.
Raccourcis le message d'origine sans omettre d'informations importantes.
Le résultat doit OBLIGATOIREMENT avoir moins de 50 mots
Garde le plus d'informations importantes possible en respectant la limite de mots
        """,
                        "name": "instructions"
                    },
                    {
                        "role": "user",
                        "content": response
                    }
                ],
                Model.Verification.isJson
            )
        except NoResponseError as e:
            return response

    try:
        return json.loads( summary )["message"]
    except JSONDecodeError:
        return summary

def treatTextResponse( response: str ):
    return response.replace( "**", '' ).replace( "‑", "-" )

def treatAudioResponse( response ):

    # print( f"{AUDIO=}" )
    # print( "treatAudioResponse", response )

    say_response = response
    say_response = say_response.replace( '*', '' )
    say_response = removeEmojis( say_response )
    say_response = say_response.replace( '\n', '.' )


    say_response = say_response.split( "```" )
    code = 0
    for i in range( len( say_response ) ):
        if i % 2 == 1:
            extracted_code = say_response[i]

            extracted_code = extracted_code.split( "\n" )
            del extracted_code[0]
            extracted_code = "\n".join( extracted_code )

            planguage = extracted_code.split( '\n' )[0].replace( "```", '' )
            try:
                while os.path.exists( "./code/code-" + planguage + '-' + str( code ) + '.' + file_extensions[planguage.lower()] ):
                    code = random.randint( 1000, 9999 )
            except KeyError:
                while os.path.exists( "./code/code-" + planguage + '-' + str( code ) + ".txt" ):
                    code = random.randint( 1000, 9999 )

            say_response[i] = "extrait de code " + planguage + " numéro " + str( code ) + ", enregistré sur le pc"

    say_response = ' '.join( say_response )
    
    # for i in range( len( prononciation ) ):
    #     while say_response.find( list( prononciation.keys() )[i] ) != -1:
    #         say_response = say_response.replace( list( prononciation.keys() )[i], prononciation[list( prononciation.keys() )[i]] )
    
    # say_response = say_response.split( '`' )
    say_response = say_response.replace( '`', '' )

    Sound.waitForSoundTofinish()
    Sound.generateVoice( say_response, VOICE )
    Sound.playVoice()

def getUserInput():
    # print( "getting input" )
    user_input = ''
    if state.AUDIO:
        Sound.waitForSoundTofinish()
        # user_input = Sound.listen()
        user_input = Sound.listenSRWhisper()
        # print( user_input )
    else:
        # user_input = input( "YOU > " )
        while True:
            # print( GUI.getTextInputState() )
            if GUI.getTextInputState() == "hidden":
                break
            time.sleep( 1 )
        GUI.textInput( True )
        while True:
            time.sleep( 1 )
            user_input = GUI.getInput()
            if user_input:
                GUI.textInput( False )
                break
    print( f"YOU > {user_input}" )
    return user_input

def treatResponse( response: str ):
    if len( response ) != 0:
        treated_text = treatTextResponse( response )
        GUI.setTextToDisplay( treated_text )
        if state.AUDIO:
            treatAudioResponse( response )
        print( f"{ASSISTANT_NAME} >", treated_text )
    else:
        GUI.setTextToDisplay( response )

