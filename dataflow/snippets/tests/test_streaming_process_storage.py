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
from unittest import mock
import uuid

from apache_beam.io import PubsubMessage
from apache_beam.testing.test_stream import TestStream
from apache_beam.transforms.window import TimestampedValue

from google.cloud import storage

import pytest

from ..streaming_process_storage import run

SALES_CSV = """order_id,product,amount
1001,widget,19.99
1002,gadget,5.49
1003,widget,19.99
1004,gizmo,42.00
"""


@pytest.fixture(scope="session")
def storage_client() -> storage.Client:
    return storage.Client()


@pytest.fixture(scope="function")
def bucket_name(storage_client: storage.Client) -> Iterator[str]:
    bucket = storage_client.create_bucket(f"test-bucket-{uuid.uuid4()}")
    try:
        yield bucket.name
    finally:
        bucket.delete(force=True)


def notification(bucket_name: str, object_id: str, event_type: str) -> PubsubMessage:
    """Builds a message like the ones that Cloud Storage sends to Pub/Sub."""
    return PubsubMessage(
        data=b"",
        attributes={
            "bucketId": bucket_name,
            "objectId": object_id,
            "eventType": event_type,
        },
    )


def fake_notifications(bucket_name: str) -> TestStream:
    """Replaces ReadFromPubSub with a bounded stream of notifications."""
    return (
        TestStream()
        .advance_watermark_to(0)
        .add_elements(
            [
                TimestampedValue(
                    notification(bucket_name, "input/sales.csv", "OBJECT_FINALIZE"),
                    10,
                ),
                # The pipeline must ignore events other than OBJECT_FINALIZE.
                # This object doesn't exist, so reading it would fail.
                TimestampedValue(
                    notification(bucket_name, "input/deleted.csv", "OBJECT_DELETE"),
                    20,
                ),
            ]
        )
        .advance_watermark_to_infinity()
    )


def test_streaming_process_storage(
    storage_client: storage.Client, bucket_name: str
) -> None:
    bucket = storage_client.bucket(bucket_name)
    bucket.blob("input/sales.csv").upload_from_string(SALES_CSV)

    with mock.patch(
        "apache_beam.io.ReadFromPubSub",
        lambda **kwargs: fake_notifications(bucket_name),
    ):
        run(
            [
                "--subscription=projects/unused/subscriptions/unused",
                f"--output=gs://{bucket_name}/output/",
            ]
        )

    # Ensure the pipeline wrote the aggregated results to Cloud Storage.
    blobs = [
        blob
        for blob in storage_client.list_blobs(bucket_name, prefix="output/sales")
        if blob.name.endswith(".csv")
    ]
    assert blobs
    rows = []
    for blob in blobs:
        rows.extend(blob.download_as_text().splitlines())
    assert sorted(rows) == ["gadget,5.49", "gizmo,42.00", "widget,39.98"]
