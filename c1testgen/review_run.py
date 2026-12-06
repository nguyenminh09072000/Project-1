"""P3/P4: chạy model chấm (K5) với ngân sách lượt gọi.

    python -m c1testgen.review_run calibrate --max-calls 8   # tập có nhãn từ thí nghiệm bug
    python -m c1testgen.review_run apply --max-calls 8       # áp dụng cho bộ test chính (llm_cov, pynguin)
Thoát mã 75 khi hết hạn mức. Kết quả lưu từng lô nên chạy lại sẽ bỏ qua phần đã xong.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

from .config import ROOT, load_config
from .governance.review import extract_tests, review_batch, spec_text
from .llm_cli import CliClient, QuotaExceeded

OUT = ROOT / "results_v3" / "review"
BATCH = 24
SEED = 4242


def _client(cfg, name: str):
    OUT.mkdir(parents=True, exist_ok=True)
    return CliClient(cfg.llm, cfg.pricing, OUT / f"{name}_calls.jsonl")


def _calib_items() -> dict[str, list[dict]]:
    """module -> danh sách {id, label, src, key} từ các bộ bug đã chấm (bugs_tests.json)."""
    items: dict[str, dict[tuple, dict]] = {}
    rng = random.Random(SEED)
    for setdir in sorted((ROOT / "results_v3" / "sets").glob("*")):
        f = setdir / "bugs_tests.json"
        if not f.exists():
            continue
        for rec in json.loads(f.read_text(encoding="utf-8")):
            if not rec["tool"].startswith("llm"):
                continue
            suite = setdir / "bugs" / "tests" / f"rep{rec['rep']}" / rec["tool"] / rec["module"]
            tests: dict[str, str] = {}
            for tf in sorted(suite.glob("test_*.py")):
                tests.update(extract_tests(tf))
            for lab, names in (("incorrect", rec["enshrining"]), ("correct", rec["detecting"])):
                for nid in names:
                    base = nid.split("::")[-1].split("[")[0]
                    if base in tests:
                        key = (setdir.name, rec["rep"], rec["tool"], rec["module"], base)
                        items.setdefault(rec["module"], {})[key] = dict(
                            id=f"{rec['tool']}|{setdir.name}|r{rec['rep']}|{base}", label=lab, src=tests[base],
                            set=setdir.name, tool=rec["tool"], bug_source=str(setdir / "bugs" / "sources" / rec["module"]))
    out = {}
    for m, d in items.items():
        lst = list(d.values())
        # một test có thể vừa "correct" vừa "incorrect" với các bug khác nhau: bỏ để nhãn rõ ràng
        count: dict[str, set] = {}
        for it in lst:
            count.setdefault(it["id"], set()).add(it["label"])
        lst = [it for it in lst if len(count[it["id"]]) == 1]
        rng.shuffle(lst)
        out[m] = lst
    return out


def _spec_of(cfg, module: str) -> str:
    t = cfg.targets([module])[0]
    return spec_text(t.file.read_text(encoding="utf-8"))


def calibrate(cfg, max_calls: int) -> int:
    cli = _client(cfg, "calibrate")
    store = OUT / "calibration.jsonl"
    done = {json.loads(l)["id"] for l in store.read_text(encoding="utf-8").splitlines()} if store.exists() else set()
    calls = 0
    items = _calib_items()
    try:
        for module, lst in sorted(items.items()):
            pos = [i for i in lst if i["label"] == "correct" and i["id"] not in done][:BATCH // 2]
            neg = [i for i in lst if i["label"] == "incorrect" and i["id"] not in done][:BATCH // 2]
            batch = pos + neg
            if len(batch) < 4:
                continue
            if calls >= max_calls:
                print("[review] đạt trần lượt gọi của lô")
                return 0
            random.Random(SEED).shuffle(batch)
            ids = {f"t{k}": it for k, it in enumerate(batch)}
            res = review_batch(cli, _spec_of(cfg, module), {k: it["src"] for k, it in ids.items()}, "calibrate")
            calls += 1
            with store.open("a", encoding="utf-8") as f:
                for k, it in ids.items():
                    v = res.get(k, {"verdict": "missing", "reason": ""})
                    f.write(json.dumps(dict(id=it["id"], module=module, label=it["label"], verdict=v["verdict"],
                                            reason=v.get("reason", ""), tool=it["tool"], set=it["set"]), ensure_ascii=False) + "\n")
            print(f"[review] calibrate {module}: {len(res)}/{len(ids)} có phán quyết")
    except QuotaExceeded as e:
        print("[review] HẾT HẠN MỨC", str(e)[:200])
        return 75
    return 0


def apply(cfg, max_calls: int, per_module: int = 24) -> int:
    cli = _client(cfg, "apply")
    store = OUT / "applied.jsonl"
    done = set()
    if store.exists():
        done = {(r["tool"], r["module"]) for r in map(json.loads, store.read_text(encoding="utf-8").splitlines())}
    calls = 0
    try:
        for tool, rel in (("llm_cov", "results_v2/tests/rep0/llm_cov"), ("pynguin", "results_v2/tests/rep0/pynguin")):
            for t in cfg.targets():
                if (tool, t.module) in done:
                    continue
                d = ROOT / rel / t.module
                tests: dict[str, str] = {}
                for tf in sorted(d.glob("test_*.py")):
                    tests.update(extract_tests(tf))
                if not tests:
                    continue
                names = sorted(tests)
                random.Random(SEED).shuffle(names)
                pick = {f"t{k}": n for k, n in enumerate(names[:per_module])}
                if calls >= max_calls:
                    print("[review] đạt trần lượt gọi của lô")
                    return 0
                res = review_batch(cli, _spec_of(cfg, t.module), {k: tests[n] for k, n in pick.items()}, "apply")
                calls += 1
                with store.open("a", encoding="utf-8") as f:
                    for k, n in pick.items():
                        v = res.get(k, {"verdict": "missing", "reason": ""})
                        f.write(json.dumps(dict(tool=tool, module=t.module, test=n, verdict=v["verdict"],
                                                reason=v.get("reason", ""), population=len(tests)), ensure_ascii=False) + "\n")
                print(f"[review] apply {tool} {t.module}: {len(res)}/{len(pick)}")
    except QuotaExceeded as e:
        print("[review] HẾT HẠN MỨC", str(e)[:200])
        return 75
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["calibrate", "apply"])
    ap.add_argument("--config", default="config_v2.yaml")
    ap.add_argument("--max-calls", type=int, default=8)
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    return calibrate(cfg, a.max_calls) if a.cmd == "calibrate" else apply(cfg, a.max_calls)


if __name__ == "__main__":
    sys.exit(main())
