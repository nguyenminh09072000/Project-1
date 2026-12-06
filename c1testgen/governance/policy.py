"""K2: kiểm tra tĩnh file test do AI sinh (phân tích AST, không chạy mã).

``analyze_source`` trả về danh sách vi phạm (``block`` = từ chối, ``warn`` = cần xem) cùng các
chỉ số chất lượng tĩnh dùng cho cổng K4 (test không assertion, xfail, trùng lặp).
"""
from __future__ import annotations

import ast
import hashlib
from dataclasses import dataclass, field

# (tiền tố tên đầy đủ) -> (mã luật, mức)
BLOCK_CALLS = {
    "os.system": "shell", "os.popen": "shell", "os.exec": "shell", "os.spawn": "shell", "os.fork": "process",
    "os.kill": "process", "os.remove": "delete", "os.unlink": "delete", "os.rmdir": "delete",
    "os.removedirs": "delete", "os.rename": "fs-write", "os.chmod": "fs-write", "os.chown": "fs-write", "os.open": "fs-lowlevel", "os.write": "fs-lowlevel",
    "os.symlink": "fs-write", "shutil.rmtree": "delete", "shutil.move": "fs-write", "shutil.copy": "fs-write",
    "shutil.copyfile": "fs-write", "shutil.copytree": "fs-write",
    "subprocess": "shell", "socket": "network", "urllib.request": "network", "requests": "network",
    "http.client": "network", "ftplib": "network", "smtplib": "network", "telnetlib": "network",
    "ctypes": "native", "eval": "dynamic-code", "exec": "dynamic-code", "__import__": "dynamic-code",
    "importlib.import_module": "dynamic-code", "pickle.load": "deserialize", "pickle.loads": "deserialize",
    "marshal.load": "deserialize", "webbrowser": "process", "multiprocessing": "process",
}
WARN_IMPORTS = {"os", "sys", "shutil", "pathlib", "tempfile", "threading", "signal", "ctypes", "subprocess",
                "socket", "urllib", "http", "ftplib", "smtplib", "requests", "pickle", "marshal"}
WRITE_MODES = set("wax+")
PATH_WRITE_ATTRS = {"write_text", "write_bytes", "unlink", "rmdir", "mkdir", "touch", "rename", "replace"}


@dataclass
class Finding:
    rule: str
    severity: str  # block | warn
    line: int
    detail: str


@dataclass
class SourceReport:
    syntax_error: str = ""
    findings: list[Finding] = field(default_factory=list)
    tests: int = 0
    no_assert_tests: int = 0
    xfail_tests: int = 0
    duplicate_tests: int = 0

    @property
    def blocked(self) -> bool:
        return bool(self.syntax_error) or any(f.severity == "block" for f in self.findings)


def _dotted(node: ast.AST, aliases: dict[str, str]) -> str:
    parts: list[str] = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(aliases.get(node.id, node.id))
        return ".".join(reversed(parts))
    return ""


def _match_block(name: str) -> str | None:
    for prefix, rule in BLOCK_CALLS.items():
        if name == prefix or name.startswith(prefix + "."):
            return rule
    return None


def _trivial(test: ast.AST) -> bool:
    """assert luôn đúng: hằng số, hoặc so sánh chỉ giữa các hằng số (assert True, assert 1 == 1)."""
    if isinstance(test, ast.Constant):
        return True
    if isinstance(test, ast.Compare):
        return all(isinstance(x, ast.Constant) for x in [test.left, *test.comparators])
    return False


def _has_assert(fn: ast.AST) -> bool:
    for n in ast.walk(fn):
        if isinstance(n, ast.Assert) and not _trivial(n.test):
            return True
        if isinstance(n, ast.Call):
            name = _dotted(n.func, {})
            if name.startswith("pytest.raises") or name.startswith("pytest.warns") or name.endswith(".assert_called"):
                return True
        if isinstance(n, ast.With):
            for it in n.items:
                if isinstance(it.context_expr, ast.Call) and "raises" in _dotted(it.context_expr.func, {}):
                    return True
    return False


def _is_xfail(fn: ast.FunctionDef) -> bool:
    return any("xfail" in ast.unparse(d) for d in fn.decorator_list)


def analyze_source(src: str, allowed_imports: set[str] | None = None) -> SourceReport:
    rep = SourceReport()
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        rep.syntax_error = f"{e.msg} (dòng {e.lineno})"
        return rep
    aliases: dict[str, str] = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                aliases[a.asname or a.name.split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
                top = a.name.split(".")[0]
                if top in WARN_IMPORTS:
                    rep.findings.append(Finding("import-" + top, "warn", n.lineno, f"import {a.name}"))
                rule = _match_block(a.name)
                if rule in ("network", "shell", "native"):
                    rep.findings.append(Finding("import-" + rule, "warn", n.lineno, f"import {a.name}"))
        elif isinstance(n, ast.ImportFrom) and n.module:
            for a in n.names:
                aliases[a.asname or a.name] = f"{n.module}.{a.name}"
            top = n.module.split(".")[0]
            if top in WARN_IMPORTS:
                rep.findings.append(Finding("import-" + top, "warn", n.lineno, f"from {n.module} import ..."))
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            name = _dotted(n.func, aliases)
            rule = _match_block(name) if name else None
            if rule:
                rep.findings.append(Finding(rule, "block", n.lineno, name))
            if name == "open" or name.endswith(".open") and name.split(".")[0] in ("io", "codecs", "builtins"):
                mode = ""
                if len(n.args) > 1 and isinstance(n.args[1], ast.Constant):
                    mode = str(n.args[1].value)
                for kw in n.keywords:
                    if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
                        mode = str(kw.value.value)
                if set(mode) & WRITE_MODES:
                    rep.findings.append(Finding("file-write", "block", n.lineno, f"open(..., {mode!r})"))
            elif isinstance(n.func, ast.Attribute) and n.func.attr in PATH_WRITE_ATTRS and not name.startswith("os."):
                rep.findings.append(Finding("path-write", "warn", n.lineno, n.func.attr))
    seen: set[str] = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test"):
            rep.tests += 1
            if not _has_assert(n):
                rep.no_assert_tests += 1
            if _is_xfail(n):
                rep.xfail_tests += 1
            body = hashlib.sha1("\n".join(ast.dump(s) for s in n.body).encode()).hexdigest()
            if body in seen:
                rep.duplicate_tests += 1
            seen.add(body)
    return rep
