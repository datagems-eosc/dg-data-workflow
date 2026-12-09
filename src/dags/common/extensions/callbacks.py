import base64
import json
import logging
from typing import Any

from airflow.sdk import Context

from authorization.gateway_auth import GatewayAuthService
from common.enum import WorkflowProcessStepExecutionStatus, DataLocationKind
from common.extensions.http_requests import http_post
from common.extensions.xcom_logging import TASK_LOGS_XCOM_KEY
from common.types import DataLocation
from configurations import GatewayConfig
from services.logging import Logger


def pull_task_logs(context: dict[str, Any]) -> list[dict[str, Any]]:
    records = context["ti"].xcom_pull(
        task_ids=context["task"].task_id,
        key=TASK_LOGS_XCOM_KEY,
    )
    return records if isinstance(records, list) else []


def build_callback_payload(context: Context, event: str, ) -> dict[str, Any]:
    task = context["task"]
    task_instance = context["ti"]
    exception = context.get("exception")

    return {
        "event": event,
        "dag_id": getattr(task_instance, "dag_id", None),
        "task_id": task.task_id,
        "run_id": context.get("run_id"),
        "try_number": context.get(
            "try_number",
            getattr(task_instance, "try_number", None),
        ),
        "map_index": getattr(task_instance, "map_index", -1),
        "exception": (
            {
                "type": type(exception).__name__,
                "message": str(exception),
            }
            if exception is not None
            else None
        ),
        "logs": pull_task_logs(context),
    }

default_logger = logging.getLogger(__name__)

def gather_prerequisites() -> tuple[GatewayConfig, dict[str, str]]:
    config = GatewayConfig()
    auth = GatewayAuthService()
    token = auth.get_token()
    # default_logger.info(base64.urlsafe_b64encode(token.encode("utf-8")))
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {token}",
               "Connection": "keep-alive"}
    return config, headers

def on_execute_callback(context) -> None:
    config, headers = gather_prerequisites()
    url: str = config.options.base_url + config.options.endpoints.process_step_update
    payload = {
        "Id": context["params"]["workflow_process_step_information"]["id"],
        "ProcessId": context["params"]["workflow_process_step_information"]["process_id"],
        "StepId": context["params"]["workflow_process_step_information"]["step_id"],
        "WorkflowTaskInstanceDetails": json.dumps(build_callback_payload(context, "execute")),
        "Status": WorkflowProcessStepExecutionStatus.InProgress.value
    }
    _ = http_post(url=url, headers=headers, data=payload)


def on_retry_callback(context) -> None:
    config, headers = gather_prerequisites()
    url: str = config.options.base_url + config.options.endpoints.process_step_update
    payload = {
        "Id": context["params"]["workflow_process_step_information"]["id"],
        "ProcessId": context["params"]["workflow_process_step_information"]["process_id"],
        "StepId": context["params"]["workflow_process_step_information"]["step_id"],
        "WorkflowTaskInstanceDetails": json.dumps(build_callback_payload(context, "retry")),
        "Status": WorkflowProcessStepExecutionStatus.InProgress.value
    }
    _ = http_post(url=url, headers=headers, data=payload)


def on_success_callback(context) -> None:
    config, headers = gather_prerequisites()
    url: str = config.options.base_url + config.options.endpoints.process_step_update
    payload = {
        "Id": context["params"]["workflow_process_step_information"]["id"],
        "ProcessId": context["params"]["workflow_process_step_information"]["process_id"],
        "StepId": context["params"]["workflow_process_step_information"]["step_id"],
        "WorkflowTaskInstanceDetails": json.dumps(build_callback_payload(context, "success")),
        "Status": WorkflowProcessStepExecutionStatus.InProgress.value
    }
    _ = http_post(url=url, headers=headers, data=payload)


