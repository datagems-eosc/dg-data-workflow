from typing import Any

from airflow.exceptions import AirflowFailException
from airflow.sdk import dag, task

from authorization.dataset_recommender_auth import DatasetRecommenderAuthService
from common.enum import DatasetRecommenderStatus
from common.extensions.callbacks import on_execute_callback, on_skipped_callback, on_retry_callback, \
    on_failure_callback, on_success_callback, on_success_recommendation_metadata_update_callback
from common.extensions.http_requests import http_post
from common.extensions.xcom_logging import xcom_task_logging
from configurations import DatasetRecommenderConfig
from documentations.dataset_recommendation_metadata_update import DAG_DISPLAY_NAME, UPDATE_RECOMMENDER_ID, \
    UPDATE_RECOMMENDER_DOC, WAIT_FOR_COMPLETION_ID, WAIT_FOR_COMPLETION_DOC
from services.dataset_recommendation_metadata_update import DAG_ID, DAG_PARAMS, DAG_TAGS, \
    WAIT_FOR_COMPLETION_POKE_INTERVAL, update_recommender_builder, wait_for_completion_builder

COMPLETED_STATUSES = {DatasetRecommenderStatus.SUCCEEDED, DatasetRecommenderStatus.ALREADY_INDEXED,
                      DatasetRecommenderStatus.INDEXED}
FAILED_STATUSES = {DatasetRecommenderStatus.FAILED, DatasetRecommenderStatus.NOT_FOUND}


@dag(DAG_ID, params=DAG_PARAMS, tags=DAG_TAGS, dag_display_name=DAG_DISPLAY_NAME)
def dataset_recommendation_metadata_update():
    dataset_recommender_config = DatasetRecommenderConfig()
    dataset_recommender_auth = DatasetRecommenderAuthService()

    @task(on_execute_callback=on_execute_callback, on_retry_callback=on_retry_callback,
          on_success_callback=on_success_callback, on_failure_callback=on_failure_callback,
          on_skipped_callback=on_skipped_callback, task_id=UPDATE_RECOMMENDER_ID, doc_md=UPDATE_RECOMMENDER_DOC)
    def update_recommender() -> Any:
        with xcom_task_logging() as log:
            context = log.context
            url, headers = update_recommender_builder(dataset_recommender_auth.get_token(), context,
                                                      dataset_recommender_config)
            response = http_post(url=url, headers=headers)
            log.info_payload("Server response", response, True)
            return response

    @task.sensor(on_execute_callback=on_execute_callback, on_retry_callback=on_retry_callback,
                 on_success_callback=on_success_recommendation_metadata_update_callback,
                 on_failure_callback=on_failure_callback, on_skipped_callback=on_skipped_callback,
                 poke_interval=WAIT_FOR_COMPLETION_POKE_INTERVAL, mode="reschedule",
                 task_id=WAIT_FOR_COMPLETION_ID, doc_md=WAIT_FOR_COMPLETION_DOC)
    def wait_for_completion() -> bool:
        with xcom_task_logging() as log:
            context = log.context
            url, headers = wait_for_completion_builder(dataset_recommender_auth.get_token(), context,
                                                       dataset_recommender_config)
            status_response = http_post(url=url, headers=headers)
            log.info_payload("Server response", status_response, True)
            status = DatasetRecommenderStatus(status_response["state"])
            dataset_id = context["params"]["id"]
            if status in FAILED_STATUSES:
                error_message = f"Recommender metadata update of dataset {dataset_id} ended with state '{status.value}'"
                if status_response.get("error"):
                    error_message += f": {status_response['error']}"
                log.error(error_message)
                raise AirflowFailException(error_message)
            log.info_payload(f"Dataset {dataset_id} recommender state", status.value)
            return status in COMPLETED_STATUSES

    update_recommender() >> wait_for_completion()


dataset_recommendation_metadata_update()
