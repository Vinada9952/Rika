import json
import threading
from rika import state
from rika.audio.sound import Sound
from rika.config import CONFIRMATION_SOUND
from rika.config import DEFAULT_VOLUME
from rika.config import EMAIL
from rika.config import EMAIL_PASSWORD
from rika.config import PASSWORD
from rika.config import USERNAME
from rika.config import USER_EMAIL
from rika.errors import NoResponseError
from rika.logs import log
from rika.model import Model
from rika.notifications import sendNotification
from rika.responses import getUserInput
from rika.responses import treatResponse
from rika.state import conversation_mutex
from rika.threads import ThreadWithReturnValue
from rika.tools.apps import openApp
from rika.tools.charts import createChart
from rika.tools.easter_eggs import april_fools_rickroll
from rika.tools.email_tools import getEmail
from rika.tools.email_tools import sendEmail
from rika.tools.files import getFileContent
from rika.tools.files import getFileList
from rika.tools.files import modifyFileContent
from rika.tools.files import saveFile
from rika.tools.location import getLocalisation
from rika.tools.music_control import changeMusicTrack
from rika.tools.music_control import playMusic
from rika.tools.music_control import setMusicState
from rika.tools.music_recognition import recognizeMusic
from rika.tools.protocols import doProtocol
from rika.tools.sleep import sleepSystem
from rika.tools.time_tools import getChrono
from rika.tools.time_tools import getRemainingTimerTime
from rika.tools.time_tools import getTime
from rika.tools.time_tools import startChrono
from rika.tools.time_tools import startTimer
from rika.tools.vision import analyseImage
from rika.tools.weather import getWeather
from rika.tools.web import openLink
from rika.tools.web import webSearch
from rika.tools.widget import createWidget


