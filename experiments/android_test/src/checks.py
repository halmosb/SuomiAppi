"""The checks themselves, without any user interface."""

import array
import io
import shutil
import sqlite3
import tarfile
import wave
from pathlib import Path

import certifi
import httpx
import sherpa_onnx
import urllib3
from dulwich import porcelain

VOICE = "vits-piper-fi_FI-harri-medium-int8"
VOICE_URL = (
    "https://github.com/k2-fsa/sherpa-onnx/releases/download/"
    f"tts-models/{VOICE}.tar.bz2"
)


def count_start(folder: Path) -> int:
    """Store one more start in SQLite and return how many there have been."""
    connection = sqlite3.connect(folder / "test.db")
    try:
        with connection:
            connection.execute("CREATE TABLE IF NOT EXISTS starts (time TEXT)")
            connection.execute("INSERT INTO starts VALUES (datetime('now'))")
        return int(connection.execute("SELECT count(*) FROM starts").fetchone()[0])
    finally:
        connection.close()


def download_voice(folder: Path) -> None:
    """Download and unpack the Finnish voice, unless it is already there."""
    if (folder / VOICE).exists():
        return
    archive = folder / "voice.tar.bz2"
    unpacked = folder / "unpacked"
    shutil.rmtree(unpacked, ignore_errors=True)
    try:
        with (
            httpx.stream("GET", VOICE_URL, follow_redirects=True, timeout=60) as reply,
            archive.open("wb") as file,
        ):
            reply.raise_for_status()
            for chunk in reply.iter_bytes():
                file.write(chunk)
        with tarfile.open(archive) as tar:
            tar.extractall(unpacked, filter="data")
        # Moved last, so that a stopped download is not taken for a finished one
        (unpacked / VOICE).rename(folder / VOICE)
    finally:
        archive.unlink(missing_ok=True)
        shutil.rmtree(unpacked, ignore_errors=True)


def speak(folder: Path, text: str) -> bytes:
    """Turn a text into WAV audio, without internet."""
    voice = folder / VOICE
    if not voice.exists():
        raise FileNotFoundError("Download the voice first")
    config = sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                model=str(next(voice.glob("*.onnx"))),
                tokens=str(voice / "tokens.txt"),
                data_dir=str(voice / "espeak-ng-data"),
            ),
            num_threads=2,
        )
    )
    audio = sherpa_onnx.OfflineTts(config).generate(text)
    samples = array.array(
        "h", (int(max(-1.0, min(1.0, s)) * 32767) for s in audio.samples)
    )
    output = io.BytesIO()
    with wave.open(output, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(audio.sample_rate)
        wav.writeframes(samples.tobytes())
    return output.getvalue()


def download_wordlists(folder: Path, url: str, token: str) -> list[str]:
    """Clone a git repository over HTTPS and return the names of its CSV files."""
    target = folder / "repository"
    shutil.rmtree(target, ignore_errors=True)
    login = {"username": "x-access-token", "password": token} if token else {}
    repository = porcelain.clone(
        url,
        target,
        depth=1,
        errstream=io.BytesIO(),
        pool_manager=urllib3.PoolManager(ca_certs=certifi.where()),
        **login,
    )
    repository.close()
    return sorted(str(p.relative_to(target)) for p in target.rglob("*.csv"))
