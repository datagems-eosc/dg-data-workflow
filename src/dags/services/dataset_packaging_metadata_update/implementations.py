from typing import Any

from airflow.exceptions import AirflowFailException
from airflow.sdk import Context

from configurations import DatasetPackagingConfig


def update_packaging_metadata_builder(auth_token: str, dag_context: Context, config: DatasetPackagingConfig) -> \
        tuple[str, dict[str, str], dict[str, Any]]:
    endpoint = config.options.endpoints.update
    if not endpoint:
        raise AirflowFailException("Dataset Packaging endpoint 'update' is not configured")
    url: str = config.options.base_url + endpoint.format(id=dag_context["params"]["id"])
    payload: dict[str, Any] = {
        "name": dag_context["params"]["name"],
        "description": dag_context["params"]["description"],
        "headline": dag_context["params"]["headline"],
        "keywords": dag_context["params"]["keywords"],
        "fields_of_science": dag_context["params"]["fields_of_science"],
    }
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {auth_token}", "Connection": "keep-alive"}
    return url, headers, payload
