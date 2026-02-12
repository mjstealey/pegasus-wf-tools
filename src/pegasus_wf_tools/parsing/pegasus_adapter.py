"""Convert Pegasus API objects to internal models via __json__() round-trip."""

from __future__ import annotations

import json
from typing import Any

from pegasus_wf_tools.models.workflow import Workflow
from pegasus_wf_tools.models.catalog import (
    ReplicaCatalog,
    SiteCatalog,
    TransformationCatalog,
)
from pegasus_wf_tools.parsing.hydrator import (
    hydrate_replica_catalog,
    hydrate_site_catalog,
    hydrate_transformation_catalog,
    hydrate_workflow,
)


def _api_object_to_dict(obj: Any) -> dict[str, Any]:
    """Convert a Pegasus API object to a dict using its __json__() method."""
    if hasattr(obj, "__json__"):
        return obj.__json__()
    if isinstance(obj, dict):
        return obj
    # Fallback: try JSON serialization
    return json.loads(json.dumps(obj, default=str))


def convert_workflow(obj: Any) -> Workflow:
    """Convert a Pegasus Workflow API object to our Workflow model."""
    data = _api_object_to_dict(obj)
    return hydrate_workflow(data)


def convert_tc(obj: Any) -> TransformationCatalog:
    """Convert a Pegasus TransformationCatalog API object to our model."""
    data = _api_object_to_dict(obj)
    return hydrate_transformation_catalog(data)


def convert_rc(obj: Any) -> ReplicaCatalog:
    """Convert a Pegasus ReplicaCatalog API object to our model."""
    data = _api_object_to_dict(obj)
    return hydrate_replica_catalog(data)


def convert_sc(obj: Any) -> SiteCatalog:
    """Convert a Pegasus SiteCatalog API object to our model."""
    data = _api_object_to_dict(obj)
    return hydrate_site_catalog(data)
