DAG_DISPLAY_NAME = "Register Dataset to Recommender"

IMPORT_DATASET_ID = "import_dataset"

IMPORT_DATASET_DOC = """
Submits the dataset to the Dataset Recommender, which starts adding it to its recommendation index.
"""

WAIT_FOR_COMPLETION_ID = "wait_for_completion"

WAIT_FOR_COMPLETION_DOC = """
Polls the Dataset Recommender until the dataset is in the recommendation index.
Succeeds when the state is `succeeded`, `already_indexed` or `indexed`, keeps polling while it is `running`,
and fails when the state is `failed` or `not_found`.
"""
