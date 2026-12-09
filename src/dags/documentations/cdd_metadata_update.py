DAG_DISPLAY_NAME = "Cross-Dataset Discovery Metadata Update"

UPDATE_CDD_PROFILE_ID = "update_cdd_profile"

UPDATE_CDD_PROFILE_DOC = """
# Update CDD Profile

Sends the dataset's top-level metadata (name, headline, description, keywords, fields of science) to the Profiler,
which rewrites the dataset-level part of the dataset's discovery profile and returns the profile's path.
"""

UPDATE_CDD_ID = "update_cdd"

UPDATE_CDD_DOC = """
# Update Cross-Dataset Discovery

Asks Cross-Dataset Discovery to re-index the dataset-level entries from the updated profile. File-level entries
are left as they are.
"""

WAIT_FOR_COMPLETION_ID = "wait_to_complete_cdd_update"

WAIT_FOR_COMPLETION_DOC = """
# Wait for Completion

If Cross-Dataset Discovery returned a job, polls its status until it completes, and fails if the job fails.
Completes immediately when the update was done synchronously.
On success, reports the step as complete to the platform together with every metadata parameter the run
received.
"""
