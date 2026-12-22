"""How long local transcriptions take on this PC, to estimate the next ones.
The state keeps the last ones of each model and device:
{"medium/cpu": [[audio seconds, transcribing, identifying speakers or None], ...]}."""
from statistics import median

from . import config

KEEP = 10
MIN_AUDIO = 60   # shorter audio is mostly model loading


def key(model, gpu):
    return f"{model}/{'gpu' if gpu else 'cpu'}"


def record(model, gpu, duration, transcribing, identifying=None):
    if not duration or duration < MIN_AUDIO or transcribing <= 0:
        return

    def add(state):
        runs = state.setdefault("timings", {}).setdefault(key(model, gpu), [])
        runs.append([round(duration), round(transcribing, 1), None if identifying is None else round(identifying, 1)])
        del runs[:-KEEP]

    config.update_state(add)


def _diarized(model, gpu):
    runs = config.load_state().get("timings", {}).get(key(model, gpu), [])
    return [run for run in runs if run[2] is not None]


def process_factor(model, gpu):
    """Total time / audio duration, or None with nothing measured yet."""
    runs = _diarized(model, gpu)
    return median((t + d) / dur for dur, t, d in runs) if runs else None


def diarization_ratio(model, gpu):
    """Speaker identification time / transcription time, or None."""
    runs = _diarized(model, gpu)
    return median(d / t for _dur, t, d in runs) if runs else None
