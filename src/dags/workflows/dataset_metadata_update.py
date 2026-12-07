import json
from typing import Any

from airflow.sdk import dag, task

from authorization.data_model_management_auth import DataModelManagementAuthService
from common.extensions.callbacks import on_execute_callback, on_retry_callback, on_success_callback, \
    on_skipped_callback, on_failure_callback, on_success_metadata_update_callback
from common.extensions.http_requests import http_get, http_put
from common.extensions.xcom_logging import xcom_task_logging
from configurations import DataModelManagementConfig
from documentations.dataset_metadata_update import DAG_DISPLAY_NAME, FETCH_DATASET_ID, FETCH_DATASET_DOC, \
    UPDATE_DATASET_METADATA_ID, UPDATE_DATASET_METADATA_DOC
from services.dataset_metadata_update import DAG_ID, DAG_PARAMS, DAG_TAGS, fetch_dataset_builder, \
    update_dataset_builder


@dag(DAG_ID, params=DAG_PARAMS, tags=DAG_TAGS, dag_display_name=DAG_DISPLAY_NAME)
def dataset_metadata_update():
    dmm_config = DataModelManagementConfig()
    dmm_auth = DataModelManagementAuthService()

    @task(on_execute_callback=on_execute_callback, on_retry_callback=on_retry_callback,
          on_success_callback=on_success_callback, on_failure_callback=on_failure_callback,
          on_skipped_callback=on_skipped_callback, task_id=FETCH_DATASET_ID, doc_md=FETCH_DATASET_DOC)
    def fetch_dataset() -> str:
        with xcom_task_logging() as log:
            dag_context = log.context
            url, headers = fetch_dataset_builder(dmm_auth.get_token(), dag_context, dmm_config)
            response = http_get(url=url, headers=headers)
            log.info_payload("server response", response, True)
            return json.dumps(response)

    @task(on_execute_callback=on_execute_callback, on_retry_callback=on_retry_callback,
          on_success_callback=on_success_metadata_update_callback, on_failure_callback=on_failure_callback,
          on_skipped_callback=on_skipped_callback, task_id=UPDATE_DATASET_METADATA_ID,
          doc_md=UPDATE_DATASET_METADATA_DOC)
    def update_dataset_metadata(stringified_dataset: str) -> Any:
        with xcom_task_logging() as log:
            dag_context = log.context
            url, headers, payload, changes = update_dataset_builder(dmm_auth.get_token(), dag_context, dmm_config,
                                                                    stringified_dataset)
            log.info_payload("metadata changes", changes, True)
            if not changes:
                log.info_payload("Dataset metadata is already up to date, no update sent", changes)
                return None
            log.info_payload("payload", payload, True)
            response = http_put(url=url, headers=headers, data=payload)
            log.info_payload("server response", response, True)
            return response

    fetched_dataset = fetch_dataset()
    update_dataset_metadata(fetched_dataset)


dataset_metadata_update()
