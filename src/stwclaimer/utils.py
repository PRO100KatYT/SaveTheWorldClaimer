import sys
import os
import shutil
from pathlib import Path
from datetime import datetime, timezone, timedelta


def base_path(exe_path: bool = True) -> Path:
    is_compiled = hasattr(sys, "frozen") or "__compiled__" in globals()

    if not is_compiled or not exe_path:
        return Path(__file__).resolve().parent

    appimage_path = os.environ.get("APPIMAGE")

    if appimage_path:
        return Path(appimage_path).parent

    exe_path = Path(sys.executable if hasattr(sys, "frozen") else sys.argv[0])

    if not exe_path.is_absolute():
        resolved_which = shutil.which(exe_path.name)
        exe_path = Path(resolved_which) if resolved_which else exe_path.resolve()

    base_dir = exe_path.parent

    if sys.platform == "darwin" and "Contents/MacOS" in base_dir.parts:
        base_dir = base_dir.parents[2]

    return base_dir


def is_past_iso_date(iso_date: str, delta: timedelta = timedelta()) -> bool:
    target_date = datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
    current_date = datetime.now(timezone.utc)

    return current_date >= target_date + delta


def calculate_loop_sleep(loop_minutes: float, elapsed_seconds: float) -> float:
    return max(1.0, loop_minutes * 60 - elapsed_seconds)


def format_loop_minutes(loop_minutes: float) -> int | float:
    return int(loop_minutes) if loop_minutes.is_integer() else loop_minutes


def format_next_run(sleep_seconds: float, now: datetime | None = None) -> str:
    base = now if now is not None else datetime.now()
    return (base + timedelta(seconds=sleep_seconds)).strftime("%Y/%m/%d %H:%M:%S")
