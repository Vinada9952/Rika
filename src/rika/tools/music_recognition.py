from shazamio import Shazam
import asyncio
import numpy as np
import os
import soundfile as sf
import tempfile
from rika import state
from rika.audio.capture import _record_both_parallel
from rika.audio.capture import get_default_wasapi_loopback_device
from rika.audio.capture import rms
from rika.compat.audio import pyaudiowpatch
from rika.config import MIC_SILENCE_THRESH
from rika.config import SAMPLE_RATE
from rika.config import SPEAKER_SILENCE_THRESH


async def identify(audio: np.ndarray, label: str = "") -> dict | None:
    shazam    = Shazam()
    sf.write(f"debug_{label}.wav", audio, SAMPLE_RATE)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_path = tmp.name
    try:
        sf.write(tmp_path, audio, SAMPLE_RATE)
        result = await shazam.recognize(tmp_path)
    finally:
        os.unlink(tmp_path)

    if result and result.get("matches"):
        return result
    return None

def extract_track_info(result: dict) -> dict:
    track    = result.get("track", {})
    name     = track.get("title",    "Inconnu")
    artist   = track.get("subtitle", "Inconnu")
    sections = track.get("sections", [])

    album = "Inconnu"
    for section in sections:
        for meta in section.get("metadata", []):
            if meta.get("title", "").lower() == "album":
                album = meta.get("text", "Inconnu")

    genre       = track.get("genres", {}).get("primary", "Inconnu")
    publication = "Inconnu"
    for section in sections:
        for meta in section.get("metadata", []):
            if meta.get("title", "").lower() in ("released", "year", "année", "date de sortie"):
                publication = meta.get("text", "Inconnu")

    return {
        "name":        name,
        "artist":      artist,
        "album":       album,
        "genre":       genre,
        "publication": publication,
    }

async def _recognize_music_async() -> dict:
    p               = pyaudiowpatch.PyAudio()
    loopback_device = get_default_wasapi_loopback_device(p)
    p.terminate()

    speaker_audio, mic_audio = _record_both_parallel(loopback_device)

    async def identify_speaker() -> dict | None:
        if speaker_audio is not None and rms(speaker_audio) > SPEAKER_SILENCE_THRESH:
            result = await identify(speaker_audio, "speaker")
            if result:
                return extract_track_info(result)
        return None

    async def identify_mic() -> dict | None:
        if mic_audio is not None and rms(mic_audio) > MIC_SILENCE_THRESH:
            result = await identify(mic_audio, "micro")
            if result:
                return extract_track_info(result)
        return None

    speaker_info, mic_info = await asyncio.gather(
        identify_speaker(),
        identify_mic(),
    )

    return {
        "speaker":    speaker_info,
        "microphone": mic_info,
    }

def recognizeMusic() -> dict:
    """Point d'entrée public. Retourne un dict avec les infos de la musique détectée."""
    data = asyncio.run(_recognize_music_async())
    spotify_data = state.spotify.nowPlaying()
    speaker_data = data["speaker"]
    microphone_data = data["microphone"]
    to_return =  "Aucune chanson trouvé"
    if microphone_data != None:
        to_return = "Chanson trouvé sur le microphone :\n" + str( microphone_data )
    if speaker_data != None:
        to_return = "Chanson trouvé sur le microphone :\n" + str( speaker_data )
    if spotify_data != None:
        to_return = "Chanson trouvé sur le microphone :\n" + str( spotify_data )
    print( to_return )
    return to_return, True

