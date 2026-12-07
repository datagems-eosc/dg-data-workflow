from airflow.sdk import Param

from configurations import DatasetRecommenderConfig

DAG_ID = "DATASET_RECOMMENDATION_METADATA_UPDATE"

DAG_PARAMS = {
    "id": Param("00000000-0000-0000-0000-000000000000", type=["string"], format="uuid"),
    "workflow_process_step_information": Param(type="object"),
}

DAG_TAGS = ["DatasetRecommendationRegistering", "DatasetMetadataUpdate", ]

WAIT_FOR_COMPLETION_POKE_INTERVAL = DatasetRecommenderConfig().options.poke_interval
