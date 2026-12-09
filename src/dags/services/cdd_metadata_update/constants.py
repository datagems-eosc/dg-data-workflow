from airflow.sdk import Param

from configurations import DatasetDiscoveryConfig

DAG_ID = "CDD_METADATA_UPDATE"

DAG_PARAMS = {
    "id": Param("00000000-0000-0000-0000-000000000000", type=["string"], format="uuid"),
    "name": Param(None, type=["null", "string"]),
    "headline": Param(None, type=["null", "string"]),
    "description": Param(None, type=["null", "string"]),
    "keywords": Param(None, type=["null", "array"]),
    "license": Param(None, type=["null", "string"]),
    "fields_of_science": Param(None, type=["null", "array"]),
    "languages": Param(None, type=["null", "array"]),
    "countries": Param(None, type=["null", "array"]),
    "cite_as": Param(None, type=["null", "string"]),
    "url": Param(None, type=["null", "string"], format="uri"),
    "workflow_process_step_information": Param(type="object"),
}

DAG_TAGS = ["DatasetCddMetadataUpdate", ]

WAIT_FOR_COMPLETION_POKE_INTERVAL = DatasetDiscoveryConfig().options.poke_interval
