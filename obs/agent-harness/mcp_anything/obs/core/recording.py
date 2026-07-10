"""OBS recording operations."""
import time
from typing import Optional

RECORDING_FORMATS = ["mkv", "mp4", "flv", "ts", "mov", "avi"]


def start_recording(state: dict, output_path: Optional[str] = None) -> dict:
    if state.get("recording", {}).get("active"):
        raise RuntimeError("Recording already in progress")
    state["recording"] = {
        "active": True,
        "paused": False,
        "started_at": time.time(),
        "output_path": output_path or "/tmp/recording.mkv",
        "format": "mkv",
    }
    return state["recording"]


def stop_recording(state: dict) -> dict:
    rec = state.get("recording", {})
    if not rec.get("active"):
        raise RuntimeError("No active recording")
    rec["active"] = False
    rec["stopped_at"] = time.time()
    rec["duration"] = rec["stopped_at"] - rec.get("started_at", 0)
    return rec


def pause_recording(state: dict) -> dict:
    rec = state.get("recording", {})
    if not rec.get("active"):
        raise RuntimeError("No active recording")
    rec["paused"] = True
    return rec


def resume_recording(state: dict) -> dict:
    rec = state.get("recording", {})
    if not rec.get("active"):
        raise RuntimeError("No active recording")
    rec["paused"] = False
    return rec


def get_recording_status(state: dict) -> dict:
    rec = state.get("recording", {})
    if not rec:
        return {"active": False, "paused": False}
    result = dict(rec)
    if rec.get("active") and rec.get("started_at"):
        result["elapsed"] = time.time() - rec["started_at"]
    return result


def set_recording_output(state: dict, output_path: str, fmt: str = "mkv") -> dict:
    if fmt not in RECORDING_FORMATS:
        raise ValueError(f"Unknown format: {fmt}. Valid: {RECORDING_FORMATS}")
    state.setdefault("recording", {})["output_path"] = output_path
    state["recording"]["format"] = fmt
    return {"output_path": output_path, "format": fmt}
