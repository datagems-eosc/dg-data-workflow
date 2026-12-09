from typing import Any

from airflow.exceptions import AirflowFailException
from airflow.sdk import dag, task

from authorization.dataset_linking_auth import DatasetLinkingAuthService
from common.enum import DatasetLinkingStatus
from common.extensions.callbacks import on_execute_callback, on_retry_callback, on_success_callback, \
    on_skipped_callback, on_failure_callback, on_success_linking_metadata_update_callback
from common.extensions.http_requests import http_post, http_get
from common.extensions.xcom_logging import xcom_task_logging
from configurations import DatasetLinkingConfig
from documentations.dataset_linking_metadata_update import DAG_DISPLAY_NAME, UPDATE_LINKING_ID, UPDATE_LINKING_DOC, \
    WAIT_FOR_COMPLETION_ID, WAIT_FOR_COMPLETION_DOC
from services.dataset_linking_metadata_update import DAG_ID, DAG_PARAMS, DAG_TAGS, \
    WAIT_FOR_COMPLETION_POKE_INTERVAL, update_linking_builder, wait_for_completion_builder


@dag(DAG_ID, params=DAG_PARAMS, tags=DAG_TAGS, dag_display_name=DAG_DISPLAY_NAME)
def dataset_linking_metadata_update():
    dataset_linking_auth_service = DatasetLinkingAuthService()
    dataset_linking_config = DatasetLinkingConfig()

    @task(on_execute_callback=on_execute_callback, on_retry_callback=on_retry_callback,
          on_success_callback=on_success_callback, on_failure_callback=on_failure_callback,
          on_skipped_callback=on_skipped_callback, task_id=UPDATE_LINKING_ID, doc_md=UPDATE_LINKING_DOC)
    def update_linking() -> str | None:
        with xcom_task_logging() as log:
            context = log.context
            url, headers = update_linking_builder(dataset_linking_auth_service.get_token(), context,
                                                  dataset_linking_config)
            log.info_payload("request url", url)
            response = http_post(url=url, headers=headers)
            log.info_payload("Server response", response, True)
            # Asynchronous responses carry a job id to poll; synchronous ones do not.
            return response.get("job_id") if isinstance(response, dict) else None

    @task.sensor(on_execute_callback=on_execute_callback, on_retry_callback=on_retry_callback,
                 on_success_callback=on_success_linking_metadata_update_callback,
                 on_failure_callback=on_failure_callback, on_skipped_callback=on_skipped_callback,
                 poke_interval=WAIT_FOR_COMPLETION_POKE_INTERVAL, mode="reschedule",
                 task_id=WAIT_FOR_COMPLETION_ID, doc_md=WAIT_FOR_COMPLETION_DOC)
    def wait_for_completion(job_id: str | None) -> Any:
        with xcom_task_logging() as log:
            if not job_id:
                log.info_payload("Dataset Linking updated the dataset synchronously", job_id)
                return True
            url, headers = wait_for_completion_builder(dataset_linking_auth_service.get_token(),
                                                       dataset_linking_config, job_id)
            status_response = http_get(url=url, headers=headers)
            log.info_payload("Server response", status_response, True)
            linking_status = DatasetLinkingStatus(status_response["status"])
            if linking_status is DatasetLinkingStatus.FAILED:
                error_message = f"Dataset Linking metadata update {job_id} has failed"
                log.error(error_message)
                raise AirflowFailException(error_message)
            return linking_status is DatasetLinkingStatus.COMPLETED

    _ = wait_for_completion(update_linking())


dataset_linking_metadata_update()
