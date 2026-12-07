from airflow.sdk import Param

from configurations import DatasetDiscoveryConfig

DAG_ID = "CDD_METADATA_UPDATE"

DAG_PARAMS = {
    "id": Param("00000000-0000-0000-0000-000000000000", type=["string"], format="uuid"),
    "name": Param(None, type=["null", "string"]),
    "headline": Param(None, type=["null", "string"]),
    "description": Param(None, type=["null", "string"]),
    "keywords": Param(None, type=["null", "array"]),
    "fields_of_science": Param(None, type=["null", "array"]),
    "workflow_process_step_information": Param(type="object"),
}

DAG_TAGS = ["CDD_Ingest", "DatasetMetadataUpdate", ]

WAIT_FOR_COMPLETION_POKE_INTERVAL = DatasetDiscoveryConfig().options.poke_interval
