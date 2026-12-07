from airflow.sdk import Variable

from configurations.aai_core_config import AAICoreConfig


class DatasetPackagingConfig:
    class DatasetPackagingCoreConfig:
        class EndpointsConfig:
            def __init__(self, data: dict):
                self.add = data["add"]
                # Optional so the packaging DAG keeps working where the key is not configured yet.
                self.update = data.get("update")

        def __init__(self, data: dict):
            self.base_url = data.get("base_url")
            self.scope = data.get("scope")
            self.endpoints = self.EndpointsConfig(data.get("endpoints"))

    def __init__(self):
        self.login_client_id = Variable.get("dwo_aai_clientid")
        self.login_client_password = Variable.get("dwo_aai_clientsecret")
        aai_core = AAICoreConfig(Variable.get("aai", deserialize_json=True))
        self.login_url = aai_core.base_url
        self.options = self.DatasetPackagingCoreConfig(Variable.get("dataset_packaging", deserialize_json=True))


