# Dataset Packaging Metadata Update Workflow

The Dataset Packaging Metadata Update Workflow (`DATASET_PACKAGING_METADATA_UPDATE`) passes edits to a dataset's descriptive metadata on to the Dataset Packaging service, so that an already packaged dataset reflects its current name, description, headline, keywords and fields of science. The packaged data itself is left as it is.

## Input

The workflow accepts the full set of dataset metadata, like every metadata update workflow. Only the name, headline, description, keywords and fields of science are sent to the Dataset Packaging service; all of the metadata is reported back to the platform on completion.

| Parameter | Type | Mandatory | Description |
| --------- | ---- | --------- | ----------- |
| id | string (uuid) | yes | Identifier of the packaged dataset to update. |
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
    A[Update Packaging Metadata] --> B((End))
```

#### Update Packaging Metadata

This task sends the metadata to the Dataset Packaging service. If the request is rejected, the workflow stops with a failure.

## Completion

When the update task succeeds, the workflow notifies the platform that the step is complete and passes back all of the metadata it received. Like the [Dataset Metadata Update](workflow-dataset-metadata-update.md) workflow, it isn't part of the onboarding chain; the platform starts it when a dataset's metadata is edited.
