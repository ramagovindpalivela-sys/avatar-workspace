"""Interactive terminal companion for the Markdown roadmap."""

from __future__ import annotations

import os
import re
import stat
import tempfile
from pathlib import Path
from typing import Dict, List, Optional


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
ROADMAP_FILE = REPOSITORY_ROOT / "roadmaps" / "daily_roadmap.md"

HEADING_PATTERN = re.compile(r"^##\s+(.+?)\s*$")
TASK_PATTERN = re.compile(r"^(\s*-\s*\[)([ xX])(\].*)$")


def load_roadmap(path: Path = ROADMAP_FILE) -> List[str]:
    """Read the roadmap while preserving its original line endings."""
    with path.open("r", encoding="utf-8", newline="") as roadmap:
        return roadmap.readlines()


def find_first_pending_task(lines: List[str]) -> Optional[Dict[str, object]]:
    """Return the first unchecked task beneath a level-two heading."""
    current_phase = "Unsectioned"

    for index, line in enumerate(lines):
        heading = HEADING_PATTERN.match(line.rstrip("\r\n"))
        if heading:
            current_phase = heading.group(1).strip()
            continue

        task = TASK_PATTERN.match(line.rstrip("\r\n"))
        if task and task.group(2) == " ":
            return {
                "index": index,
                "phase": current_phase,
                "text": task.group(3).strip(),
            }

    return None


def save_roadmap_atomically(lines: List[str], path: Path = ROADMAP_FILE) -> None:
    """Write the roadmap to a temporary file, then replace the original."""
    original_mode = stat.S_IMODE(path.stat().st_mode)
    temporary_path: Optional[Path] = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.writelines(lines)
            temporary_file.flush()
            os.fsync(temporary_file.fileno())

        os.chmod(temporary_path, original_mode)
        os.replace(temporary_path, path)
        temporary_path = None

        if hasattr(os, "O_DIRECTORY"):
            directory_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
    finally:
        if temporary_path is not None:
            try:
                temporary_path.unlink()
            except FileNotFoundError:
                pass


def confirm_completion() -> bool:
    """Keep prompting until the user confirms or declines."""
    while True:
        try:
            answer = input(
                "\n🤖 AVATAR: Did you complete this micro-task? (yes/no): "
            ).strip().lower()
        except EOFError:
            print("\n🤖 AVATAR: Input ended. Your roadmap was not changed.")
            return False

        if answer in {"yes", "y"}:
            return True
        if answer in {"no", "n"}:
            return False

        print("🤖 AVATAR: Please answer yes or no.")


def main() -> None:
    print("====================================================")
    print("🤖 AVATAR: Systems online. Hello! Let's build today.")
    print("====================================================")

    try:
        lines = load_roadmap()
    except FileNotFoundError:
        print(f"🤖 AVATAR: Roadmap not found: {ROADMAP_FILE}")
        return
    except OSError as error:
        print(f"🤖 AVATAR: I couldn't read the roadmap: {error}")
        return

    task = find_first_pending_task(lines)
    if task is None:
        print("🤖 AVATAR: Excellent work! There are no pending roadmap tasks.")
        return

    print(f"\n[Target Phase: {task['phase']}]")
    print(f"👉 YOUR NEXT MICRO-TASK: {task['text']} ")

    if not confirm_completion():
        print("\n🤖 AVATAR: No worries. Take your time and return when you're ready.")
        return

    line_index = int(task["index"])
    original_line = lines[line_index]
    updated_line, replacements = TASK_PATTERN.subn(
        r"\g<1>x\g<3>", original_line, count=1
    )

    if replacements != 1:
        print("🤖 AVATAR: I couldn't safely update that task. The roadmap is unchanged.")
        return

    lines[line_index] = updated_line

    try:
        save_roadmap_atomically(lines)
    except OSError as error:
        print(f"🤖 AVATAR: I couldn't save your progress: {error}")
        return

    print("\n🤖 AVATAR: Task marked complete. Progress saved to the roadmap.")


if __name__ == "__main__":
    main()
