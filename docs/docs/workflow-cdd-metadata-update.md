# Cross-Dataset Discovery Metadata Update Workflow

The Cross-Dataset Discovery Metadata Update Workflow (`CDD_METADATA_UPDATE`) brings a dataset's discovery entries in line with its edited metadata. It first updates the dataset's discovery profile, then has Cross-Dataset Discovery re-index the dataset-level entries from it. File-level entries are left as they are.

## Input

The workflow accepts the full set of dataset metadata, like every metadata update workflow. Only the name, headline, description, keywords and fields of science are used to update the discovery profile; all of the metadata is reported back to the platform on completion.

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

When the update is complete, the workflow notifies the platform that the step is complete and passes back all of the metadata it received. It is one of the workflows the platform starts when a dataset's metadata is edited; see [Dataset Metadata Update](workflow-dataset-metadata-update.md).
