from airflow.sdk import Param

from configurations import DatasetLinkingConfig

DAG_ID = "DATASET_LINKING_METADATA_UPDATE"

DAG_PARAMS = {
    "id": Param("00000000-0000-0000-0000-000000000000", type=["string"], format="uuid"),
    "workflow_process_step_information": Param(type="object"),
}

DAG_TAGS = ["DatasetLinkingReport", "DatasetMetadataUpdate", ]

WAIT_FOR_COMPLETION_POKE_INTERVAL = DatasetLinkingConfig().options.metadata_update_poke_interval