# =====================
# MAIN LOOP
# =====================
def chat():

    incognito = False
    private_history = []
    
    april_fools_rickroll()
    if state.AUDIO:
        Sound.playFile( CONFIRMATION_SOUND, False )
    # print( "called" )

    # conversation.append(
    #     {
    #         "role": "system",
    #         "content": f"{moment()}"
    #     }
    # )

    while True:
        # print( f"{incognito=}" )
        # print( "getting emails" )

        if state.WIFI:
            agent_email_thread = ThreadWithReturnValue( target=getEmail, args=( EMAIL, EMAIL_PASSWORD ), name="read emails" )
            agent_email_thread.start()

            user_email_thread = ThreadWithReturnValue( target=getEmail, args=( USER_EMAIL, PASSWORD ), name="read user emails" )
            user_email_thread.start()
        
        # print( "asking user" )
        state.treating_response.join()
        # sendNotification( "Attente de votre message", "Rika attend votre message, vous pouvez maintenant parler" )
        if not state.fast_called:
            if state.AUDIO:
                print( "Talk..." )
            else:
                print( "Write..." )
        Sound.waitForSoundTofinish()
        if state.fast_called:
            user_input = state.prompt
        else:
            user_input = getUserInput()
        # WIFI = hasWifiAccess()
        if state.WIFI:
            emails = agent_email_thread.join()
            user_emails = user_email_thread.join()
            for email in emails:
                if not incognito:
                    # print( "adding to regular conversation" )
                    with conversation_mutex:
                        state.conversation.append(
                            {
                                "role": "user",
                                "content": "Email reçu sur l'adresse de l'agent :\n\n" + json.dumps( email, indent=4 ),
                                "name": "getEmail tool"
                            }
                        )
                else:
                    # print( "adding to private conversation" )
                    private_history.append(
                        {
                            "role": "user",
                            "content": "Email reçu sur l'adresse de l'agent :\n\n" + json.dumps( email, indent=4 ),
                            "name": "getEmail tool"
                        }
                    )
            for email in user_emails:
                if not incognito:
                    # print( "adding to regular conversation" )
                    with conversation_mutex:
                        state.conversation.append(
                            {
                                "role": "user",
                                "content": "Email reçu sur l'adresse de l'utilisateur :\n\n" + json.dumps( email, indent=4 ),
                                "name": "getEmail tool"
                            }
                        )
                else:
                    # print( "adding to private conversation" )
                    private_history.append(
                        {
                            "role": "user",
                            "content": "Email reçu sur l'adresse de l'utilisateur :\n\n" + json.dumps( email, indent=4 ),
                            "name": "getEmail tool"
                        }
                    )

        if type( user_input ) == str:

            # print( f"{type( conversation )=}" )
            # print( f"{conversation=}" )
            if not incognito:
                # print( "adding to regular conversation", not incognito )
                with conversation_mutex:
                    state.conversation.append(
                        {
                            "role": "user",
                            "content": user_input,
                            "name": USERNAME
                        }
                    )
            else:
                # print( "adding to private conversation", incognito )
                private_history.append(
                    {
                        "role": "user",
                        "content": user_input,
                        "name": USERNAME
                    }
                )

            response = None
            # while True:
            print( "ask model for chatting (1)" )

            with conversation_mutex:
                tmp = state.conversation.copy()
            if incognito:
                print( "using private conversation" )
                tmp.extend( private_history )
            try:
                # response = Model.askModel( MAIN_MODEL, tmp, "high", MAX_RETRIES, Model.Verification.isJson )
                response = Model.askModel( tmp, Model.Verification.isJson )
            except NoResponseError as e:
                response = json.dumps(
                    {
                        "message": str( e ),
                        "tools": []
                    }
                )

            content = json.loads( response )
            
            try:
                _ = content["tools"]
            except KeyError:
                content["tools"] = []

            state.treating_response = threading.Thread( target=treatResponse, args=( content["message"], ), name="process model response" )
            state.treating_response.start()

            if not incognito:
                # print( "adding to regular conversation" )
                with conversation_mutex:
                    state.conversation.append(
                        {
                            "role": "assistant",
                            "content": response
                        }
                    )
            else:
                # print( "adding to private conversation" )
                private_history.append(
                    {
                        "role": "assistant",
                        "content": response
                    }
                )
            
            if state.fast_called and content["tools"] == []:
                state.treating_response.join()
                Sound.waitForSoundTofinish()
                log( "Use sleepSystem", "call 1", "info" )
                sleepSystem( True, state.AUDIO )
            # treated_text = treadTextResponse( content["message"] )
            
            # print( f"{ASSISTANT_NAME} >", treated_text )
            # GUI.setTextToDisplay( treated_text )
            # if AUDIO:
            #     treatAudioResponse( content["message"] )
            
            not_understand = False
            do_response = False
            responses = []
            try:
                while len( content["tools"] ) != 0:
                    responses = []
                    for tool in content["tools"]:
                        params = tool["params"]
                        print( f"Using {tool["name"]} tool\n\n" )
                        log( "Using tool", tool, "info" )
                        if tool["name"] == "analyseOldImage":
                            result, do_response = analyseImage( params["source"], params["prompt"], False )
                        elif tool["name"] == "analyseNewImage":
                            result, do_response = analyseImage( params["source"], params["prompt"], True )
                        elif tool["name"] == "sendEmail":
                            if state.WIFI:
                                result, do_response = sendEmail( params["receiver"], params["subject"], params["content"] )
                            else:
                                result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                        elif tool["name"] == "openLink":
                            if state.WIFI:
                                try:
                                    query = params["query"]
                                    result, do_response = openLink( query, False )
                                except KeyError:
                                    query = params["link"]
                                    result, do_response = openLink( query, True )
                            else:
                                result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                        elif tool["name"] == "getLocalisation":
                            if state.WIFI:
                                result, do_response = getLocalisation()
                            else:
                                result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                        elif tool["name"] == "getWeather":
                            if state.WIFI:
                                result, do_response = getWeather()
                            else:
                                result, do_response =f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                        elif tool["name"] == "getTime":
                            result, do_response = getTime()
                        elif tool["name"] == "createChart":
                            if state.fast_called:
                                result, do_response = "Erreur lors de la création du diagramme, veuillez aller en conversation longue pour l'affichage du diagramme", True
                            else:
                                result, do_response = createChart( params["type"], params["title"], params["data"], params["x-axis-title"], params["y-axis-title"] )
                        elif tool["name"] == "createWidget":
                            if state.WIFI:
                                result, do_response = createWidget( params["description"] )
                            else:
                                result, do_response =f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                        elif tool["name"] == "startChrono":
                            result, do_response = startChrono()
                        elif tool["name"] == "stopChrono":
                            result, do_response = getChrono()
                        elif tool["name"] == "startTimer":
                            result, do_response = startTimer( params["message"], params["duration"] )
                        elif tool["name"] == "getRemainingTime":
                            result, do_response = getRemainingTimerTime()
                        elif tool["name"] == "openApp":
                            result, do_response = openApp( params["app"] )
                        elif tool["name"] == "doProtocol":
                            result, do_response = doProtocol( params["protocol"] )
                        elif tool["name"] == "playMusic":
                            if state.WIFI:
                                # print( "ceci sera affiché" )
                                # print( params )
                                try:
                                    _ = params["volume"]
                                except KeyError:
                                    params["volume"] = DEFAULT_VOLUME
                                result, do_response = playMusic( params["search"], params["type"], params["device"], params["volume"] )
                            else:
                                result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                        elif tool["name"] == "recognizeMusic":
                            if state.WIFI:
                                result, do_response = recognizeMusic()
                            else:
                                result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                        elif tool["name"] == "setMusicState":
                            if state.WIFI:
                                result, do_response = setMusicState( params["state"] )
                            else:
                                result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                        elif tool["name"] == "changeMusicTrack":
                            if state.WIFI:
                                result, do_response = changeMusicTrack( params["target"] )
                            else:
                                result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                        elif tool["name"] == "saveFile":
                            result, do_response = saveFile( params["name"], params["content"] )
                        elif tool["name"] == "getFileList":
                            result, do_response = getFileList()
                        elif tool["name"] == "getFileContent":
                            result, do_response = getFileContent( params["name"] )
                        elif tool["name"] == "modifyFileContent":
                            result, do_response = modifyFileContent( params["name"], params["content"] )
                        elif tool["name"] == "webSearch":
                            if state.WIFI:
                                result, do_response = webSearch( params["query"] )
                            else:
                                result, do_response = f"Aucune connexion internet, impossible d'accéder à l'outil {tool["name"]}", True
                        elif tool["name"] == "setIncognito":
                            incognito = params["value"]
                            if incognito:
                                result = "Le mode incognito est activé"
                                sendNotification( "Mode incognito : " + str( result ) )
                            else:
                                with conversation_mutex:
                                    state.conversation.append(
                                        {
                                            "role": "system",
                                            "content": "... Conversation masquée ..."
                                        }
                                    )
                                result = "Le mode incognito est désactivé"
                                sendNotification( "Mode incognito : " + str( result ) )
                                private_history = []
                            do_response = False
                        elif tool["name"] == "getIncognito":
                            if incognito:
                                result = "Le mode incognito est activé"
                            else:
                                result = "Le mode incognito est désactivé"
                            do_response = True
                        elif tool["name"] == "notUnderstand":
                            if not state.fast_called:
                                not_understand = True
                                break
                            else:
                                state.treating_response.join()
                                Sound.waitForSoundTofinish()
                                log( "Use sleepSystem", "call 2", "info" )
                                sleepSystem( True, state.AUDIO )
                        elif tool["name"] == "sleepSystem":
                            state.treating_response.join()
                            Sound.waitForSoundTofinish()
                            log( "Use sleepSystem", "call 3", "info" )
                            sleepSystem( True, state.AUDIO )
                        else:
                            result = f"No tool found for {tool["name"]}"
                        print( "tool use finished" )
                        
                        if not not_understand:
                            if type( result ) == str:
                                to_append = {
                                    "role": "user",
                                    "content": result,
                                    "name": f"{tool["name"]} tool"
                                }
                            elif type( result ) == dict:
                                to_append = {
                                    "role": "user",
                                    "content": json.dumps( result ),
                                    "name": f"{tool["name"]} tool"
                                }
                            else:
                                to_append = {
                                    "role": "user",
                                    "content": str( result ),
                                    "name": f"{tool["name"]} tool"
                                }
                            if not incognito:
                                # print( "adding to regular conversation" )
                                with conversation_mutex:
                                    state.conversation.append( to_append )
                            else:
                                # print( "adding to private conversation" )
                                private_history.append( to_append )
                        # print( f"{do_response=}, {responses=}" )
                        responses.append( do_response )
                    

                    for response in responses:
                        if response:
                            do_response = True
                            break
                    
                    if state.fast_called and not do_response:
                        state.treating_response.join()
                        Sound.waitForSoundTofinish()
                        log( "Use sleepSystem", "call 4", "info" )
                        sleepSystem( True, state.AUDIO )
                    # print( f"{do_response=}" )
                    if not_understand:
                        content["tools"] = []
                        break
                    if do_response:
                        state.treating_response.join()
                        
                        print( "ask model for chatting (2)" )
                        with conversation_mutex:
                            tmp = state.conversation.copy()
                        if incognito:
                            print( "using private conversation" )
                            tmp.extend( private_history )
                        try:
                            # response = Model.askModel( MAIN_MODEL, tmp, "high", MAX_RETRIES, Model.Verification.isJson )
                            response = Model.askModel( tmp, Model.Verification.isJson )
                        except NoResponseError as e:
                            response = json.dumps(
                                {
                                    "message": str( e ),
                                    "tools": []
                                }
                            )
                        content = json.loads( response )
                        try:
                            _ = content["tools"]
                        except KeyError:
                            content["tools"] = []
                        state.treating_response = threading.Thread( target=treatResponse, args=( content["message"], ), name="process model response" )
                        state.treating_response.start()
                        print( "append to convesation" )
                        if not incognito:
                            # print( "adding to regular conversation" )
                            with conversation_mutex:
                                state.conversation.append(
                                    {
                                        "role": "assistant",
                                        "content": response
                                    }
                                )
                        else:
                            # print( "adding to private conversation" )
                            private_history.append(
                                {
                                    "role": "assistant",
                                    "content": response
                                }
                            )
                        
                        if state.fast_called and content["tools"] == []:
                            state.treating_response.join()
                            Sound.waitForSoundTofinish()
                            log( "Use sleepSystem", "call 5", "info" )
                            sleepSystem( True, state.AUDIO )
                            
                        # treated_text = treadTextResponse( content["message"] )
                        # GUI.setTextToDisplay( treated_text )
                        # print( f"{ASSISTANT_NAME} >", treated_text )
                        # if AUDIO:
                        #     treatAudioResponse( content["message"] )
                    else:
                        break
            except KeyError:
                pass

