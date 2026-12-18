# Dataset Linking Metadata Update Workflow

The Dataset Linking Metadata Update Workflow (`DATASET_LINKING_METADATA_UPDATE`) asks the Dataset Linking service to bring its data for a dataset in line with the dataset's edited metadata, so that later linking reports use the new metadata.

## Input

The workflow accepts the full set of dataset metadata, like every metadata update workflow. The Dataset Linking service reads the dataset's metadata itself, so the metadata isn't sent to it; it is reported back to the platform on completion.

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
    A[Update Linking] --> B((End))
```

#### Update Linking

This task asks the Dataset Linking service to update its data for the dataset in a single request. The service completes the update before it responds, so there is nothing to wait for afterwards. If the request is rejected, the workflow stops with a failure.

## Completion

When the update succeeds, the workflow notifies the platform that the step is complete and passes back all of the metadata it received. It is one of the workflows the platform starts when a dataset's metadata is edited; see [Dataset Metadata Update](workflow-dataset-metadata-update.md).
