# Recommender Metadata Update Workflow

The Recommender Metadata Update Workflow (`DATASET_RECOMMENDATION_METADATA_UPDATE`) asks the Dataset Recommender to refresh a dataset after its metadata was edited. The Recommender reads the dataset's current metadata from Data Model Management and indexes the dataset again, so its recommendations reflect the new metadata.

## Input

The workflow accepts the full set of dataset metadata, like every metadata update workflow. The Dataset Recommender reads the dataset's metadata itself, so the metadata isn't sent to it; it is reported back to the platform on completion.

| Parameter | Type | Mandatory | Description |
| --------- | ---- | --------- | ----------- |
| id | string (uuid) | yes | Identifier of the dataset to update. |
| name | string | no | Name of the dataset. |
| headline | string | no | Short summary of the dataset. |
| description | string | no | Full description of the dataset. |
| keywords | array of strings | no | Keywords describing the dataset. |
| license | string | no | License under which the dataset is distributed. |
| fields_of_science | array of strings | no | Fields of science that the dataset relates to. |
| languages | array of strings | no | Languages of the dataset's content. |
| countries | array of strings | no | Countries that the dataset relates to. |
| cite_as | string | no | Preferred citation for the dataset. |
| url | string (uri) | no | Address where the dataset is published. |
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

When the dataset is indexed again, the workflow notifies the platform that the step is complete and passes back all of the metadata it received. It is one of the workflows the platform starts when a dataset's metadata is edited; see [Dataset Metadata Update](workflow-dataset-metadata-update.md).
