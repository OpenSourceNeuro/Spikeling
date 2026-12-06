"""Versioned, checksum-bound metadata for board and emulator recordings."""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
from spikeling_gui.recording_publication import publish_recording, recording_stage, target_identities

import pandas as pd


SCHEMA_VERSION = 1

TERMINATION_REASONS = {
    "Stopped": "user_stopped",
    "Disconnected": "user_disconnected",
    "Connection lost": "connection_lost",
    "Serial command stream uncertain": "transport_uncertain",
    "Window closed": "application_closed",
    "Clamp mode/model changed": "operating_state_changed",
}

NORMAL_TERMINATION_REASONS = frozenset({
    "user_stopped",
    "completed",
})

VALID_TERMINATION_REASONS = frozenset(
    TERMINATION_REASONS.values()
) | frozenset({
    "completed",
    "recording_error",
    "unknown",
})


def termination_reason(reason):
    """Translate internal stop reasons into stable metadata identifiers."""
    if reason in VALID_TERMINATION_REASONS:
        return reason
    return TERMINATION_REASONS.get(reason, "unknown")


def metadata_path(path):
    return Path(path).with_suffix(".metadata.json")


def stream_digest(handle):
    digest = hashlib.sha256()
    for block in iter(lambda: handle.read(65536), b""):
        digest.update(block)
    return digest.hexdigest()


def stp_parameters(parameters):
    utilisation, facilitation, recovery = parameters
    return {"utilisation": float(utilisation), "facilitation_ms": int(facilitation),
            "recovery_ms": int(recovery)}


def drug_setting(label, binding, scale):
    name, units = label.rsplit(" (", 1)
    return {"name": name, "units": units.removesuffix(")"), "enabled": bool(binding.active),
            "concentration": float(binding.value) / scale if binding.active else 0.0}


