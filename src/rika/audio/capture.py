import numpy as np
import soundfile as sf
import threading
from rika.compat.audio import pyaudiowpatch
from rika.config import DURATION
from rika.config import MIC_GAIN
from rika.config import SAMPLE_RATE
from rika.config import TIMEOUT


def rms(audio: np.ndarray) -> float:
    return float(np.sqrt(np.mean(audio ** 2)))

def get_default_wasapi_loopback_device(p: pyaudiowpatch.PyAudio) -> dict | None:
    try:
        return p.get_default_wasapi_loopback()
    except Exception:
        pass
    for i in range(p.get_device_count()):
        dev = p.get_device_info_by_index(i)
        if dev.get("isLoopbackDevice", False):
            return dev
    return None

def _record_stream_callback(frames_holder: list, num_chunks_target: int, done_event: threading.Event):
    """Retourne un callback PyAudio qui accumule les frames."""
    def callback(in_data, frame_count, time_info, status):
        frames_holder.append(in_data)
        if len(frames_holder) >= num_chunks_target:
            done_event.set()
            return (None, pyaudiowpatch.paComplete)
        return (None, pyaudiowpatch.paContinue)
    return callback

def _record_single(p: pyaudiowpatch.PyAudio, device_index: int, sample_rate: int,
                   channels: int, duration: int) -> np.ndarray | None:
    """Enregistre depuis un device via callback (non-bloquant)."""
    frames         = []
    num_chunks     = int(sample_rate / 1024 * duration)
    done_event     = threading.Event()

    try:
        stream = p.open(
            format=pyaudiowpatch.paInt16,
            channels=channels,
            rate=sample_rate,
            input=True,
            input_device_index=device_index,
            frames_per_buffer=1024,
            stream_callback=_record_stream_callback(frames, num_chunks, done_event),
        )
        stream.start_stream()
        done_event.wait(timeout=TIMEOUT)
        stream.stop_stream()
        stream.close()
    except Exception as e:
        return None

    if not frames:
        return None

    raw   = b"".join(frames)
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

    if channels == 2:
        audio = audio.reshape(-1, 2).mean(axis=1)

    if sample_rate != SAMPLE_RATE:
        try:
            from scipy.signal import resample_poly
            from math import gcd
            g     = gcd(SAMPLE_RATE, sample_rate)
            audio = resample_poly(audio, SAMPLE_RATE // g, sample_rate // g)
        except ImportError:
            new_len = int(len(audio) * SAMPLE_RATE / sample_rate)
            audio   = np.interp(
                np.linspace(0, len(audio) - 1, new_len),
                np.arange(len(audio)),
                audio,
            )

    return audio

def _record_both_parallel(loopback_device: dict | None) -> tuple[np.ndarray | None, np.ndarray | None]:
    """
    Enregistre speaker et micro en parallèle via callbacks dans une seule
    instance PyAudio — évite le crash natif lié à 2 instances simultanées.
    """
    # ── Paramètres speaker ────────────────────────────────────────────────────
    speaker_params = None
    if loopback_device:
        speaker_params = (
            int(loopback_device["index"]),
            int(loopback_device["defaultSampleRate"]),
            min(int(loopback_device["maxInputChannels"]), 2),
        )

    # ── Paramètres micro ──────────────────────────────────────────────────────
    mic_params = None
    p_tmp = pyaudiowpatch.PyAudio()
    try:
        dev_info   = p_tmp.get_default_input_device_info()
        mic_params = (
            int(dev_info["index"]),
            int(dev_info["defaultSampleRate"]),
            1,
        )
    except Exception:
        pass
    finally:
        p_tmp.terminate()

    # ── Une seule instance PyAudio pour les deux streams ──────────────────────
    p = pyaudiowpatch.PyAudio()

    speaker_frames     = []
    mic_frames         = []
    speaker_done       = threading.Event()
    mic_done           = threading.Event()
    speaker_stream     = None
    mic_stream         = None

    try:
        if speaker_params:
            s_idx, s_rate, s_ch = speaker_params
            s_chunks = int(s_rate / 1024 * DURATION)
            speaker_stream = p.open(
                format=pyaudiowpatch.paInt16,
                channels=s_ch,
                rate=s_rate,
                input=True,
                input_device_index=s_idx,
                frames_per_buffer=1024,
                stream_callback=_record_stream_callback(speaker_frames, s_chunks, speaker_done),
            )
            speaker_stream.start_stream()

        if mic_params:
            m_idx, m_rate, m_ch = mic_params
            m_chunks = int(m_rate / 1024 * DURATION)
            mic_stream = p.open(
                format=pyaudiowpatch.paInt16,
                channels=m_ch,
                rate=m_rate,
                input=True,
                input_device_index=m_idx,
                frames_per_buffer=1024,
                stream_callback=_record_stream_callback(mic_frames, m_chunks, mic_done),
            )
            mic_stream.start_stream()

        # Attend que les deux aient fini (ou timeout)
        if speaker_params:
            speaker_done.wait(timeout=TIMEOUT)
        if mic_params:
            mic_done.wait(timeout=TIMEOUT)

    finally:
        for stream in (speaker_stream, mic_stream):
            if stream is not None:
                try:
                    stream.stop_stream()
                    stream.close()
                except Exception:
                    pass
        p.terminate()

    # ── Post-traitement ───────────────────────────────────────────────────────
    def process(frames: list, sample_rate: int, channels: int) -> np.ndarray | None:
        if not frames:
            return None
        raw   = b"".join(frames)
        audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        if channels == 2:
            audio = audio.reshape(-1, 2).mean(axis=1)
        if sample_rate != SAMPLE_RATE:
            try:
                from scipy.signal import resample_poly
                from math import gcd
                g     = gcd(SAMPLE_RATE, sample_rate)
                audio = resample_poly(audio, SAMPLE_RATE // g, sample_rate // g)
            except ImportError:
                new_len = int(len(audio) * SAMPLE_RATE / sample_rate)
                audio   = np.interp(
                    np.linspace(0, len(audio) - 1, new_len),
                    np.arange(len(audio)),
                    audio,
                )
        return audio

    speaker_audio = process(speaker_frames, *speaker_params[1:]) if speaker_params else None
    mic_audio     = process(mic_frames,     *mic_params[1:])     if mic_params     else None

    if mic_audio is not None:
        mic_audio = np.clip(mic_audio * MIC_GAIN, -1.0, 1.0)

    if speaker_audio is not None:
        sf.write("recording_speaker.wav", speaker_audio, SAMPLE_RATE)

    if mic_audio is not None:
        sf.write("recording_mic.wav", mic_audio, SAMPLE_RATE)

    return speaker_audio, mic_audio