def on_success_onboarding_callback(context) -> None:
    config, headers = gather_prerequisites()
    url: str = config.options.base_url + config.options.endpoints.onboarding_step_complete
    data_location = [DataLocation.from_dict(d) for d in json.loads(context["params"]["dataLocations"])][0]
    payload = {
        "WorkflowProcessStep": {
            "Id": context["params"]["workflow_process_step_information"]["id"],
            "ProcessId": context["params"]["workflow_process_step_information"]["process_id"],
            "StepId": context["params"]["workflow_process_step_information"]["step_id"],
            "WorkflowTaskInstanceDetails": json.dumps(build_callback_payload(context, "success")),
            "Status": WorkflowProcessStepExecutionStatus.Succeeded.value
        },
        "Profiling": {
            "Id": context["params"]["id"],
            "DataStoreKind": 1 if data_location.kind is DataLocationKind.Database else 0,
            "DatabaseName": data_location.location if data_location.kind is DataLocationKind.Database else None,
        }
    }
    _ = http_post(url=url, headers=headers, data=payload)


def on_success_profiling_callback(context) -> None:
    config, headers = gather_prerequisites()
    url: str = config.options.base_url + config.options.endpoints.profiling_step_complete

    payload = {
        "WorkflowProcessStep": {
            "Id": context["params"]["workflow_process_step_information"]["id"],
            "ProcessId": context["params"]["workflow_process_step_information"]["process_id"],
            "StepId": context["params"]["workflow_process_step_information"]["step_id"],
            "WorkflowTaskInstanceDetails": json.dumps(build_callback_payload(context, "success")),
            "Status": WorkflowProcessStepExecutionStatus.Succeeded.value
        },
        "DatasetId": context["params"]["id"],
    }
    _ = http_post(url=url, headers=headers, data=payload)


def on_success_dataset_linking_report(context) -> None:
    config, headers = gather_prerequisites()
    url: str = config.options.base_url + config.options.endpoints.dataset_linking_report_complete

    payload = {
        "WorkflowProcessStep": {
            "Id": context["params"]["workflow_process_step_information"]["id"],
            "ProcessId": context["params"]["workflow_process_step_information"]["process_id"],
            "StepId": context["params"]["workflow_process_step_information"]["step_id"],
            "WorkflowTaskInstanceDetails": json.dumps(build_callback_payload(context, "success")),
            "Status": WorkflowProcessStepExecutionStatus.Succeeded.value
        },
        "DatasetId": context["params"]["id"],
    }
    _ = http_post(url=url, headers=headers, data=payload)


def _post_metadata_update_step_complete(context, endpoint_key: str) -> None:
    """Marks a metadata update step as Succeeded on the Gateway endpoint named by `endpoint_key`, reporting back
    every metadata param the run received."""
    config, headers = gather_prerequisites()
    endpoint = getattr(config.options.endpoints, endpoint_key)
    url: str = config.options.base_url + endpoint

    payload = {
        "WorkflowProcessStep": {
            "Id": context["params"]["workflow_process_step_information"]["id"],
            "ProcessId": context["params"]["workflow_process_step_information"]["process_id"],
            "StepId": context["params"]["workflow_process_step_information"]["step_id"],
            "WorkflowTaskInstanceDetails": json.dumps(build_callback_payload(context, "success")),
            "Status": WorkflowProcessStepExecutionStatus.Succeeded.value
        },
        "DatasetId": context["params"]["id"],
        "Metadata": {
            "Name": context["params"]["name"],
            "Headline": context["params"]["headline"],
            "Description": context["params"]["description"],
            "Keywords": context["params"]["keywords"],
            "License": context["params"]["license"],
            "FieldsOfScience": context["params"]["fields_of_science"],
            "Languages": context["params"]["languages"],
            "Countries": context["params"]["countries"],
            "CiteAs": context["params"]["cite_as"],
            "Url": context["params"]["url"],
        },
    }
    _ = http_post(url=url, headers=headers, data=payload)


def on_success_metadata_update_callback(context) -> None:
    _post_metadata_update_step_complete(context, "metadata_update_step_complete")


def on_success_packaging_metadata_update_callback(context) -> None:
    _post_metadata_update_step_complete(context, "packaging_metadata_update_step_complete")


