import ast
import uuid
from datetime import datetime
from typing import Any

from jinja2 import Template

from common.types import AnalyticalPatternNode, AnalyticalPatternGraph, AnalyticalPatternEdge
from common.types.profiled_dataset import DatasetResponse
from configurations.analytical_pattern_templates import REGISTER_DATASET_TEMPLATE, LOAD_DATASET_TEMPLATE


class AnalyticalPatternParser:
    def __init__(self):
        pass

    def gen_register_dataset(self, values: dict[str, Any]) -> dict[str, Any]:
        template = Template(REGISTER_DATASET_TEMPLATE)
        return ast.literal_eval(template.render(**values))

    def gen_load_dataset(self, values: dict[str, Any]) -> dict[str, Any]:
        template = Template(LOAD_DATASET_TEMPLATE)
        return ast.literal_eval(template.render(**values))

    @staticmethod
    def _user_node(user_id: str | None) -> AnalyticalPatternNode:
        # Same shape as the register/load templates: the User node id is the user id, repeated as userId.
        if not user_id:
            return AnalyticalPatternNode(labels=["User"], properties={}, excluded_properties=[],
                                         serialized_properties=[])
        return AnalyticalPatternNode(labels=["User"], properties={"userId": str(user_id)}, id=str(user_id),
                                     excluded_properties=[], serialized_properties=[])

    @staticmethod
    def user_node_dict(user_id: str) -> dict[str, Any]:
        return AnalyticalPatternParser._user_node(user_id).to_dict()

    @staticmethod
    def drop_null_properties(analytical_pattern: dict[str, Any]) -> dict[str, Any]:
        """Removes null-valued properties from every node and edge of an AP graph (the AP format allows no nulls).

        Accepts either {"ap": {...}} or the bare {"nodes": [...], "edges": [...]} graph and edits it in place.
        """

        def strip(value: Any) -> Any:
            if isinstance(value, dict):
                return {k: strip(v) for k, v in value.items() if v is not None}
            return value

        graph = analytical_pattern.get("ap", analytical_pattern)
        for item in [*graph.get("nodes", []), *graph.get("edges", [])]:
            if isinstance(item.get("properties"), dict):
                item["properties"] = strip(item["properties"])
        return analytical_pattern

    def gen_update_dataset_streaming(self, dataset_id: str, date: datetime) -> dict[str, Any]:
        ap_node = AnalyticalPatternNode(labels=["Analytical_Pattern"], properties={
            "description": "Analytical Pattern to update a dataset",
            "name": "Update Dataset AP",
            "process": "update",
            "publishedDate": date.strftime("%Y-%m-%d"),
            "startTime": date.strftime("%H:%M:%S")
        }, excluded_properties=[], serialized_properties=[])
        operator_node = AnalyticalPatternNode(labels=["DataModelManagement_Operator"], properties={
            "description": "An operator to update a dataset into DataGEMS",
            "name": "Update Operator",
            "command": "update",
            "publishedDate": date.strftime("%Y-%m-%d"),
            "software": {},
            "startTime": date.strftime("%H:%M:%S"),
            "step": 1
        }, excluded_properties=[], serialized_properties=[])
        user_node = AnalyticalPatternNode(labels=["User"], properties={
            "userId": "Airflow Scheduled Task"
        }, excluded_properties=[], serialized_properties=[])
        task_node = AnalyticalPatternNode(labels=["Task"], properties={
            "description": "Task to update a dataset",
            "name": "Dataset Updating Task"
        }, excluded_properties=[], serialized_properties=[])
        dataset_node = AnalyticalPatternNode(labels=["sc:Dataset"], properties={},
                                             id=uuid.UUID(dataset_id),
                                             excluded_properties=[], serialized_properties=[])
        graph = AnalyticalPatternGraph(nodes=[ap_node, operator_node, user_node, task_node], edges=[
            AnalyticalPatternEdge.from_nodes(frm=ap_node, to=operator_node, labels=["consist_of"]),
            AnalyticalPatternEdge.from_nodes(frm=dataset_node, to=operator_node, labels=["input"]),
            AnalyticalPatternEdge.from_nodes(frm=user_node, to=task_node, labels=["request"]),
            AnalyticalPatternEdge.from_nodes(frm=task_node, to=ap_node, labels=["is_accomplished"])
        ])

        return graph.to_dict()

    def gen_update_dataset(self, values: DatasetResponse, date: datetime) -> dict[str, Any]:
        ap_node = AnalyticalPatternNode(labels=["Analytical_Pattern"], properties={
            "description": "Analytical Pattern to update a dataset",
            "name": "Update Dataset AP",
            "process": "update",
            "publishedDate": date.strftime("%Y-%m-%d"),
            "startTime": date.strftime("%H:%M:%S")
        }, excluded_properties=[], serialized_properties=[])
        operator_node = AnalyticalPatternNode(labels=["DataModelManagement_Operator"], properties={
            "description": "An operator to update a dataset into DataGEMS",
            "name": "Update Operator",
            "command": "update",
            "publishedDate": date.strftime("%Y-%m-%d"),
            "software": {},
            "startTime": date.strftime("%H:%M:%S"),
            "step": 1
        }, excluded_properties=[], serialized_properties=[])
        user_node = self._user_node(getattr(values, "uploadedBy", None))
        task_node = AnalyticalPatternNode(labels=["Task"], properties={
            "description": "Task to update a dataset",
            "name": "Dataset Updating Task"
        }, excluded_properties=[], serialized_properties=[])
        dataset_node = AnalyticalPatternNode(labels=[values.type], properties={},
                                             id=uuid.UUID(values.id),
                                             excluded_properties=[], serialized_properties=[])
        graph = AnalyticalPatternGraph(nodes=[ap_node, operator_node, user_node, task_node], edges=[
            AnalyticalPatternEdge.from_nodes(frm=ap_node, to=operator_node, labels=["consist_of"]),
            AnalyticalPatternEdge.from_nodes(frm=dataset_node, to=operator_node, labels=["input"]),
            AnalyticalPatternEdge.from_nodes(frm=user_node, to=task_node, labels=["request"]),
            AnalyticalPatternEdge.from_nodes(frm=task_node, to=ap_node, labels=["is_accomplished"])
        ])

        return graph.to_dict()
