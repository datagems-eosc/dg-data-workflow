DAG_DISPLAY_NAME = "Recommender Metadata Update"

UPDATE_RECOMMENDER_ID = "update_recommender"

UPDATE_RECOMMENDER_DOC = """
# Update Recommender

Asks the Dataset Recommender to refresh the dataset with its current metadata. The Recommender re-reads the
metadata from Data Model Management and re-indexes the dataset.
"""

WAIT_FOR_COMPLETION_ID = "wait_for_completion"

WAIT_FOR_COMPLETION_DOC = """
# Wait for Completion

Polls the Dataset Recommender until the dataset is back in the recommendation index.
Succeeds when the state is `succeeded`, `already_indexed` or `indexed`, keeps polling while it is `running`,
and fails when the state is `failed` or `not_found`.
On success, reports the step as complete to the platform together with every metadata parameter the run
received.
"""
