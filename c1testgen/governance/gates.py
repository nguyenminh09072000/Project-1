"""K4 + điều phối: áp dụng K2 (tĩnh), K1 (hộp cát), kiểm tra ổn định (3 lần), cổng chất lượng, K6 (truy vết)."""
from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from pathlib import Path

from .policy import analyze_source
from .provenance import read_stamp
from .sandbox import run_sandboxed

THRESHOLDS = dict(line=0.90, mutation=0.80, max_no_assert=0.05, max_xfail=0.05, max_dup=0.10, flaky_runs=3)


@dataclass
class GateReport:
    files: int = 0
    tests: int = 0
    quarantined: list[str] = field(default_factory=list)      # K2 / cú pháp
    violations: list[str] = field(default_factory=list)       # K1 hành vi bị chặn khi chạy
    flaky: list[str] = field(default_factory=list)            # K4 kết quả đổi giữa các lần chạy
    failing: list[str] = field(default_factory=list)
    unstamped: list[str] = field(default_factory=list)        # K6
    no_assert_share: float = 0.0
    xfail_share: float = 0.0
    dup_share: float = 0.0
    passed_all_gates: bool = False
    reasons: list[str] = field(default_factory=list)


def quality_gate(line: float, mutation: float, t: dict = THRESHOLDS) -> list[str]:
    reasons = []
    if line < t["line"]:
        reasons.append(f"line {line:.3f} < {t['line']}")
    if mutation < t["mutation"]:
        reasons.append(f"mutation {mutation:.3f} < {t['mutation']}")
    return reasons


def govern_suite(test_dir: Path, src_root: Path, require_stamp: bool = True, t: dict = THRESHOLDS,
                 quarantine: bool = True, sandbox_timeout: int = 300) -> GateReport:
    rep = GateReport()
    files = sorted(test_dir.glob("test_*.py"))
    rep.files = len(files)
    n_no_assert = n_xfail = n_dup = 0
    for f in files:
        r = analyze_source(f.read_text(encoding="utf-8", errors="replace"))
        rep.tests += r.tests
        n_no_assert += r.no_assert_tests; n_xfail += r.xfail_tests; n_dup += r.duplicate_tests
        if r.blocked:
            rep.quarantined.append(f"{f.name}: " + (r.syntax_error or ",".join(sorted({x.rule for x in r.findings if x.severity == 'block'}))))
            if quarantine:
                q = test_dir / "_quarantine"
                q.mkdir(exist_ok=True)
                shutil.move(str(f), str(q / f.name))
        elif require_stamp and read_stamp(f) is None:
            rep.unstamped.append(f.name)
    if rep.tests:
        rep.no_assert_share, rep.xfail_share, rep.dup_share = n_no_assert / rep.tests, n_xfail / rep.tests, n_dup / rep.tests
    status: dict[str, set[str]] = {}
    kinds: set[str] = set()
    for _ in range(t["flaky_runs"]):
        res = run_sandboxed(test_dir, src_root, timeout=sandbox_timeout)
        kinds.update(res.violation_kinds)
        for o in res.outcomes:
            status.setdefault(o.nodeid, set()).add(o.status)
    rep.violations = sorted(kinds)
    rep.flaky = sorted(k for k, v in status.items() if len(v) > 1)
    rep.failing = sorted(k for k, v in status.items() if v <= {"failed", "error"})
    if rep.quarantined: rep.reasons.append(f"{len(rep.quarantined)} file bị cách ly")
    if rep.violations: rep.reasons.append("hành vi bị chặn: " + ",".join(rep.violations))
    if rep.flaky: rep.reasons.append(f"{len(rep.flaky)} test chập chờn")
    if rep.failing: rep.reasons.append(f"{len(rep.failing)} test fail")
    if rep.unstamped: rep.reasons.append(f"{len(rep.unstamped)} file thiếu truy vết")
    if rep.no_assert_share > t["max_no_assert"]: rep.reasons.append(f"no-assert {rep.no_assert_share:.2f}")
    if rep.xfail_share > t["max_xfail"]: rep.reasons.append(f"xfail {rep.xfail_share:.2f}")
    if rep.dup_share > t["max_dup"]: rep.reasons.append(f"trùng {rep.dup_share:.2f}")
    rep.passed_all_gates = not rep.reasons
    return rep
