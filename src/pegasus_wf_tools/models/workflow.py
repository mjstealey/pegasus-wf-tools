"""Workflow and job models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class FileRef:
    """A file reference used by a job."""

    lfn: str
    link_type: str  # input, output, inout, checkpoint, none
    stage_out: bool = False
    register_replica: bool = False
    optional: bool = False
    size: str | None = None

    @property
    def is_input(self) -> bool:
        return self.link_type in ("input", "inout")

    @property
    def is_output(self) -> bool:
        return self.link_type in ("output", "inout")


@dataclass
class Job:
    """A job (computation) in a workflow."""

    id: str
    name: str
    job_type: str = "job"  # job, condorWorkflow, pegasusWorkflow
    namespace: str | None = None
    version: str | None = None
    node_label: str | None = None
    arguments: list[str | int | float] = field(default_factory=list)
    uses: list[FileRef] = field(default_factory=list)
    stdin: str | None = None
    stdout: str | None = None
    stderr: str | None = None
    profiles: dict[str, dict[str, Any]] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def transformation_key(self) -> str:
        """Canonical transformation identifier: namespace::name:version."""
        parts = []
        if self.namespace:
            parts.append(f"{self.namespace}::")
        parts.append(self.name)
        if self.version:
            parts.append(f":{self.version}")
        return "".join(parts)

    @property
    def inputs(self) -> list[FileRef]:
        return [u for u in self.uses if u.is_input]

    @property
    def outputs(self) -> list[FileRef]:
        return [u for u in self.uses if u.is_output]


@dataclass
class JobDependency:
    """An explicit parent-child dependency."""

    parent_id: str
    children_ids: list[str] = field(default_factory=list)


@dataclass
class Workflow:
    """A complete Pegasus workflow definition."""

    name: str
    pegasus_version: str
    jobs: list[Job] = field(default_factory=list)
    job_dependencies: list[JobDependency] = field(default_factory=list)
    profiles: dict[str, dict[str, Any]] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    version: str | None = None

    def job_by_id(self, job_id: str) -> Job | None:
        """Look up a job by its ID."""
        for job in self.jobs:
            if job.id == job_id:
                return job
        return None

    @property
    def job_ids(self) -> set[str]:
        return {j.id for j in self.jobs}

    @property
    def all_inputs(self) -> set[str]:
        """All input LFNs across all jobs."""
        return {f.lfn for j in self.jobs for f in j.inputs}

    @property
    def all_outputs(self) -> set[str]:
        """All output LFNs across all jobs."""
        return {f.lfn for j in self.jobs for f in j.outputs}

    @property
    def transformation_names(self) -> set[str]:
        """Set of unique transformation keys used by jobs."""
        return {j.transformation_key for j in self.jobs}
