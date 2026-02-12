"""Catalog models: transformation, site, replica, container."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class TransformationSite:
    """A site entry for a transformation."""

    name: str
    pfn: str
    site_type: str  # stageable or installed
    arch: str | None = None
    os_type: str | None = None
    os_release: str | None = None
    os_version: str | None = None
    container: str | None = None
    bypass: bool = False
    profiles: dict[str, dict[str, Any]] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Transformation:
    """A transformation (executable) in the transformation catalog."""

    name: str
    namespace: str | None = None
    version: str | None = None
    sites: list[TransformationSite] = field(default_factory=list)
    requires: list[str] = field(default_factory=list)
    profiles: dict[str, dict[str, Any]] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    checksum: dict[str, str] = field(default_factory=dict)

    @property
    def key(self) -> str:
        """Canonical key: namespace::name:version."""
        parts = []
        if self.namespace:
            parts.append(f"{self.namespace}::")
        parts.append(self.name)
        if self.version:
            parts.append(f":{self.version}")
        return "".join(parts)

    @property
    def site_names(self) -> set[str]:
        return {s.name for s in self.sites}


@dataclass
class TransformationCatalog:
    """The transformation catalog."""

    pegasus_version: str | None = None
    transformations: list[Transformation] = field(default_factory=list)
    containers: list[Container] = field(default_factory=list)

    def lookup(self, key: str) -> Transformation | None:
        """Find a transformation by its canonical key."""
        for t in self.transformations:
            if t.key == key:
                return t
        # Also try matching by name only
        for t in self.transformations:
            if t.name == key:
                return t
        return None

    @property
    def transformation_keys(self) -> set[str]:
        return {t.key for t in self.transformations}

    @property
    def container_names(self) -> set[str]:
        return {c.name for c in self.containers}


@dataclass
class ReplicaPFN:
    """A physical file name entry for a replica."""

    site: str
    pfn: str


@dataclass
class Replica:
    """A replica entry in the replica catalog."""

    lfn: str
    pfns: list[ReplicaPFN] = field(default_factory=list)
    regex: bool = False
    checksum: dict[str, str] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ReplicaCatalog:
    """The replica catalog."""

    pegasus_version: str | None = None
    replicas: list[Replica] = field(default_factory=list)

    def lookup(self, lfn: str) -> Replica | None:
        for r in self.replicas:
            if r.lfn == lfn:
                return r
        return None

    @property
    def lfns(self) -> set[str]:
        return {r.lfn for r in self.replicas}


@dataclass
class FileServer:
    """A file server entry for a directory."""

    url: str
    operation: str = "all"


@dataclass
class Directory:
    """A directory entry for a site."""

    dir_type: str  # sharedScratch, sharedStorage, localScratch, localStorage
    file_servers: list[FileServer] = field(default_factory=list)
    path: str | None = None
    shared_file_system: bool = False


@dataclass
class Grid:
    """A grid entry for a site."""

    grid_type: str
    contact: str
    scheduler: str
    jobtype: str | None = None


@dataclass
class Site:
    """A site entry in the site catalog."""

    name: str
    arch: str | None = None
    os_type: str | None = None
    os_release: str | None = None
    os_version: str | None = None
    directories: list[Directory] = field(default_factory=list)
    grids: list[Grid] = field(default_factory=list)
    profiles: dict[str, dict[str, Any]] = field(default_factory=dict)


@dataclass
class SiteCatalog:
    """The site catalog."""

    pegasus_version: str | None = None
    sites: list[Site] = field(default_factory=list)

    def lookup(self, name: str) -> Site | None:
        for s in self.sites:
            if s.name == name:
                return s
        return None

    @property
    def site_names(self) -> set[str]:
        return {s.name for s in self.sites}


@dataclass
class Container:
    """A container entry in the transformation catalog."""

    name: str
    container_type: str  # docker, singularity, shifter
    image: str
    image_site: str | None = None
    mounts: list[str] = field(default_factory=list)
    bypass: bool = False
    checksum: dict[str, str] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    profiles: dict[str, dict[str, Any]] = field(default_factory=dict)
