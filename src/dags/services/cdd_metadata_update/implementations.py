from typing import Any
from urllib.parse import urlencode

from airflow.sdk import Context

from configurations import ProfilerConfig, DatasetDiscoveryConfig


def _headers(auth_token: str) -> dict[str, str]:
    return {"Content-Type": "application/json", "Authorization": f"Bearer {auth_token}", "Connection": "keep-alive"}


def update_cdd_profile_builder(auth_token: str, dag_context: Context, config: ProfilerConfig) -> tuple[
    str, dict[str, str], dict[str, Any]]:
    endpoint = config.options.profiler.update_metadata
    url: str = config.options.base_url + endpoint.format(id=dag_context["params"]["id"])
    payload: dict[str, Any] = {
        "name": dag_context["params"]["name"],
        "headline": dag_context["params"]["headline"],
        "description": dag_context["params"]["description"],
        "keywords": dag_context["params"]["keywords"],
        "fields_of_science": dag_context["params"]["fields_of_science"],
    }
    return url, _headers(auth_token), payload


def update_cdd_builder(auth_token: str, path: str, config: DatasetDiscoveryConfig) -> tuple[str, dict[str, str]]:
    endpoint = config.options.endpoints.update_metadata
    url: str = config.options.base_url + endpoint + "?" + urlencode({"path_to_profile": path})
    return url, _headers(auth_token)


def wait_for_completion_builder(auth_token: str, job_id: str, config: DatasetDiscoveryConfig) -> tuple[
    str, dict[str, str]]:
    url: str = config.options.base_url + config.options.endpoints.status.format(id=job_id)
    return url, _headers(auth_token)
