from typing import Any

from airflow.exceptions import AirflowFailException
from airflow.sdk import dag, task

from authorization.discovery_auth import DiscoveryAuthService
from authorization.profiler_auth import ProfilerAuthService
from common.enum import CddIngestionStatus
from common.extensions.callbacks import on_execute_callback, on_retry_callback, on_success_callback, \
    on_failure_callback, on_skipped_callback, on_success_cdd_metadata_update_callback
from common.extensions.http_requests import http_get, http_post
from common.extensions.xcom_logging import xcom_task_logging
from configurations import DatasetDiscoveryConfig, ProfilerConfig
from documentations.cdd_metadata_update import DAG_DISPLAY_NAME, UPDATE_CDD_PROFILE_ID, UPDATE_CDD_PROFILE_DOC, \
    UPDATE_CDD_ID, UPDATE_CDD_DOC, WAIT_FOR_COMPLETION_ID, WAIT_FOR_COMPLETION_DOC
from services.cdd_metadata_update import DAG_ID, DAG_PARAMS, DAG_TAGS, WAIT_FOR_COMPLETION_POKE_INTERVAL, \
    update_cdd_profile_builder, update_cdd_builder, wait_for_completion_builder


@dag(DAG_ID, params=DAG_PARAMS, tags=DAG_TAGS, dag_display_name=DAG_DISPLAY_NAME)
def cdd_metadata_update():
    discovery_config = DatasetDiscoveryConfig()
    discovery_auth = DiscoveryAuthService()
    profiler_config = ProfilerConfig()
    profiler_auth = ProfilerAuthService()

    @task(on_execute_callback=on_execute_callback, on_retry_callback=on_retry_callback,
          on_success_callback=on_success_callback, on_failure_callback=on_failure_callback,
          on_skipped_callback=on_skipped_callback, task_id=UPDATE_CDD_PROFILE_ID, doc_md=UPDATE_CDD_PROFILE_DOC)
    def update_cdd_profile() -> str:
        with xcom_task_logging() as log:
            context = log.context
            url, headers, payload = update_cdd_profile_builder(profiler_auth.get_token(), context, profiler_config)
            log.info_payload("payload", payload, True)
            response = http_post(url=url, headers=headers, data=payload)
            log.info_payload("server response", response, True)
            path: str | None = response.get("cdd_profile_path")
            if not path:
                error_message = "The Profiler returned no discovery profile path for the dataset."
                log.error(error_message)
                raise AirflowFailException(error_message)
            return path

    @task(on_execute_callback=on_execute_callback, on_retry_callback=on_retry_callback,
          on_success_callback=on_success_callback, on_failure_callback=on_failure_callback,
          on_skipped_callback=on_skipped_callback, task_id=UPDATE_CDD_ID, doc_md=UPDATE_CDD_DOC)
    def update_cdd(path: str) -> str | None:
        with xcom_task_logging() as log:
            url, headers = update_cdd_builder(discovery_auth.get_token(), path, discovery_config)
            log.info_payload("request url", url)
            response = http_post(url=url, headers=headers)
            log.info_payload("server response", response, True)
            # Asynchronous responses carry a job id to poll; synchronous ones do not.
            return response.get("job_id") if isinstance(response, dict) else None

    @task.sensor(on_execute_callback=on_execute_callback, on_retry_callback=on_retry_callback,
                 on_success_callback=on_success_cdd_metadata_update_callback, on_failure_callback=on_failure_callback,
                 on_skipped_callback=on_skipped_callback, poke_interval=WAIT_FOR_COMPLETION_POKE_INTERVAL,
                 mode="reschedule", task_id=WAIT_FOR_COMPLETION_ID, doc_md=WAIT_FOR_COMPLETION_DOC)
    def wait_for_completion(job_id: str | None) -> Any:
        with xcom_task_logging() as log:
            if not job_id:
                log.info_payload("Cross-Dataset Discovery updated the dataset synchronously", job_id)
                return True
            url, headers = wait_for_completion_builder(discovery_auth.get_token(), job_id, discovery_config)
            response = http_get(url=url, headers=headers)
            log.info_payload("server response", response, True)
            status = CddIngestionStatus(response["status"])
            if status is CddIngestionStatus.FAILED:
                error_message = f"Cross-Dataset Discovery metadata update {job_id} has failed"
                log.error(error_message)
                raise AirflowFailException(error_message)
            return status is CddIngestionStatus.COMPLETED

    _ = wait_for_completion(update_cdd(update_cdd_profile()))


cdd_metadata_update()
