"""Download the open-source benchmark projects (pinned versions) from PyPI.

Only the importable package directories are kept, under
``benchmarks/src/<project>/<package>/``. Tests shipped with the projects are
deliberately *not* used, so that no tool sees developer-written tests.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

from .config import Config, Project


def _extract(archive: Path, dest: Path) -> None:
    if archive.suffix in {".whl", ".zip"}:
        with zipfile.ZipFile(archive) as z:
            z.extractall(dest)
    else:
        with tarfile.open(archive) as t:
            t.extractall(dest, filter="data")


def _find_package(root: Path, pkg: str) -> Path | None:
    candidates = [p for p in root.rglob("__init__.py") if p.parent.name == pkg]
    # prefer the shallowest match (skip copies inside tests/docs)
    candidates.sort(key=lambda p: len(p.parts))
    return candidates[0].parent if candidates else None


def setup_project(project: Project, cfg: Config, force: bool = False) -> Path:
    dest = cfg.benchmarks_dir / project.name
    if dest.exists() and not force and all((dest / p).exists() for p in project.packages):
        print(f"[setup] {project.name}: already present")
        return dest
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        dl = tmp / "dl"
        cmd = [sys.executable, "-m", "pip", "download", project.dist, "--no-deps",
               "--disable-pip-version-check", "-q", "-d", str(dl)]
        print(f"[setup] downloading {project.dist}")
        subprocess.run(cmd, check=True)
        archives = list(dl.iterdir())
        if not archives:
            raise RuntimeError(f"nothing downloaded for {project.dist}")
        ex = tmp / "ex"
        _extract(archives[0], ex)
        if dest.exists():
            shutil.rmtree(dest)
        dest.mkdir(parents=True)
        for pkg in project.packages:
            src = _find_package(ex, pkg)
            if src is None:
                raise RuntimeError(f"package {pkg} not found in {archives[0].name}")
            shutil.copytree(src, dest / pkg, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "tests"))
    (dest / "SOURCE.txt").write_text(f"{project.dist}\n", encoding="utf-8")
    print(f"[setup] {project.name} -> {dest}")
    return dest


def setup_all(cfg: Config, force: bool = False) -> None:
    for p in cfg.projects:
        setup_project(p, cfg, force)
    for t in cfg.targets():
        if not t.file.exists():
            raise FileNotFoundError(f"module file missing: {t.file}")
        loc = sum(1 for _ in t.file.open(encoding="utf-8"))
        print(f"[setup]   {t.module:35s} {loc:5d} lines")
