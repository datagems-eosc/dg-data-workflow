# Dataset Packaging Metadata Update Workflow

The Dataset Packaging Metadata Update Workflow (`DATASET_PACKAGING_METADATA_UPDATE`) passes edits to a dataset's descriptive metadata on to the Dataset Packaging service, so that an already packaged dataset reflects its current name, description, headline, keywords and fields of science. The packaged data itself is left as it is.

## Input

| Parameter | Type | Mandatory | Description |
| --------- | ---- | --------- | ----------- |
| id | string (uuid) | yes | Identifier of the packaged dataset to update. |
| name | string | yes | Name of the dataset. |
| description | string | yes | Full description of the dataset. |
| headline | string | yes | Short summary of the dataset. |
| keywords | array of strings | yes | Keywords describing the dataset. |
| fields_of_science | array of strings | yes | Fields of science that the dataset relates to. |
| workflow_process_step_information | object | yes | Tracking information for the platform process step that this run belongs to. Supplied automatically by the platform. See [Platform Integration](integration.md). |

## Tasks

```mermaid
flowchart LR
    A[Update Packaging Metadata] --> B((End))
```

#### Update Packaging Metadata

This task sends the metadata to the Dataset Packaging service. If the request is rejected, the workflow stops with a failure.

## Completion

When the update task succeeds, the workflow notifies the platform that the step is complete. Like the [Dataset Metadata Update](workflow-dataset-metadata-update.md) workflow, it isn't part of the onboarding chain; the platform starts it when a dataset's metadata is edited.
