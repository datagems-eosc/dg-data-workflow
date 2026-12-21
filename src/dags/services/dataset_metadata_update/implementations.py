import json
from typing import Any, Callable

from airflow.exceptions import AirflowFailException
from airflow.sdk import Context

from configurations import DataModelManagementConfig
from services.graphs import AnalyticalPatternParser
from services.dataset_metadata_update.constants import DATASET_NODE_LABEL

# DAG param -> (dataset node property in Data Model Management, value mapper).
# Property names follow the register dataset analytical pattern template.
METADATA_PROPERTY_MAP: dict[str, tuple[str, Callable[[Any], Any]]] = {
    "name": ("name", lambda v: v),
    "headline": ("headline", lambda v: v),
    "description": ("description", lambda v: v),
    "keywords": ("keywords", lambda v: v),
    "license": ("license", lambda v: v),
    "fields_of_science": ("fieldOfScience", lambda v: v),
    "languages": ("inLanguage", lambda v: v),
    "countries": ("country", lambda v: v[0] if v else None),
    "cite_as": ("citeAs", lambda v: v),
    "url": ("url", lambda v: v),
}


def _headers(auth_token: str) -> dict[str, str]:
    return {"Content-Type": "application/json", "Authorization": f"Bearer {auth_token}", "Connection": "keep-alive"}


def fetch_dataset_builder(auth_token: str, dag_context: Context, config: DataModelManagementConfig) -> tuple[
    str, dict[str, str]]:
    url: str = config.options.base_url + config.options.dataset.get.format(id=dag_context["params"]["id"])
    return url, _headers(auth_token)


def find_dataset_node(analytical_pattern: dict[str, Any], dataset_id: str) -> dict[str, Any] | None:
    nodes = analytical_pattern.get("nodes", [])
    by_id = next((n for n in nodes if str(n.get("id")) == str(dataset_id)), None)
    if by_id is not None:
        return by_id
    return next((n for n in nodes if DATASET_NODE_LABEL in n.get("labels", [])), None)


def _is_empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    if isinstance(value, (list, tuple, dict)):
        return len(value) == 0
    return False


def apply_metadata_changes(dataset_node: dict[str, Any], params: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Sets the dataset node properties in place to the metadata carried by the params.

    The Gateway sends the full metadata on every run, so each param is the new value of its property: a param
    that is null or empty ("" or []) clears the value and removes the property.
    Returns the changes as {property: {"old": ..., "new": ...}}.
    """
    properties: dict[str, Any] = dataset_node.setdefault("properties", {})
    changes: dict[str, dict[str, Any]] = {}
    for param_name, (property_name, mapper) in METADATA_PROPERTY_MAP.items():
        raw_value = params.get(param_name)
        new_value = None if _is_empty(raw_value) else mapper(raw_value)
        if _is_empty(new_value):
            new_value = None
        old_value = properties.get(property_name)
        if new_value is None:
            if property_name in properties:
                properties.pop(property_name)
                changes[property_name] = {"old": old_value, "new": None}
        elif old_value != new_value:
            properties[property_name] = new_value
            changes[property_name] = {"old": old_value, "new": new_value}
    return changes


def update_dataset_builder(auth_token: str, dag_context: Context, config: DataModelManagementConfig,
                           stringified_fetch_response: str) -> tuple[
    str, dict[str, str], dict[str, Any], dict[str, dict[str, Any]]]:
    url: str = config.options.base_url + config.options.dataset.update
    fetch_response = json.loads(stringified_fetch_response)
    analytical_pattern = fetch_response.get("dataset")
    if not analytical_pattern:
        raise AirflowFailException(f"Data Model Management returned no dataset for {dag_context['params']['id']}")

    dataset_node = find_dataset_node(analytical_pattern, dag_context["params"]["id"])
    if dataset_node is None:
        raise AirflowFailException(f"No dataset node found for {dag_context['params']['id']}")

    changes = apply_metadata_changes(dataset_node, dag_context["params"])

    # Same as the streaming update: the uploader must be present as a User node for the update to be accepted.
    node_ids = {str(node.get("id")) for node in analytical_pattern.get("nodes", [])}
    uploaded_by = dataset_node.get("properties", {}).get("uploadedBy")
    if uploaded_by and str(uploaded_by) not in node_ids:
        analytical_pattern["nodes"].append(AnalyticalPatternParser.user_node_dict(uploaded_by))

    payload: dict[str, Any] = {"ap": analytical_pattern}
    return url, _headers(auth_token), payload, changes
