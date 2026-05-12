# ABOUTME: Adapts skill-creator subprocess calls across claude, codex, opencode, and kilo CLIs.
# ABOUTME: Centralizes backend selection, temp skill injection, and generic output parsing.
from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from typing import Any


Backend = str
SUPPORTED_BACKENDS = ("auto", "claude", "codex", "opencode", "kilo")


def _which(name: str) -> str | None:
    return shutil.which(name)


def _process_command(pid: int) -> str:
    cmdline_path = Path(f"/proc/{pid}/cmdline")
    try:
        raw = cmdline_path.read_bytes()
    except OSError:
        return ""
    return raw.replace(b"\x00", b" ").decode("utf-8", errors="ignore").strip().lower()


def detect_runtime_backend() -> Backend | None:
    env_markers: list[tuple[tuple[str, ...], Backend]] = [
        (("CODEX_THREAD_ID", "CODEX_CI"), "codex"),
        (("CLAUDECODE",), "claude"),
        (("OPENCODE_SESSION_ID", "OPENCODE_SERVER_PASSWORD"), "opencode"),
        (("KILO_SESSION_ID",), "kilo"),
    ]
    for names, backend in env_markers:
        if any(os.environ.get(name) for name in names):
            return backend

    pid = os.getppid()
    for _ in range(4):
        if pid <= 1:
            break
        command = _process_command(pid)
        if "codex" in command:
            return "codex"
        if "opencode" in command:
            return "opencode"
        if "kilo" in command:
            return "kilo"
        if "claude" in command:
            return "claude"
        try:
            pid = os.getppid() if pid == os.getpid() else int(Path(f"/proc/{pid}/stat").read_text().split()[3])
        except (OSError, IndexError, ValueError):
            break

    return None


def default_backend() -> Backend:
    detected = detect_runtime_backend()
    if not detected:
        raise RuntimeError(
            "Could not determine the active CLI backend. Pass --backend <claude|codex|opencode|kilo> "
            "or set SKILL_CREATOR_BACKEND instead of relying on installed binaries."
        )
    if not _which(detected):
        raise RuntimeError(f"Detected backend '{detected}' but it is not available on PATH")
    return detected


def resolve_backend(backend: str | None) -> Backend:
    chosen = (backend or os.environ.get("SKILL_CREATOR_BACKEND") or "auto").strip().lower()
    if chosen not in SUPPORTED_BACKENDS:
        raise RuntimeError(f"Unsupported backend: {chosen}")
    if chosen == "auto":
        return default_backend()
    if not _which(chosen):
        raise RuntimeError(f"Backend '{chosen}' is not available on PATH")
    return chosen


def clean_env(backend: Backend) -> dict[str, str]:
    env = dict(os.environ)
    if backend == "claude":
        env.pop("CLAUDECODE", None)
    return env


def find_project_root() -> Path:
    current = Path.cwd()
    for parent in [current, *current.parents]:
        if (parent / ".claude").is_dir():
            return parent
    for parent in [current, *current.parents]:
        if any((parent / marker).exists() for marker in (".git", ".agents", ".opencode", ".kilocode")):
            return parent
    return current


@contextmanager
def isolated_backend_workspace(backend: str, *, prefix: str = "skill-creator-"):
    chosen = resolve_backend(backend)
    if chosen == "claude":
        yield find_project_root()
        return

    with tempfile.TemporaryDirectory(prefix=f"{prefix}{chosen}-") as tmpdir:
        root = Path(tmpdir)
        (root / ".agents" / "skills").mkdir(parents=True, exist_ok=True)
        if chosen == "kilo":
            (root / ".kilocode" / "skills").mkdir(parents=True, exist_ok=True)
        yield root


def skill_catalog_dir(project_root: Path, backend: Backend) -> Path:
    if backend in {"codex", "opencode", "claude"}:
        return project_root / ".agents" / "skills"
    if backend == "kilo":
        return project_root / ".kilocode" / "skills"
    raise RuntimeError(f"Unsupported backend: {backend}")


def write_temp_skill(
    project_root: Path,
    backend: Backend,
    skill_name: str,
    skill_description: str,
) -> tuple[Path, Path]:
    catalog = skill_catalog_dir(project_root, backend)
    skill_dir = catalog / skill_name
    skill_file = skill_dir / "SKILL.md"
    skill_dir.mkdir(parents=True, exist_ok=True)
    skill_file.write_text(
        "---\n"
        f"name: {skill_name}\n"
        "description: |\n"
        + "".join(f"  {line}\n" for line in skill_description.splitlines())
        + "---\n\n"
        f"# {skill_name}\n\n"
        f"This skill handles: {skill_description}\n",
        encoding="utf-8",
    )
    return skill_dir, skill_file


def remove_temp_skill(skill_dir: Path) -> None:
    if skill_dir.exists():
        shutil.rmtree(skill_dir)


def _iter_json_lines(output: str) -> list[dict[str, Any]]:
    payloads: list[dict[str, Any]] = []
    for line in output.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict):
            payloads.append(payload)
    return payloads


def _collect_strings(value: Any) -> list[str]:
    strings: list[str] = []
    if isinstance(value, str):
        strings.append(value)
    elif isinstance(value, dict):
        for item in value.values():
            strings.extend(_collect_strings(item))
    elif isinstance(value, list):
        for item in value:
            strings.extend(_collect_strings(item))
    return strings


