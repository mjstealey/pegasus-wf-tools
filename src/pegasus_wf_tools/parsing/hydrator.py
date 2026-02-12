"""Convert raw YAML dicts into internal model objects."""

from __future__ import annotations

from typing import Any

from pegasus_wf_tools.models.workflow import FileRef, Job, JobDependency, Workflow
from pegasus_wf_tools.models.catalog import (
    Container,
    Directory,
    FileServer,
    Grid,
    Replica,
    ReplicaCatalog,
    ReplicaPFN,
    Site,
    SiteCatalog,
    Transformation,
    TransformationCatalog,
    TransformationSite,
)


def hydrate_workflow(data: dict[str, Any]) -> Workflow:
    """Convert a raw workflow dict to a Workflow model."""
    jobs = [_hydrate_job(j) for j in data.get("jobs", [])]
    deps = [_hydrate_dependency(d) for d in data.get("jobDependencies", [])]
    return Workflow(
        name=data.get("name", ""),
        pegasus_version=data.get("pegasus", ""),
        jobs=jobs,
        job_dependencies=deps,
        profiles=data.get("profiles", {}),
        metadata=_extract_metadata(data),
        version=data.get("version"),
    )


def _hydrate_job(data: dict[str, Any]) -> Job:
    """Convert a raw job dict to a Job model."""
    uses = [_hydrate_file_ref(u) for u in data.get("uses", [])]
    return Job(
        id=data.get("id", f"_unnamed_{id(data)}"),
        name=data.get("name", data.get("file", "")),
        job_type=data.get("type", "job"),
        namespace=data.get("namespace"),
        version=data.get("version"),
        node_label=data.get("nodeLabel"),
        arguments=data.get("arguments", []),
        uses=uses,
        stdin=data.get("stdin"),
        stdout=data.get("stdout"),
        stderr=data.get("stderr"),
        profiles=data.get("profiles", {}),
        metadata=data.get("metadata", {}),
    )


def _hydrate_file_ref(data: dict[str, Any]) -> FileRef:
    """Convert a raw use dict to a FileRef model."""
    return FileRef(
        lfn=data["lfn"],
        link_type=data.get("type", "none"),
        stage_out=data.get("stageOut", False),
        register_replica=data.get("registerReplica", False),
        optional=data.get("optional", False),
        size=data.get("size"),
    )


def _hydrate_dependency(data: dict[str, Any]) -> JobDependency:
    """Convert a raw dependency dict to a JobDependency model."""
    return JobDependency(
        parent_id=data["id"],
        children_ids=data.get("children", []),
    )


def hydrate_transformation_catalog(data: dict[str, Any]) -> TransformationCatalog:
    """Convert a raw transformation catalog dict to a TransformationCatalog model."""
    transformations = [
        _hydrate_transformation(t) for t in data.get("transformations", [])
    ]
    containers = [_hydrate_container(c) for c in data.get("containers", [])]
    return TransformationCatalog(
        pegasus_version=data.get("pegasus"),
        transformations=transformations,
        containers=containers,
    )


def _hydrate_transformation(data: dict[str, Any]) -> Transformation:
    """Convert a raw transformation dict to a Transformation model."""
    sites = [_hydrate_transformation_site(s) for s in data.get("sites", [])]
    return Transformation(
        name=data["name"],
        namespace=data.get("namespace"),
        version=data.get("version"),
        sites=sites,
        requires=data.get("requires", []),
        profiles=data.get("profiles", {}),
        metadata=data.get("metadata", {}),
        checksum=data.get("checksum", {}),
    )


def _hydrate_transformation_site(data: dict[str, Any]) -> TransformationSite:
    """Convert a raw transformation site dict to a TransformationSite model."""
    return TransformationSite(
        name=data["name"],
        pfn=data["pfn"],
        site_type=data["type"],
        arch=data.get("arch"),
        os_type=data.get("os.type"),
        os_release=data.get("os.release"),
        os_version=data.get("os.version"),
        container=data.get("container"),
        bypass=data.get("bypass", False),
        profiles=data.get("profiles", {}),
        metadata=data.get("metadata", {}),
    )


def _hydrate_container(data: dict[str, Any]) -> Container:
    """Convert a raw container dict to a Container model."""
    return Container(
        name=data["name"],
        container_type=data["type"],
        image=data["image"],
        image_site=data.get("image.site"),
        mounts=data.get("mounts", []),
        bypass=data.get("bypass", False),
        checksum=data.get("checksum", {}),
        metadata=data.get("metadata", {}),
        profiles=data.get("profiles", {}),
    )


def hydrate_replica_catalog(data: dict[str, Any]) -> ReplicaCatalog:
    """Convert a raw replica catalog dict to a ReplicaCatalog model."""
    replicas = [_hydrate_replica(r) for r in data.get("replicas", [])]
    return ReplicaCatalog(
        pegasus_version=data.get("pegasus"),
        replicas=replicas,
    )


def _hydrate_replica(data: dict[str, Any]) -> Replica:
    """Convert a raw replica dict to a Replica model."""
    pfns = [ReplicaPFN(site=p["site"], pfn=p["pfn"]) for p in data.get("pfns", [])]
    return Replica(
        lfn=data["lfn"],
        pfns=pfns,
        regex=data.get("regex", False),
        checksum=data.get("checksum", {}),
        metadata=data.get("metadata", {}),
    )


def hydrate_site_catalog(data: dict[str, Any]) -> SiteCatalog:
    """Convert a raw site catalog dict to a SiteCatalog model."""
    sites = [_hydrate_site(s) for s in data.get("sites", [])]
    return SiteCatalog(
        pegasus_version=data.get("pegasus"),
        sites=sites,
    )


def _hydrate_site(data: dict[str, Any]) -> Site:
    """Convert a raw site dict to a Site model."""
    directories = [_hydrate_directory(d) for d in data.get("directories", [])]
    grids = [_hydrate_grid(g) for g in data.get("grids", [])]
    return Site(
        name=data["name"],
        arch=data.get("arch"),
        os_type=data.get("os.type"),
        os_release=data.get("os.release"),
        os_version=data.get("os.version"),
        directories=directories,
        grids=grids,
        profiles=data.get("profiles", {}),
    )


def _hydrate_directory(data: dict[str, Any]) -> Directory:
    """Convert a raw directory dict to a Directory model."""
    file_servers = [
        FileServer(url=fs["url"], operation=fs.get("operation", "all"))
        for fs in data.get("fileServers", [])
    ]
    return Directory(
        dir_type=data["type"],
        file_servers=file_servers,
        path=data.get("path"),
        shared_file_system=data.get("sharedFileSystem", False),
    )


def _hydrate_grid(data: dict[str, Any]) -> Grid:
    """Convert a raw grid dict to a Grid model."""
    return Grid(
        grid_type=data["type"],
        contact=data["contact"],
        scheduler=data["scheduler"],
        jobtype=data.get("jobtype"),
    )


def _extract_metadata(data: dict[str, Any]) -> dict[str, Any]:
    """Extract metadata, including x-pegasus vendor extensions."""
    meta = dict(data.get("metadata", {}))
    if "x-pegasus" in data:
        meta["x-pegasus"] = data["x-pegasus"]
    return meta
