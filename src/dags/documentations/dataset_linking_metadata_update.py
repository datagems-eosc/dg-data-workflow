DAG_DISPLAY_NAME = "Dataset Linking Metadata Update"

UPDATE_LINKING_ID = "update_linking"

UPDATE_LINKING_DOC = """
# Update Linking

Asks the Dataset Linking service to bring its data for the dataset in line with the dataset's current metadata.
"""

WAIT_FOR_COMPLETION_ID = "wait_to_complete_linking_update"

WAIT_FOR_COMPLETION_DOC = """
# Wait for Completion

If Dataset Linking returned a job, polls its status until it completes, and fails if the job fails.
Completes immediately when the update was done synchronously.
On success, reports the step as complete to the platform together with every metadata parameter the run
received.
"""
