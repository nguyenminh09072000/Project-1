"""Load config.yaml into simple dataclasses."""
from __future__ import annotations

import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent


@dataclass
class Project:
    name: str
    dist: str
    packages: list[str]
    modules: list[str]


@dataclass
class ModuleTarget:
    project: Project
    module: str            # dotted name, e.g. string_utils.validation
    src_root: Path         # directory to put on PYTHONPATH

    @property
    def module_id(self) -> str:
        return self.module

    @property
    def rel_path(self) -> Path:
        """Path of the module file relative to src_root."""
        parts = self.module.split(".")
        as_file = Path(*parts).with_suffix(".py")
        if (self.src_root / as_file).exists():
            return as_file
        return Path(*parts) / "__init__.py"

    @property
    def file(self) -> Path:
        return self.src_root / self.rel_path


@dataclass
class Config:
    raw: dict[str, Any]
    benchmarks_dir: Path
    results_dir: Path
    work_dir: Path
    projects: list[Project]
    llm: dict[str, Any] = field(default_factory=dict)
    pynguin: dict[str, Any] = field(default_factory=dict)
    evaluation: dict[str, Any] = field(default_factory=dict)
    pricing: dict[str, Any] = field(default_factory=dict)

    def targets(self, only: list[str] | None = None) -> list[ModuleTarget]:
        out = []
        for p in self.projects:
            for m in p.modules:
                if only and m not in only and p.name not in only:
                    continue
                out.append(ModuleTarget(p, m, self.benchmarks_dir / p.name))
        return out


def load_config(path: str | Path | None = None) -> Config:
    path = Path(path) if path else ROOT / "config.yaml"
    base = path.resolve().parent
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    paths = raw.get("paths", {})
    work = paths.get("work_dir")
    work_dir = Path(work) if work else Path(tempfile.gettempdir()) / "c1testgen_work"
    if not work_dir.is_absolute():
        work_dir = base / work_dir
    return Config(
        raw=raw,
        benchmarks_dir=(base / paths.get("benchmarks_dir", "benchmarks/src")).resolve(),
        results_dir=(base / paths.get("results_dir", "results")).resolve(),
        work_dir=work_dir.resolve(),
        projects=[Project(**p) for p in raw.get("projects", [])],
        llm=raw.get("llm", {}),
        pynguin=raw.get("pynguin", {}),
        evaluation=raw.get("evaluation", {}),
        pricing=raw.get("pricing", {}),
    )
