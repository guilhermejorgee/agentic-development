"""Resolve .specs/ paths relative to a project root.

The orchestrator is installed globally (under the skills folder) but always
operates on the *current project's* .specs/ tree. The project root defaults
to `cwd` and can be overridden via --root or the TLC_PROJECT_ROOT env var.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def project_root(explicit: str | None = None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    env = os.environ.get("TLC_PROJECT_ROOT")
    if env:
        return Path(env).resolve()
    return Path.cwd().resolve()


@dataclass(frozen=True)
class SpecPaths:
    root: Path

    @property
    def specs_dir(self) -> Path:
        return self.root / ".specs"

    @property
    def project_dir(self) -> Path:
        return self.specs_dir / "project"

    @property
    def project_md(self) -> Path:
        return self.project_dir / "PROJECT.md"

    @property
    def roadmap_md(self) -> Path:
        return self.project_dir / "ROADMAP.md"

    @property
    def state_md(self) -> Path:
        return self.project_dir / "STATE.md"

    @property
    def codebase_dir(self) -> Path:
        return self.specs_dir / "codebase"

    def codebase_file(self, name: str) -> Path:
        return self.codebase_dir / name

    @property
    def codebase_trace_dir(self) -> Path:
        return self.codebase_dir / ".trace"

    @property
    def codebase_trace_file(self) -> Path:
        return self.codebase_trace_dir / "map.jsonl"

    @property
    def features_dir(self) -> Path:
        return self.specs_dir / "features"

    @property
    def quick_dir(self) -> Path:
        return self.specs_dir / "quick"

    def feature_dir(self, slug: str) -> Path:
        return self.features_dir / slug

    def feature_spec(self, slug: str) -> Path:
        return self.feature_dir(slug) / "spec.md"

    def feature_design(self, slug: str) -> Path:
        return self.feature_dir(slug) / "design.md"

    def feature_tasks(self, slug: str) -> Path:
        return self.feature_dir(slug) / "tasks.md"

    def feature_context(self, slug: str) -> Path:
        return self.feature_dir(slug) / "context.md"

    def feature_trace_dir(self, slug: str) -> Path:
        return self.feature_dir(slug) / ".trace"

    def feature_trace(self, slug: str, name: str) -> Path:
        return self.feature_trace_dir(slug) / name

    def quick_task_dir(self, slug: str) -> Path:
        return self.quick_dir / slug

    def quick_task_md(self, slug: str) -> Path:
        return self.quick_task_dir(slug) / "TASK.md"


def resolve(explicit: str | None = None) -> SpecPaths:
    return SpecPaths(project_root(explicit))
