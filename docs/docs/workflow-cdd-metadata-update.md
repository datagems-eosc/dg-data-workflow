# Cross-Dataset Discovery Metadata Update Workflow

The Cross-Dataset Discovery Metadata Update Workflow (`CDD_METADATA_UPDATE`) brings a dataset's discovery entries in line with its edited metadata. It first updates the dataset's discovery profile, then has Cross-Dataset Discovery re-index the dataset-level entries from it. File-level entries are left as they are.

## Input

| Parameter | Type | Mandatory | Description |
| --------- | ---- | --------- | ----------- |
| id | string (uuid) | yes | Identifier of the dataset to update. |
| name | string | yes | Name of the dataset. |
| headline | string | yes | Short summary of the dataset. |
| description | string | yes | Full description of the dataset. |
| keywords | array of strings | yes | Keywords describing the dataset. |
| fields_of_science | array of strings | yes | Fields of science that the dataset relates to. |
| workflow_process_step_information | object | yes | Tracking information for the platform process step that this run belongs to. Supplied automatically by the platform. See [Platform Integration](integration.md). |

## Tasks

```mermaid
flowchart LR
    A[Update Discovery Profile] --> B[Update Cross-Dataset Discovery]
    B --> C{Is the update complete?}
    C -- No, check again later --> C
    C -- Yes --> D((End))
```

#### Update Discovery Profile

This task sends the dataset's metadata to the Profiler, which rewrites the dataset-level part of the dataset's discovery profile. If the dataset has no discovery profile, the workflow stops with a failure.

#### Update Cross-Dataset Discovery

This task asks Cross-Dataset Discovery to re-index the dataset-level entries from the updated profile.

#### Wait for Completion

If Cross-Dataset Discovery handles the update as a background job, this task checks the job's status at regular intervals until it completes, releasing its worker slot between checks. If the job fails, the workflow stops with a failure. If the update was done straight away, the task completes at once.

## Completion

When the update is complete, the workflow notifies the platform that the step is complete. It is one of the workflows the platform starts when a dataset's metadata is edited; see [Dataset Metadata Update](workflow-dataset-metadata-update.md).
