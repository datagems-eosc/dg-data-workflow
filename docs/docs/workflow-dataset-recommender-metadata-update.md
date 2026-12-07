# Recommender Metadata Update Workflow

The Recommender Metadata Update Workflow (`DATASET_RECOMMENDATION_METADATA_UPDATE`) asks the Dataset Recommender to refresh a dataset after its metadata was edited. The Recommender reads the dataset's current metadata from Data Model Management and indexes the dataset again, so its recommendations reflect the new metadata.

## Input

| Parameter | Type | Mandatory | Description |
| --------- | ---- | --------- | ----------- |
| id | string (uuid) | yes | Identifier of the dataset to update. |
| workflow_process_step_information | object | yes | Tracking information for the platform process step that this run belongs to. Supplied automatically by the platform. See [Platform Integration](integration.md). |

## Tasks

```mermaid
flowchart LR
    A[Update Recommender] --> B{Is the dataset indexed?}
    B -- No, check again later --> B
    B -- Yes --> C((End))
```

#### Update Recommender

This task asks the Dataset Recommender to refresh the dataset. If the request is rejected, for example because the dataset isn't in the Recommender, the workflow stops with a failure.

#### Wait for Completion

This task checks the dataset's indexing state at regular intervals until the dataset is indexed again, releasing its worker slot between checks. If indexing fails, the workflow stops with a failure.

## Completion

When the dataset is indexed again, the workflow notifies the platform that the step is complete. It is one of the workflows the platform starts when a dataset's metadata is edited; see [Dataset Metadata Update](workflow-dataset-metadata-update.md).
