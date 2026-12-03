"""Calibration vocale : apprend comment la reconnaissance entend le nom de l'assistant."""
MAX_ATTEMPTS = 60


def listen(language: str = "fr-FR"):
    """Écoute une phrase au micro ; renvoie le texte, -1 (incompris) ou -2 (service indisponible)."""
    import speech_recognition as sr

    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)
        audio_data = recognizer.listen(source=source, phrase_time_limit=10)
    try:
        return str(recognizer.recognize_google(audio_data, language=language))
    except sr.UnknownValueError:
        return -1
    except sr.RequestError:
        return -2


def calibrate_call_names(listener=listen, repetitions: int = 5) -> list:
    """Demande de répéter le nom de l'assistant et renvoie les transcriptions distinctes.

    La calibration s'arrête quand une même transcription est revenue `repetitions` fois,
    ou après MAX_ATTEMPTS essais (micro absent, bruit permanent...).
    """
    call_names: list = []
    repeated = 0
    for _ in range(MAX_ATTEMPTS):
        print("Dites le nom de l'agent dans votre microphone...")
        try:
            heard = listener()
        except Exception as error:  # micro absent ou illisible
            print(f"Micro indisponible : {error}")
            break
        print("patientez...")
        if not isinstance(heard, str):
            continue  # -1 / -2 : rien d'exploitable
        heard = heard.lower()
        if heard not in call_names:
            call_names.append(heard)
        else:
            repeated += 1
        if repeated >= repetitions:
            break
    return call_names