def output_mentions_markers(output: str, markers: list[str]) -> bool:
    for marker in markers:
        if marker and marker in output:
            return True

    for line in output.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        for text in _collect_strings(payload):
            for marker in markers:
                if marker and marker in text:
                    return True
    return False


def output_shows_trigger(
    output: str,
    *,
    backend: Backend,
    skill_name: str,
    skill_dir: Path,
    skill_file: Path,
) -> bool:
    payloads = _iter_json_lines(output)

    if backend == "codex":
        skill_path = str(skill_file)
        skill_dir_str = str(skill_dir)
        for payload in payloads:
            item = payload.get("item", {})
            if item.get("type") != "command_execution":
                continue
            command = item.get("command", "")
            aggregated_output = item.get("aggregated_output", "")
            if skill_path in command or skill_path in aggregated_output:
                return True
            if skill_dir_str in command or skill_dir_str in aggregated_output:
                return True
        return False

    if backend in {"opencode", "kilo"}:
        for payload in payloads:
            if payload.get("type") != "tool_use":
                continue
            part = payload.get("part", {})
            if part.get("tool") != "skill":
                continue
            state = part.get("state", {})
            input_name = (state.get("input") or {}).get("name", "")
            metadata_name = (state.get("metadata") or {}).get("name", "")
            metadata_dir = (state.get("metadata") or {}).get("dir", "")
            if input_name == skill_name or metadata_name == skill_name:
                return True
            if metadata_dir == str(skill_dir):
                return True
        return False

    return output_mentions_markers(output, [skill_name, str(skill_dir), str(skill_file)])


def run_text_completion(
    prompt: str,
    *,
    backend: str | None = None,
    model: str | None = None,
    cwd: Path | None = None,
    timeout: int = 300,
) -> str:
    chosen = resolve_backend(backend)
    workdir = str(cwd or Path.cwd())
    env = clean_env(chosen)

    if chosen == "claude":
        cmd = ["claude", "-p", "--output-format", "text"]
        if model:
            cmd.extend(["--model", model])
        result = subprocess.run(
            cmd,
            input=prompt,
            capture_output=True,
            text=True,
            cwd=workdir,
            env=env,
            timeout=timeout,
        )
        if result.returncode != 0:
            raise RuntimeError(f"claude -p exited {result.returncode}\nstderr: {result.stderr}")
        return result.stdout

    if chosen == "codex":
        with tempfile.NamedTemporaryFile(prefix="skill-creator-", suffix=".txt", delete=False) as tmp:
            output_path = Path(tmp.name)
        try:
            cmd = [
                "codex",
                "exec",
                "-",
                "--skip-git-repo-check",
                "--sandbox",
                "workspace-write",
                "-C",
                workdir,
                "-o",
                str(output_path),
            ]
            if model:
                cmd.extend(["-m", model])
            result = subprocess.run(
                cmd,
                input=prompt,
                capture_output=True,
                text=True,
                cwd=workdir,
                env=env,
                timeout=timeout,
            )
            if result.returncode != 0:
                raise RuntimeError(f"codex exec exited {result.returncode}\nstderr: {result.stderr}")
            return output_path.read_text(encoding="utf-8")
        finally:
            output_path.unlink(missing_ok=True)

    if chosen == "opencode":
        cmd = ["opencode", "run", prompt, "--dir", workdir]
        if model:
            cmd.extend(["-m", model])
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=workdir,
            env=env,
            timeout=timeout,
        )
        if result.returncode != 0:
            raise RuntimeError(f"opencode run exited {result.returncode}\nstderr: {result.stderr}")
        return result.stdout

    if chosen == "kilo":
        cmd = ["kilo", "run", prompt, "--dir", workdir, "--auto"]
        if model:
            cmd.extend(["-m", model])
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=workdir,
            env=env,
            timeout=timeout,
        )
        if result.returncode != 0:
            raise RuntimeError(f"kilo run exited {result.returncode}\nstderr: {result.stderr}")
        return result.stdout

    raise RuntimeError(f"Unsupported backend: {chosen}")


def build_trigger_eval_command(
    query: str,
    *,
    backend: Backend,
    project_root: Path,
    model: str | None = None,
) -> tuple[list[str], str | None]:
    workdir = str(project_root)

    if backend == "claude":
        cmd = [
            "claude",
            "-p",
            query,
            "--output-format",
            "stream-json",
            "--verbose",
            "--include-partial-messages",
        ]
        if model:
            cmd.extend(["--model", model])
        return cmd, None

    if backend == "codex":
        cmd = [
            "codex",
            "exec",
            query,
            "--skip-git-repo-check",
            "--sandbox",
            "workspace-write",
            "--json",
            "-C",
            workdir,
        ]
        if model:
            cmd.extend(["-m", model])
        return cmd, None

    if backend == "opencode":
        cmd = ["opencode", "run", query, "--format", "json", "--dir", workdir]
        if model:
            cmd.extend(["-m", model])
        return cmd, None

    if backend == "kilo":
        cmd = ["kilo", "run", query, "--format", "json", "--dir", workdir, "--auto"]
        if model:
            cmd.extend(["-m", model])
        return cmd, None

    raise RuntimeError(f"Unsupported backend: {backend}")
