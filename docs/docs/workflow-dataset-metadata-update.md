# Dataset Metadata Update Workflow

The Dataset Metadata Update Workflow (`DATASET_METADATA_UPDATE`) applies changes to the descriptive metadata of a dataset that is already registered, such as its name, description or keywords. It changes only the dataset's metadata properties in Data Model Management; the data itself and its profile are left as they are.

## Input

The metadata parameters describe the dataset's complete descriptive metadata as it should be after the update. A parameter that is left empty clears the current value.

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
| countries | array of strings | no | Countries that the dataset relates to. The first one is stored as the dataset's country; an empty list removes it. |
| cite_as | string | no | Preferred citation for the dataset. |
| url | string (uri) | no | Address where the dataset is published. |
| workflow_process_step_information | object | yes | Tracking information for the platform process step that this run belongs to. Supplied automatically by the platform. See [Platform Integration](integration.md). |

## Tasks

```mermaid
flowchart LR
    A[Fetch Dataset] --> B{Has any metadata changed?}
    B -- Yes --> C[Update Dataset Metadata]
    B -- No --> D((End))
    C --> D
```

#### Fetch Dataset

This task retrieves the dataset's current representation from the Data Model Management service.

#### Update Dataset Metadata

This task compares the provided metadata with the stored values and applies only the ones that differ to the dataset's properties. Clearing a value that is currently set counts as a change. The updated representation is then sent back to Data Model Management. If nothing has changed, no update is sent and the task completes successfully.

## Completion

When the update task succeeds, the workflow notifies the platform that the step is complete and passes back all of the metadata it received. This workflow isn't part of the onboarding chain; the platform starts it whenever a dataset's metadata is edited.
