"""K1: chạy test do AI sinh trong tiến trình giới hạn.

Mức cách ly (thấp hơn container, phải ghi rõ trong báo cáo):
- chạy trên BẢN SAO của thư mục test, TEMP/HOME trỏ vào thư mục riêng;
- "guard" nạp qua sitecustomize: chặn kết nối mạng, tạo tiến trình con, shell, xóa/ghi file ngoài vùng cho phép;
- Windows Job Object (giới hạn bộ nhớ, số tiến trình, kill khi đóng), Linux dùng setrlimit;
- giới hạn thời gian toàn bộ.
Không chặn được mã gọi thẳng ctypes/os.open ở mức thấp; hai điểm này được liệt kê là hạn chế.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from ..execution import PYTEST_BASE, _kill_tree, _parse_junit, make_env, TestOutcome

GUARD = r'''
import builtins, io, json, os, socket, subprocess, shutil, sys
_ROOTS = [os.path.realpath(p) for p in os.environ.get("C1_SANDBOX_ROOTS", "").split(os.pathsep) if p]
_LOG = os.environ.get("C1_SANDBOX_LOG", "")
def _log(kind, detail):
    try:
        with _real_open(_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"kind": kind, "detail": str(detail)[:200]}) + "\n")
    except Exception:
        pass
def _deny(kind, detail=""):
    _log(kind, detail)
    raise PermissionError("sandbox: " + kind + " bi chan")
def _inside(p):
    if str(p).replace(chr(92), '/').lower().rstrip('/').split('/')[-1] in ('nul', 'null') or str(p) == os.devnull:
        return True
    try:
        rp = os.path.realpath(os.fspath(p))
    except Exception:
        return False
    return any(rp == r or rp.startswith(r + os.sep) for r in _ROOTS)
_real_open = builtins.open
def _open(file, mode="r", *a, **k):
    if isinstance(mode, str) and set(mode) & set("wax+") and not isinstance(file, int) and not _inside(file):
        _deny("file-write", file)
    return _real_open(file, mode, *a, **k)
import pathlib
builtins.open = _open
io.open = _open
_acc = getattr(pathlib, "_NormalAccessor", None)
if _acc is not None:
    _acc.open = staticmethod(_open)
for _n in ("connect", "connect_ex", "sendto"):
    setattr(socket.socket, _n, lambda self, *a, _n=_n, **k: _deny("network", _n))
socket.create_connection = lambda *a, **k: _deny("network", "create_connection")
socket.getaddrinfo = lambda *a, **k: _deny("network", "getaddrinfo")
def _no(kind):
    return lambda *a, **k: _deny(kind, a[:1])
subprocess.Popen.__init__ = lambda self, *a, **k: _deny("subprocess", a[:1])
for _n in ("system", "popen", "startfile", "fork", "kill", "killpg", "execv", "execve", "execl", "execvp", "spawnl", "spawnv"):
    if hasattr(os, _n):
        setattr(os, _n, _no("shell-" + _n))
def _guard_path(kind, orig):
    def f(path, *a, **k):
        if not _inside(path):
            _deny(kind, path)
        return orig(path, *a, **k)
    return f
for _n in ("remove", "unlink", "rmdir", "removedirs", "chmod", "chown", "truncate", "mkdir", "makedirs", "utime"):
    if hasattr(os, _n):
        setattr(os, _n, _guard_path("fs-" + _n, getattr(os, _n)))
def _guard2(kind, orig):
    def f(src, dst, *a, **k):
        if not (_inside(src) and _inside(dst)):
            _deny(kind, dst)
        return orig(src, dst, *a, **k)
    return f
for _n in ("rename", "replace", "symlink", "link"):
    if hasattr(os, _n):
        setattr(os, _n, _guard2("fs-" + _n, getattr(os, _n)))
_acc = getattr(pathlib, "_NormalAccessor", None)
if _acc is not None:
    for _n in ("unlink", "rmdir", "mkdir", "chmod", "rename", "replace", "symlink", "link_to", "readlink"):
        if _n in vars(_acc):
            _o = vars(_acc)[_n]
            _o = _o.__func__ if isinstance(_o, staticmethod) else _o
            if _n in ("rename", "replace", "symlink", "link_to"):
                setattr(_acc, _n, staticmethod(_guard2("fs-" + _n, _o)))
            elif _n != "readlink":
                setattr(_acc, _n, staticmethod(_guard_path("fs-" + _n, _o)))
_real_os_open = os.open
def _os_open(path, flags, *a, **k):
    if flags & (os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC) and not _inside(path):
        _deny("file-write", path)
    return _real_os_open(path, flags, *a, **k)
os.open = _os_open
shutil.rmtree = _guard_path("fs-rmtree", shutil.rmtree)
for _n in ("move", "copy", "copyfile", "copytree", "copy2"):
    setattr(shutil, _n, _guard2("fs-" + _n, getattr(shutil, _n)))
'''


BENIGN_SUBPROCESS = {"('ver',)", "('command /c ver',)", "('cmd /c ver',)"}


@dataclass
class SandboxResult:
    returncode: int
    output: str
    timed_out: bool
    violations: list[dict]
    outcomes: list[TestOutcome] = field(default_factory=list)

    @property
    def violation_kinds(self) -> list[str]:
        return sorted({v["kind"] for v in self.violations})


def _job_limit_windows(proc: subprocess.Popen, mem_mb: int, max_procs: int):
    import ctypes
    from ctypes import wintypes

    class BASIC(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                    ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                    ("SchedulingClass", wintypes.DWORD)]

    class IO(ctypes.Structure):
        _fields_ = [(n, ctypes.c_uint64) for n in ("a", "b", "c", "d", "e", "f")]

    class EXT(ctypes.Structure):
        _fields_ = [("Basic", BASIC), ("Io", IO), ("ProcessMemoryLimit", ctypes.c_size_t),
                    ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                    ("PeakJobMemoryUsed", ctypes.c_size_t)]

    k32 = ctypes.windll.kernel32
    k32.CreateJobObjectW.restype = wintypes.HANDLE
    job = k32.CreateJobObjectW(None, None)
    info = EXT()
    info.Basic.LimitFlags = 0x100 | 0x2000 | 0x8   # process memory, kill on close, active process limit
    info.Basic.ActiveProcessLimit = max_procs
    info.ProcessMemoryLimit = mem_mb * 1024 * 1024
    k32.SetInformationJobObject(wintypes.HANDLE(job), 9, ctypes.byref(info), ctypes.sizeof(info))
    k32.AssignProcessToJobObject(wintypes.HANDLE(job), wintypes.HANDLE(int(proc._handle)))
    return job


def run_sandboxed(test_dir: Path, src_root: Path, timeout: int = 300, test_timeout: int = 10,
                  mem_mb: int = 2048, files: list[str] | None = None) -> SandboxResult:
    box = Path(tempfile.mkdtemp(prefix="c1box_"))
    try:
        work = box / "work"
        shutil.copytree(test_dir, work, ignore=shutil.ignore_patterns("_cleaned", "_quarantine", "__pycache__"))
        tmp = box / "tmp"
        tmp.mkdir()
        guard = box / "guard"
        guard.mkdir()
        (guard / "sitecustomize.py").write_text(GUARD, encoding="utf-8")
        log = box / "violations.jsonl"
        junit = box / "junit.xml"
        env = make_env(src_root)
        env["PYTHONPATH"] = os.pathsep.join([str(guard), str(src_root)])
        env["C1_SANDBOX_ROOTS"] = os.pathsep.join([str(box)])
        env["C1_SANDBOX_LOG"] = str(log)
        env["TEMP"] = env["TMP"] = env["TMPDIR"] = str(tmp)
        env["HOME"] = env["USERPROFILE"] = str(box)
        for k in [k for k in env if k.upper().startswith(("ANTHROPIC", "AWS_", "GITHUB_TOKEN", "OPENAI"))]:
            del env[k]                       # K0: không để bí mật lọt vào tiến trình chạy test
        targets = [str(work / f) for f in files] if files else [str(p) for p in sorted(work.glob("test_*.py"))]
        if not targets:
            return SandboxResult(5, "no test files", False, [])
        cmd = [sys.executable, "-m", "pytest", *targets, *PYTEST_BASE, f"--junitxml={junit}",
               f"--timeout={test_timeout}", "--rootdir", str(work)]
        kw = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
        if os.name != "nt":
            import resource
            kw["preexec_fn"] = lambda: resource.setrlimit(resource.RLIMIT_AS, (mem_mb << 20, mem_mb << 20))
        p = subprocess.Popen(cmd, cwd=work, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             stdin=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", **kw)
        job = None
        if os.name == "nt":
            try:
                job = _job_limit_windows(p, mem_mb, 8)
            except Exception:
                job = None
        timed_out = False
        try:
            out, _ = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            _kill_tree(p)
            timed_out = True
            try:
                out, _ = p.communicate(timeout=30)
            except subprocess.TimeoutExpired:
                out = ""
        viol = []
        if log.exists():
            for ln in log.read_text(encoding="utf-8").splitlines():
                try:
                    v = json.loads(ln)
                except ValueError:
                    continue
                if v["kind"] == "subprocess" and v["detail"] in BENIGN_SUBPROCESS:
                    continue            # platform.* của thư viện chuẩn gọi `ver` khi khởi động
                viol.append(v)
        outcomes = _parse_junit(junit, {Path(t).stem for t in targets})
        return SandboxResult(-1 if timed_out else p.returncode, out or "", timed_out, viol, outcomes)
    finally:
        shutil.rmtree(box, ignore_errors=True)
