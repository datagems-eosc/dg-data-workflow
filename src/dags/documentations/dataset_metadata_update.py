DAG_DISPLAY_NAME = "Dataset Metadata Update"

FETCH_DATASET_ID = "fetch_dataset"

FETCH_DATASET_DOC = """
# Fetch Dataset

Retrieves the current analytical pattern of the dataset from Data Model Management.
"""

UPDATE_DATASET_METADATA_ID = "update_dataset_metadata"

UPDATE_DATASET_METADATA_DOC = """
# Update Dataset Metadata

Merges the provided metadata (name, headline, description, keywords, license, fields of science, languages,
country, cite as, url) into the dataset node properties and sends the updated analytical pattern back to
Data Model Management. The parameters carry the dataset's full metadata, so a parameter that is null or empty
clears the stored value. If nothing differs from the stored metadata, no update is sent.
On success, reports the step as complete to the platform together with every metadata parameter the run
received.
"""
