"""OBS streaming operations."""
import time
from typing import Optional

STREAM_SERVICES = ["twitch", "youtube", "facebook", "twitter", "kick", "custom"]


def configure_stream(state: dict, service: str, server: str = "", key: str = "") -> dict:
    if service not in STREAM_SERVICES:
        raise ValueError(f"Unknown service: {service}. Valid: {STREAM_SERVICES}")
    state["stream_config"] = {
        "service": service,
        "server": server,
        "key": "***" if key else "",
    }
    return {"service": service, "configured": True}


def start_streaming(state: dict) -> dict:
    if not state.get("stream_config"):
        raise RuntimeError("Stream not configured. Call configure_stream first.")
    if state.get("streaming", {}).get("active"):
        raise RuntimeError("Already streaming")
    state["streaming"] = {
        "active": True,
        "started_at": time.time(),
        "bytes_sent": 0,
        "service": state["stream_config"]["service"],
    }
    return state["streaming"]


def stop_streaming(state: dict) -> dict:
    stream = state.get("streaming", {})
    if not stream.get("active"):
        raise RuntimeError("Not streaming")
    stream["active"] = False
    stream["stopped_at"] = time.time()
    stream["duration"] = stream["stopped_at"] - stream.get("started_at", 0)
    return stream


def get_streaming_status(state: dict) -> dict:
    stream = state.get("streaming", {})
    if not stream:
        return {"active": False}
    result = dict(stream)
    if stream.get("active") and stream.get("started_at"):
        result["elapsed"] = time.time() - stream["started_at"]
    return result


def list_services() -> list:
    return STREAM_SERVICES
