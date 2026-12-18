from airflow.sdk import dag, task

from authorization.dataset_linking_auth import DatasetLinkingAuthService
from common.extensions.callbacks import on_execute_callback, on_retry_callback, on_skipped_callback, \
    on_failure_callback, on_success_linking_metadata_update_callback
from common.extensions.http_requests import http_post
from common.extensions.xcom_logging import xcom_task_logging
from configurations import DatasetLinkingConfig
from documentations.dataset_linking_metadata_update import DAG_DISPLAY_NAME, UPDATE_LINKING_ID, UPDATE_LINKING_DOC
from services.dataset_linking_metadata_update import DAG_ID, DAG_PARAMS, DAG_TAGS, update_linking_builder


@dag(DAG_ID, params=DAG_PARAMS, tags=DAG_TAGS, dag_display_name=DAG_DISPLAY_NAME)
def dataset_linking_metadata_update():
    dataset_linking_auth_service = DatasetLinkingAuthService()
    dataset_linking_config = DatasetLinkingConfig()

    @task(on_execute_callback=on_execute_callback, on_retry_callback=on_retry_callback,
          on_success_callback=on_success_linking_metadata_update_callback, on_failure_callback=on_failure_callback,
          on_skipped_callback=on_skipped_callback, task_id=UPDATE_LINKING_ID, doc_md=UPDATE_LINKING_DOC)
    def update_linking() -> None:
        with xcom_task_logging() as log:
            context = log.context
            url, headers = update_linking_builder(dataset_linking_auth_service.get_token(), context,
                                                  dataset_linking_config)
            log.info_payload("request url", url)
            response = http_post(url=url, headers=headers)
            log.info_payload("Server response", response, True)

    _ = update_linking()


dataset_linking_metadata_update()
