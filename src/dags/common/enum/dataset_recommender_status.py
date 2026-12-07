from enum import Enum


class DatasetRecommenderStatus(Enum):
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    ALREADY_INDEXED = "already_indexed"
    INDEXED = "indexed"
    FAILED = "failed"
    NOT_FOUND = "not_found"