def on_success_cdd_metadata_update_callback(context) -> None:
    _post_metadata_update_step_complete(context, "cdd_metadata_update_step_complete")


def on_success_recommendation_metadata_update_callback(context) -> None:
    _post_metadata_update_step_complete(context, "recommendation_metadata_update_step_complete")


def on_success_linking_metadata_update_callback(context) -> None:
    _post_metadata_update_step_complete(context, "linking_metadata_update_step_complete")


def on_success_packaging_callback(context) -> None:
    config, headers = gather_prerequisites()
    url: str = config.options.base_url + config.options.endpoints.packaging_step_complete

    payload = {
        "WorkflowProcessStep": {
            "Id": context["params"]["workflow_process_step_information"]["id"],
            "ProcessId": context["params"]["workflow_process_step_information"]["process_id"],
            "StepId": context["params"]["workflow_process_step_information"]["step_id"],
            "WorkflowTaskInstanceDetails": json.dumps(build_callback_payload(context, "success")),
            "Status": WorkflowProcessStepExecutionStatus.Succeeded.value
        },
        "DatasetId": context["params"]["id"],
    }
    _ = http_post(url=url, headers=headers, data=payload)


def on_success_recommendation_callback(context) -> None:
    config, headers = gather_prerequisites()
    url: str = config.options.base_url + config.options.endpoints.recommendation_step_complete

    payload = {
        "WorkflowProcessStep": {
            "Id": context["params"]["workflow_process_step_information"]["id"],
            "ProcessId": context["params"]["workflow_process_step_information"]["process_id"],
            "StepId": context["params"]["workflow_process_step_information"]["step_id"],
            "WorkflowTaskInstanceDetails": json.dumps(build_callback_payload(context, "success")),
            "Status": WorkflowProcessStepExecutionStatus.Succeeded.value
        },
        "DatasetId": context["params"]["id"],
    }
    _ = http_post(url=url, headers=headers, data=payload)


def on_success_cdd_ingestion_callback(context) -> None:
    config, headers = gather_prerequisites()
    url: str = config.options.base_url + config.options.endpoints.cdd_ingestion_step_complete

    payload = {
        "WorkflowProcessStep": {
            "Id": context["params"]["workflow_process_step_information"]["id"],
            "ProcessId": context["params"]["workflow_process_step_information"]["process_id"],
            "StepId": context["params"]["workflow_process_step_information"]["step_id"],
            "WorkflowTaskInstanceDetails": json.dumps(build_callback_payload(context, "success")),
            "Status": WorkflowProcessStepExecutionStatus.Succeeded.value
        },
        "DatasetId": context["params"]["id"],
    }
    _ = http_post(url=url, headers=headers, data=payload)


def on_failure_callback(context) -> None:
    config, headers = gather_prerequisites()
    url: str = config.options.base_url + config.options.endpoints.process_step_update
    payload = {
        "Id": context["params"]["workflow_process_step_information"]["id"],
        "ProcessId": context["params"]["workflow_process_step_information"]["process_id"],
        "StepId": context["params"]["workflow_process_step_information"]["step_id"],
        "WorkflowTaskInstanceDetails": json.dumps(build_callback_payload(context, "failure")),
        "Status": WorkflowProcessStepExecutionStatus.Failed.value
    }
    _ = http_post(url=url, headers=headers, data=payload)


def on_skipped_callback(context) -> None:
    config, headers = gather_prerequisites()
    url: str = config.options.base_url + config.options.endpoints.process_step_update
    payload = {
        "Id": context["params"]["workflow_process_step_information"]["id"],
        "ProcessId": context["params"]["workflow_process_step_information"]["process_id"],
        "StepId": context["params"]["workflow_process_step_information"]["step_id"],
        "WorkflowTaskInstanceDetails": json.dumps(build_callback_payload(context, "skipped")),
        "Status": WorkflowProcessStepExecutionStatus.InProgress.value
    }
    _ = http_post(url=url, headers=headers, data=payload)
