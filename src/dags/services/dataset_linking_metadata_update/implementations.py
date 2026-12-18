from airflow.sdk import Context

from configurations import DatasetLinkingConfig


def _headers(auth_token: str) -> dict[str, str]:
    return {"Content-Type": "application/json", "Authorization": f"Bearer {auth_token}", "Connection": "keep-alive"}


def update_linking_builder(auth_token: str, dag_context: Context, config: DatasetLinkingConfig) -> tuple[
    str, dict[str, str]]:
    endpoint = config.options.endpoints.update_metadata
    url: str = config.options.base_url + endpoint.format(id=dag_context["params"]["id"])
    return url, _headers(auth_token)

