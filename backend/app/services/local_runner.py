"""Run student code directly on this machine (no Docker, no Judge0).

Each run happens in a throwaway temp directory, in a child process with a stripped environment,
a wall-clock timeout, and (on Linux/macOS) CPU-time, memory, file-size and process-count limits.

IMPORTANT: this is NOT a real sandbox. Code can still read files your user can read and use the
network. It is fine for local development and trusted learners. For public hosting use the
Judge0 executor instead (EXECUTOR=judge0).

Needs the language toolchains installed locally: python, node, java+javac, g++, php, mono/dotnet.
A language whose toolchain is missing returns a clear error instead of crashing.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

try:  # POSIX only
    import resource
except ImportError:  # Windows
    resource = None

MAX_OUTPUT_CHARS = 20_000
IS_WINDOWS = os.name == "nt"


class ToolchainMissing(Exception):
    pass


def _which(*names: str) -> str | None:
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    return None


def _need(label: str, *names: str) -> str:
    p = _which(*names)
    if not p:
        raise ToolchainMissing(f"{label} is not installed on this machine (looked for: {', '.join(names)}).")
    return p


def _plan(runtime: str, workdir: Path, source: str) -> tuple[list[list[str]], list[str]]:
    """Return (compile_commands, run_command) for a runtime, writing the source file."""
    if runtime == "python":
        (workdir / "main.py").write_text(source, encoding="utf-8")
        return [], [sys.executable, "-I", "main.py"]
    if runtime == "javascript":
        (workdir / "main.js").write_text(source, encoding="utf-8")
        return [], [_need("Node.js", "node"), "main.js"]
    if runtime == "php":
        (workdir / "main.php").write_text(source, encoding="utf-8")
        return [], [_need("PHP", "php"), "main.php"]
    if runtime == "java":
        (workdir / "Main.java").write_text(source, encoding="utf-8")
        return [[_need("Java compiler (javac)", "javac"), "Main.java"]], [_need("Java", "java"), "-Xmx256m", "Main"]
    if runtime == "cpp":
        (workdir / "main.cpp").write_text(source, encoding="utf-8")
        exe = "main.exe" if IS_WINDOWS else "main"
        return [[_need("C++ compiler (g++)", "g++"), "-O2", "-std=c++17", "main.cpp", "-o", exe]], [str(workdir / exe)]
    if runtime == "csharp":
        (workdir / "Program.cs").write_text(source, encoding="utf-8")
        mcs = _which("mcs", "csc")
        if mcs:
            runner = [] if IS_WINDOWS else [_need("Mono", "mono")]
            return [[mcs, "-out:Program.exe", "Program.cs"]], runner + ["Program.exe"]
        raise ToolchainMissing("C# compiler not found (install Mono: 'mcs' + 'mono', or Visual Studio 'csc').")
    raise ToolchainMissing(f"Unsupported runtime: {runtime}")


def _limits(cpu_seconds: int, memory_bytes: int):
    """preexec_fn applying resource limits (POSIX only)."""
    def apply():
        os.setsid()
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))
        resource.setrlimit(resource.RLIMIT_FSIZE, (10 * 1024 * 1024, 10 * 1024 * 1024))
        try:
            resource.setrlimit(resource.RLIMIT_NPROC, (128, 128))
        except (ValueError, OSError):
            pass
        # Address-space limits break the JVM and some runtimes, so skip them for those.
        if memory_bytes:
            try:
                resource.setrlimit(resource.RLIMIT_AS, (memory_bytes, memory_bytes))
            except (ValueError, OSError):
                pass
    return apply


def _clean_env(workdir: Path) -> dict[str, str]:
    keep = {k: v for k, v in os.environ.items() if k in ("PATH", "SYSTEMROOT", "TEMP", "TMP", "LANG", "LC_ALL", "JAVA_HOME")}
    keep["HOME"] = str(workdir)
    return keep


def _run(cmd, workdir, stdin, timeout, cpu, mem):
    kwargs = {}
    if resource is not None and not IS_WINDOWS:
        kwargs["preexec_fn"] = _limits(int(cpu) + 1, mem)
    elif IS_WINDOWS:
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    start = time.perf_counter()
    proc = subprocess.Popen(
        cmd, cwd=workdir, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        env=_clean_env(workdir), **kwargs,
    )
    try:
        out, err = proc.communicate(stdin.encode("utf-8"), timeout=timeout)
        timed_out = False
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            if IS_WINDOWS:
                proc.kill()
            else:
                import signal
                os.killpg(proc.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError, OSError):
            proc.kill()
        out, err = proc.communicate()
    elapsed = time.perf_counter() - start
    dec = lambda b: b.decode("utf-8", errors="replace")[:MAX_OUTPUT_CHARS]
    return proc.returncode, dec(out or b""), dec(err or b""), elapsed, timed_out


def run_local(runtime: str, source: str, stdin: str, time_limit: float, memory_limit_kb: int) -> dict:
    """Returns a dict with: status, stdout, stderr, compile_output, time, memory."""
    result = {"status": "ok", "stdout": "", "stderr": "", "compile_output": "", "time": None, "memory": None}
    with tempfile.TemporaryDirectory(prefix="cw_run_") as td:
        workdir = Path(td)
        try:
            compile_cmds, run_cmd = _plan(runtime, workdir, source)
        except ToolchainMissing as exc:
            result.update(status="internal_error", stderr=str(exc))
            return result

        # JVM / Node / Mono reserve huge virtual address ranges, so no RLIMIT_AS for them.
        mem = 0 if runtime in ("java", "csharp", "javascript") else max(int(memory_limit_kb), 262144) * 1024

        for cmd in compile_cmds:
            code, out, err, _, to = _run(cmd, workdir, "", 60, 60, 0)
            if to or code != 0:
                result.update(status="compilation_error", compile_output=(err or out or "Compilation timed out"))
                return result

        code, out, err, elapsed, timed_out = _run(run_cmd, workdir, stdin or "", time_limit * 2, time_limit, mem)
        result.update(stdout=out, stderr=err, time=round(elapsed, 3))
        if timed_out or (code is not None and code < 0 and -code == 9 and elapsed >= time_limit):
            result["status"] = "time_limit_exceeded"
        elif code != 0:
            low = err.lower()
            if "memoryerror" in low or "outofmemory" in low or "bad_alloc" in low or "cannot allocate" in low:
                result["status"] = "memory_limit_exceeded"
            elif code == -24 or (code and code < 0 and elapsed >= time_limit):  # SIGXCPU
                result["status"] = "time_limit_exceeded"
            else:
                result["status"] = "runtime_error"
    return result


def local_available(runtime: str) -> bool:
    """True when this machine has what it needs to run `runtime` (no code is executed)."""
    try:
        if runtime == "python":
            return True
        if runtime == "javascript":
            return bool(_which("node"))
        if runtime == "php":
            return bool(_which("php"))
        if runtime == "java":
            return bool(_which("javac")) and bool(_which("java"))
        if runtime == "cpp":
            return bool(_which("g++"))
        if runtime == "csharp":
            return bool(_which("mcs", "csc")) and (IS_WINDOWS or bool(_which("mono")))
    except Exception:
        return False
    return False
