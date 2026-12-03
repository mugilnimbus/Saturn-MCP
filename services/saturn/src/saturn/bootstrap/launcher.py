"""Start this checkout's service without taking over the MCP streams."""

from __future__ import annotations

import contextlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

_CLIENT_ENV = ("SATURN_TOKEN", "SATURN_URL", "LOCAL_SERVER_API_KEY")


def project_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "scripts" / "saturn.ps1").is_file() and (parent / "services" / "saturn" / "pyproject.toml").is_file():
            return parent
    raise ValueError("The Saturn launcher requires the checkout; its scripts could not be found.")


def _launcher_command(action: str, *, port: int | None, timeout: int, json_output: bool) -> tuple[list[str], Path]:
    if os.name != "nt":
        raise ValueError("Background process control supports Windows; use 'saturn serve' on other platforms.")
    root = project_root()
    shell = shutil.which("pwsh")
    receipt = Path.home() / ".local" / "bin" / "saturn-registration.json"
    if shell is None and receipt.is_file():
        try:
            registration = json.loads(receipt.read_text(encoding="utf-8-sig"))
            candidate = Path(registration.get("shell", ""))
            if Path(registration.get("root", "")).resolve() == root and candidate.name.lower() == "pwsh.exe" and candidate.is_file():
                shell = str(candidate)
        except (OSError, ValueError, TypeError, AttributeError):
            raise ValueError("Invalid command registration; run scripts/register-saturn.ps1 again.") from None
    if shell is None:
        raise ValueError("PowerShell 7 is required; register the command from PowerShell 7 first.")
    command = [shell, "-NoProfile", "-File", str(root / "scripts" / "saturn.ps1"), action, "-TimeoutSeconds", str(timeout)]
    if port is not None:
        command.extend(["-Port", str(port)])
    if json_output:
        command.append("-Json")
    return command, root


def run_launcher(action: str, *, port: int | None, timeout: int, json_output: bool) -> int:
    command, root = _launcher_command(action, port=port, timeout=timeout, json_output=json_output)
    return subprocess.run(command, check=False, cwd=root).returncode


def linux_service_unit(port: int) -> str:
    return f"saturn-mcp-{port}.service"


def _systemd_environment() -> dict[str, str]:
    environment = {key: value for key, value in os.environ.items() if key not in _CLIENT_ENV}
    if sys.platform == "win32" or environment.get("DBUS_SESSION_BUS_ADDRESS") or environment.get("XDG_RUNTIME_DIR"):
        return environment
    # MCP clients can omit these session variables when spawning stdio servers.
    uid = os.getuid()
    runtime = Path("/run/user") / str(uid)
    try:
        directory = runtime.lstat()
        bus = (runtime / "bus").lstat()
    except OSError:
        return environment
    if (stat.S_ISDIR(directory.st_mode) and directory.st_uid == uid and not directory.st_mode & 0o077
            and stat.S_ISSOCK(bus.st_mode) and bus.st_uid == uid):
        environment["XDG_RUNTIME_DIR"] = str(runtime)
    return environment


def start_linux(*, home: Path, host: str, port: int) -> None:
    """Request one transient user service for this port and let the bridge check readiness."""
    run = shutil.which("systemd-run")
    control = shutil.which("systemctl")
    fallback = "A user systemd session is required for automatic startup. Run `saturn serve` in a terminal."
    if run is None or control is None:
        raise ValueError(fallback)
    unit = linux_service_unit(port)
    command = [
        run, "--user", f"--unit={unit}", "--collect", "--property=Type=exec",
        f"--property=UnsetEnvironment={' '.join(_CLIENT_ENV)}",
        f"--working-directory={project_root()}", f"--setenv=SATURN_HOME={home}",
        "--", sys.executable, "-I", "-m", "saturn.bootstrap.cli", "serve", "--host", host, "--port", str(port),
    ]
    environment = _systemd_environment()
    try:
        result = subprocess.run(command, env=environment, stdin=subprocess.DEVNULL, capture_output=True, timeout=10, check=False)
        if result.returncode == 0:
            return
        # A simultaneous bridge can create the unit before this request reaches the manager.
        state = subprocess.run([control, "--user", "show", "--property=ActiveState", "--value", unit],
                               env=environment, stdin=subprocess.DEVNULL, capture_output=True, timeout=5, check=False)
    except (OSError, subprocess.TimeoutExpired):
        raise ValueError(fallback) from None
    if state.returncode != 0:
        raise ValueError(fallback)
    if state.stdout.strip() not in {b"active", b"activating", b"reloading"}:
        raise ValueError(f"Could not start {unit}. Check `journalctl --user -u {unit}` or run `saturn serve`.")


def start_quietly(*, port: int | None = None, timeout: int = 30) -> None:
    """Start this checkout's server on behalf of a caller whose own stdin and stdout must stay untouched.

    The stdio bridge speaks MCP on its standard streams, so the launcher and the server it starts get none
    of them. It runs from the project root, exactly as if `saturn start` had been typed there.
    """
    command, root = _launcher_command("start", port=port, timeout=timeout, json_output=True)
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    # The launcher's output goes to a file, not a pipe: the server it starts inherits the handle and
    # would keep a pipe open for as long as it runs, so waiting for the pipe to close would never end.
    with tempfile.TemporaryFile() as output:
        done = subprocess.run(command, check=False, cwd=root, stdin=subprocess.DEVNULL, stdout=output,
                              stderr=subprocess.DEVNULL, creationflags=flags, timeout=timeout + 30)
        if done.returncode == 0:
            return
        output.seek(0)
        detail = ""
        with contextlib.suppress(ValueError, AttributeError):
            detail = str(json.loads(output.read().decode("utf-8", errors="replace")).get("message", ""))
    raise ValueError(detail or f"the launcher exited with code {done.returncode}")
