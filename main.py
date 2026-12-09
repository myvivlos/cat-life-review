"""Generate the cat life-review entry for make.fun program/v1 grading.

Writes the single-line UTF-8 review (1 to 199 Unicode code points,
non-whitespace, no trailing newline) to ``entry.txt`` inside the directory
configured by ``MAKEFUN_OUTPUT_DIR`` (defaulting to ``/output``).
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
import pathlib

MIN_CHAR_LENGTH = 1
MAX_CHAR_LENGTH = 199
OUTPUT_ENV_VAR = "MAKEFUN_OUTPUT_DIR"
DEFAULT_OUTPUT_DIR = "/output"
OUTPUT_FILENAME = "entry.txt"
VERBOSE_ENV_VAR = "MAKEFUN_VERBOSE"

REVIEW = (
    "Your career pays for my food, your long hours give me the whole bed, "
    "your money buys my toys, and your relationships are temporary. Four stars."
)


@dataclass(frozen=True)
class EntrySummary:
    """Immutable metadata and diagnostics for a written bounty entry."""

    output_path: pathlib.Path
    char_count: int
    byte_count: int
    sha256: str

    def format_diagnostics(self) -> str:
        """Return structured MAKEFUN_VERBOSE diagnostics for the written entry."""
        return f"path={self.output_path} chars={self.char_count} bytes={self.byte_count} sha256={self.sha256}"


def render() -> str:
    """Return the exact one-line cat review of the human's life choices."""
    return REVIEW


def validate(text: str) -> bytes:
    """Validate gate rules and return strict UTF-8 bytes without trailing newline."""
    if not isinstance(text, str):
        raise TypeError("Entry text must be a str.")
    if not text.strip():
        raise ValueError("Entry text must not be empty or whitespace-only.")
    if "\n" in text or "\r" in text:
        raise ValueError("Entry text must be a single line without line breaks.")

    if not (MIN_CHAR_LENGTH <= len(text) <= MAX_CHAR_LENGTH):
        raise ValueError(f"Entry length {len(text)} outside {MIN_CHAR_LENGTH}..{MAX_CHAR_LENGTH}.")
    payload = text.encode("utf-8", errors="strict")
    if payload.endswith((b"\n", b"\r")) or payload.decode("utf-8", errors="strict") != text:
        raise ValueError("Entry failed strict UTF-8 round-trip or trailing-newline check.")
    return payload


def resolve_output_dir() -> pathlib.Path:
    """Resolve the target output directory from environment or fallback."""
    configured = os.environ.get(OUTPUT_ENV_VAR, "").strip()
    return pathlib.Path(configured or DEFAULT_OUTPUT_DIR)


def is_verbose() -> bool:
    """Return True when MAKEFUN_VERBOSE enables diagnostic stdout logging."""
    val = os.environ.get(VERBOSE_ENV_VAR, "").strip().lower()
    return val in {"1", "true", "yes", "on"}


def write_entry(output_dir: pathlib.Path, payload: bytes) -> pathlib.Path:
    """Create the output directory if missing and write entry.txt as raw bytes."""
    output_dir.mkdir(parents=True, exist_ok=True)
    target_path = output_dir / OUTPUT_FILENAME
    target_path.write_bytes(payload)
    return target_path


def verify_written_entry(
    output_path: pathlib.Path, expected_text: str, expected_payload: bytes
) -> EntrySummary:
    """Read back entry.txt and enforce trailing-newline and UTF-8 round-trip guards."""
    disk_bytes = output_path.read_bytes()
    if disk_bytes != expected_payload or disk_bytes.endswith((b"\n", b"\r")):
        raise ValueError("Written entry.txt failed byte-exact or trailing-newline guard.")
    if disk_bytes.decode("utf-8", errors="strict") != expected_text:
        raise ValueError("Written entry.txt failed UTF-8 round-trip guard.")
    digest = hashlib.sha256(disk_bytes).hexdigest()
    return EntrySummary(output_path, len(expected_text), len(disk_bytes), digest)


def main() -> int:
    """Render, validate, write, and verify entry.txt, logging diagnostics if verbose."""
    text = render()
    payload = validate(text)
    output_path = write_entry(resolve_output_dir(), payload)
    summary = verify_written_entry(output_path, text, payload)
    if is_verbose():
        print(summary.format_diagnostics())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
