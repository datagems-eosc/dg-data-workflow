from typing import Any

from airflow.sdk import dag, task

from authorization.dataset_packaging_auth import DatasetPackagingAuthService
from common.extensions.callbacks import on_execute_callback, on_retry_callback, on_failure_callback, \
    on_skipped_callback, on_success_packaging_metadata_update_callback
from common.extensions.http_requests import http_post
from common.extensions.xcom_logging import xcom_task_logging
from configurations import DatasetPackagingConfig
from documentations.dataset_packaging_metadata_update import DAG_DISPLAY_NAME, UPDATE_PACKAGING_METADATA_ID, \
    UPDATE_PACKAGING_METADATA_DOC
from services.dataset_packaging_metadata_update import DAG_ID, DAG_PARAMS, DAG_TAGS, \
    update_packaging_metadata_builder


@dag(DAG_ID, params=DAG_PARAMS, tags=DAG_TAGS, dag_display_name=DAG_DISPLAY_NAME)
def dataset_packaging_metadata_update():
    dataset_packaging_config = DatasetPackagingConfig()
    dataset_packaging_auth = DatasetPackagingAuthService()

    @task(on_execute_callback=on_execute_callback, on_retry_callback=on_retry_callback,
          on_success_callback=on_success_packaging_metadata_update_callback, on_failure_callback=on_failure_callback,
          on_skipped_callback=on_skipped_callback, task_id=UPDATE_PACKAGING_METADATA_ID,
          doc_md=UPDATE_PACKAGING_METADATA_DOC)
    def update_packaging_metadata() -> Any:
        with xcom_task_logging() as log:
            dag_context = log.context
            url, headers, payload = update_packaging_metadata_builder(dataset_packaging_auth.get_token(),
                                                                      dag_context, dataset_packaging_config)
            log.info_payload("payload", payload, True)
            response = http_post(url=url, headers=headers, data=payload)
            log.info_payload("Server response", response, True)
            return response

    _ = update_packaging_metadata()


dataset_packaging_metadata_update()
