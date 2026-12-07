# Recommender Registration Workflow

The Recommender Registration Workflow (`DATASET_RECOMMENDATION_REGISTERING`) registers a dataset with the Dataset Recommender service, so that the dataset can be recommended to platform users.

## Input

| Parameter | Type | Format | Mandatory | Description |
| --------- | ---- | ------ | --------- | ----------- |
| id | string | uuid | yes | Identifier of the dataset to register. |
| workflow_process_step_information | object | | yes | Tracking information for the platform process step that this run belongs to. Supplied automatically by the platform. See [Platform Integration](integration.md). |

## Tasks

```mermaid
flowchart LR
    A[Import Dataset] --> B[Wait for Completion] --> C((End))
```

#### Import Dataset

This task submits the dataset to the Dataset Recommender service, which retrieves the dataset's information from the platform and starts adding the dataset to its recommendation catalogue.
If the request is rejected, the workflow stops with a failure.

#### Wait for Completion

The recommender adds the dataset in the background, so this task checks its progress at regular intervals. It finishes when the dataset is in the recommendation catalogue, including when the dataset was already there.
If the recommender reports that adding the dataset failed, or it has no record of the dataset, the workflow stops with a failure.

## Completion

When the dataset is in the recommendation catalogue, the workflow notifies the platform that the recommender registration step is complete. The platform then starts the next step of the dataset's lifecycle, the [Cross-Dataset Discovery Indexing](workflow-cross-dataset-discovery.md) workflow.
