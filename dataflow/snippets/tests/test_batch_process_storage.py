#  Copyright 2026 Google LLC
#
#  Licensed under the Apache License, Version 2.0 (the "License");
#  you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
#  Unless required by applicable law or agreed to in writing, software
#  distributed under the License is distributed on an "AS IS" BASIS,
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#  See the License for the specific language governing permissions and
#  limitations under the License.

from typing import Iterator
import uuid

from google.cloud import storage

import pytest

from ..batch_process_storage import run

SALES_CSV = """order_id,product,amount
1001,widget,19.99
1002,gadget,5.49
1003,widget,19.99
1004,gizmo,42.00
"""

storage_client = storage.Client()


@pytest.fixture(scope="function")
def bucket_name() -> Iterator[str]:
    bucket = storage_client.create_bucket(f"test-bucket-{uuid.uuid4()}")
    try:
        yield bucket.name
    finally:
        bucket.delete(force=True)


def test_batch_process_storage(bucket_name: str) -> None:
    bucket = storage_client.bucket(bucket_name)
    bucket.blob("input/sales.csv").upload_from_string(SALES_CSV)

    run(
        [
            f"--input=gs://{bucket_name}/input/*.csv",
            f"--output=gs://{bucket_name}/output/sales",
        ]
    )

    # Ensure the pipeline wrote the aggregated results to Cloud Storage.
    blobs = list(storage_client.list_blobs(bucket_name, prefix="output/"))
    assert blobs
    rows = []
    for blob in blobs:
        assert blob.name.startswith("output/sales-")
        assert blob.name.endswith(".csv")
        lines = blob.download_as_text().splitlines()
        assert lines[0] == "product,total_sales"
        rows.extend(lines[1:])
    assert sorted(rows) == ["gadget,5.49", "gizmo,42.00", "widget,39.98"]
