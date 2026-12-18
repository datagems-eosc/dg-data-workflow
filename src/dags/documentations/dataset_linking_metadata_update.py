DAG_DISPLAY_NAME = "Dataset Linking Metadata Update"

UPDATE_LINKING_ID = "update_linking"

UPDATE_LINKING_DOC = """
# Update Linking

Asks the Dataset Linking service, in a single request, to bring its data for the dataset in line with the
dataset's current metadata. Fails if the request is rejected.
On success, reports the step as complete to the platform together with every metadata parameter the run
received.
"""