class RecordingMetadata:
    def __init__(self, source, clamp_mode, step_ms, timebase, settings_provenance):
        self.source = source
        self.clamp_mode = clamp_mode
        self.step_ms = step_ms
        self.timebase = timebase
        self.settings_provenance = settings_provenance
        self.started_at = datetime.now(timezone.utc).isoformat()
        self.changes = []
        self.acquisition_integrity = None
        self.termination = None
        self.operating_state_history = None
        self.host_decoder_integrity = None
        self.playback_events = []

    def note_playback_event(self, event, sample_count, **fields):
        """Preserve host playback events independently of settings polling."""

        if type(sample_count) is not int or sample_count < 0:
            raise ValueError("Invalid playback event sample count.")

        if (
            self.termination is not None
            and sample_count > self.termination["samples_recorded"]
        ):
            raise ValueError("Playback event exceeds the capture boundary.")

        self.playback_events.append({
            **fields,
            "event": event,
            "samples_received_at_detection": sample_count,
            "host_detection_time_utc": datetime.now(timezone.utc).isoformat(),
            "capture_already_ended": self.termination is not None,
        })

    def begin_host_decoder_tracking(self, rejected_count):
        """Track the application-lifetime decoder counter at capture start."""
        if type(rejected_count) is not int or rejected_count < 0:
            return False

        if self.host_decoder_integrity is not None:
            return False

        self.host_decoder_integrity = {
            "validation": "binary_trigger_0_or_1",
            "counter_scope": "application_serial_manager_lifetime",
            "start_count": rejected_count,
            "stop_count": None,
            "rejected_candidate_delta": None,
            "continuity_verified": False,
            "exact_missing_sample_count_known": False,
        }

        return True

    def finish(self, reason, sample_count, *, decoder_rejections=None):
        """Record the first capture termination, not publication time.

        Repeated finalisation and save retries must not overwrite it.
        """
        if self.termination is not None:
            return False

        if type(sample_count) is not int or sample_count < 0:
            raise ValueError("Invalid termination sample count.")

        identifier = termination_reason(reason)

        self.termination = {
            "reason": identifier,
            "completed_normally": identifier in NORMAL_TERMINATION_REASONS,
            "host_detection_time_utc": datetime.now(timezone.utc).isoformat(),
            "samples_recorded": sample_count,
        }

        if self.operating_state_history is not None:
            self.operating_state_history.finish(
                sample_count,
                self.termination["host_detection_time_utc"],
            )

        integrity = self.host_decoder_integrity

        if (
            integrity is not None
            and type(decoder_rejections) is int
            and decoder_rejections >= integrity["start_count"]
        ):
            integrity["stop_count"] = decoder_rejections
            integrity["rejected_candidate_delta"] = (
                decoder_rejections - integrity["start_count"]
            )

        return True

    def note_finalisation_interruption(self, reason):
        """Record a later diagnostic interruption separately from capture."""
        if self.termination is None:
            return False

        if "finalisation_interruption" in self.termination:
            return False

        self.termination["finalisation_interruption"] = {
            "reason": termination_reason(reason),
            "host_detection_time_utc": datetime.now(timezone.utc).isoformat(),
        }

        return True

    def observe(self, index, settings):
        if self.changes and self.changes[-1]["settings"] == settings:
            return
        entry = {"sample_index": index, "time_ms": index * self.step_ms, "settings": settings}
        if self.changes and self.changes[-1]["sample_index"] == index:
            self.changes[-1] = entry
        else:
            self.changes.append(entry)

    def document(self, checksum, sample_count, channels):
        document = {
            "schema_version": SCHEMA_VERSION, "csv_sha256": checksum, "sample_count": sample_count,
            "source": self.source, "recording_started_utc": self.started_at, "clamp_mode": self.clamp_mode,
            "timebase": {"kind": self.timebase, "sample_interval_ms": self.step_ms},
            "settings_provenance": self.settings_provenance,
            "channels": channels,
            "settings_at_sample": [entry for entry in self.changes if entry["sample_index"] < sample_count],
        }

        if self.acquisition_integrity is not None:
            document["acquisition_integrity"] = self.acquisition_integrity

        if self.termination is not None:
            if self.termination["samples_recorded"] != sample_count:
                raise ValueError("Termination sample count does not match recording.")

            document["termination"] = dict(self.termination)

        if self.operating_state_history is not None:
            document["operating_state_observations"] = (
                self.operating_state_history.document()
            )

        if self.host_decoder_integrity is not None:
            document["host_decoder_integrity"] = dict(
                self.host_decoder_integrity
            )

        if self.playback_events:
            document["playback_events"] = [
                dict(event) for event in self.playback_events
            ]

        return document


def write_recording(path, frame, metadata, channels=None, *, destination=None):
    """Stage the CSV and checksum-bound sidecar, then publish as a set."""
    path = Path(path)
    channels = channels or {}
    sidecar = metadata_path(path)
    expected = (destination.verify((path, sidecar)) if destination is not None
                else target_identities((path, sidecar)))
    with recording_stage(path.parent) as stage:
        csv_temp = stage / "samples.csv"
        json_temp = stage / "metadata.json"
        with csv_temp.open("w", encoding="utf-8", newline="") as handle:
            pd.DataFrame(frame).to_csv(handle, index=False)
            handle.flush()
            os.fsync(handle.fileno())
        with csv_temp.open("rb") as handle:
            checksum = stream_digest(handle)
        document = metadata.document(checksum, len(frame["Time (ms)"]), channels)
        with json_temp.open("w", encoding="utf-8", newline="") as handle:
            json.dump(document, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        publish_recording(stage, ((csv_temp, path), (json_temp, sidecar)), expected=expected)


def read_metadata(path, checksum, sample_count, clamp_mode):
    try:
        with metadata_path(path).open(encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError:
        return None, ""
    except (OSError, ValueError):
        return None, "Recording metadata could not be read."
    if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
        return None, "Recording metadata uses an unsupported schema."
    if (data.get("csv_sha256") != checksum or data.get("sample_count") != sample_count
            or data.get("clamp_mode") != clamp_mode):
        return None, "Recording metadata does not match this CSV."
    if (data.get("source") not in ("board", "emulator")
            or not isinstance(data.get("timebase"), dict)
            or not isinstance(data["timebase"].get("kind"), str)
            or not isinstance(data.get("settings_at_sample"), list)):
        return None, "Recording metadata is incomplete."
    return data, ""
