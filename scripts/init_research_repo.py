#!/usr/bin/env python3
"""Scaffold a governed empirical AI research repository.

Creates the standard directory layout separating locked evaluation/environment
governance (Architect/Auditor agent) from method iteration (Experiment Runner
agent), along with starter AGENTS.md, EXPERIMENT_PLAN.md, and ledger schema.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

LEDGER_SCHEMA_CODE = '''"""Locked manifest and per-task ledger schema for traceable experiments.

Do NOT modify from an Experiment Runner agent. Any change here updates
`eval_code_sha256` and requires re-running all compared baselines under the
new protocol lock.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from pathlib import Path
from typing import Any


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_directory(directory: Path, suffixes: tuple[str, ...] = (".py",)) -> str:
    """Deterministic SHA-256 over all tracked source files in a locked directory."""
    h = hashlib.sha256()
    files = sorted(
        p for p in directory.rglob("*")
        if p.is_file() and p.suffix in suffixes and "__pycache__" not in p.parts
    )
    for file_path in files:
        rel = file_path.relative_to(directory).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\\0")
        h.update(file_path.read_bytes())
        h.update(b"\\0")
    return h.hexdigest()


def sha256_task_list(task_ids: list[str]) -> str:
    payload = "\\n".join(task_ids).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


@dataclasses.dataclass(frozen=True)
class RunManifest:
    run_id: str
    method: str
    git_commit: str
    model_identifier: str
    dtype: str
    seed: int
    split_name: str
    eval_code_sha256: str
    task_list_sha256: str
    weight_sha256: str = ""
    extra: dict[str, Any] = dataclasses.field(default_factory=dict)

    def write(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(dataclasses.asdict(self), indent=2, sort_keys=True) + "\\n",
            encoding="utf-8",
        )


@dataclasses.dataclass(frozen=True)
class TaskLedgerEntry:
    task_id: str
    success: bool
    env_steps: int
    aux_steps: int = 0
    rejected_steps: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    wall_clock_sec: float = 0.0
    tp_interceptions: int = 0
    fp_interceptions: int = 0
    fn_interceptions: int = 0
    input_hash: str = ""
    fallback_count: int = 0
    notes: str = ""

    def to_json_line(self) -> str:
        return json.dumps(dataclasses.asdict(self), sort_keys=True)
'''


def scaffold_repo(target_dir: Path, project_name: str, force: bool = False) -> None:
    skill_root = Path(__file__).resolve().parent.parent
    templates_dir = skill_root / "templates"

    if target_dir.exists() and any(target_dir.iterdir()) and not force:
        raise SystemExit(
            f"Target directory {target_dir} is not empty. Pass --force to write into it."
        )

    subdirs = [
        "docs",
        "src/envs",
        "src/eval",
        "src/baselines",
        "src/methods",
        "configs",
        "runs",
        "analysis",
        "paper",
    ]
    for rel in subdirs:
        (target_dir / rel).mkdir(parents=True, exist_ok=True)

    # Create package markers
    for pkg in ["src", "src/envs", "src/eval", "src/baselines", "src/methods"]:
        init_file = target_dir / pkg / "__init__.py"
        if not init_file.exists():
            init_file.write_text("", encoding="utf-8")

    # Copy governance & experiment plan templates
    shutil.copy2(templates_dir / "AGENTS.md", target_dir / "AGENTS.md")
    shutil.copy2(
        templates_dir / "EXPERIMENT_PLAN.md",
        target_dir / "docs" / "EXPERIMENT_PLAN.md",
    )

    # Write locked ledger schema
    (target_dir / "src" / "eval" / "ledger_schema.py").write_text(
        LEDGER_SCHEMA_CODE, encoding="utf-8"
    )

    # Write starter split files & .gitignore
    (target_dir / "configs" / "dev_ids.txt").write_text(
        "# List one dev task_id per line (used for Phase 0-2 iteration ONLY)\n",
        encoding="utf-8",
    )
    (target_dir / "configs" / "blind_ids.txt").write_text(
        "# List one held-out blind task_id per line (touch ONLY after freeze tag)\n",
        encoding="utf-8",
    )
    (target_dir / ".gitignore").write_text(
        "__pycache__/\n*.py[cod]\n.venv/\nvenv/\n.DS_Store\n*.log\nruns/\n",
        encoding="utf-8",
    )
    (target_dir / "README.md").write_text(
        f"# {project_name}\n\n"
        "Scaffolded with `rigorous-ai-research`.\n\n"
        "- See `AGENTS.md` for multi-agent directory locks and anti-cheating rules.\n"
        "- See `docs/EXPERIMENT_PLAN.md` for the information contract, competing "
        "baselines, L1–L4 metrics, and evidence map.\n",
        encoding="utf-8",
    )

    print(f"Initialized governed research repository at: {target_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scaffold a governed empirical AI research repository."
    )
    parser.add_argument("target_dir", type=Path, help="Destination directory path")
    parser.add_argument(
        "--project-name",
        type=str,
        default=None,
        help="Project title for README.md (defaults to directory name)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow writing into an existing non-empty directory",
    )
    args = parser.parse_args()
    name = args.project_name or args.target_dir.resolve().name
    scaffold_repo(args.target_dir.resolve(), name, force=args.force)


if __name__ == "__main__":
    main()
