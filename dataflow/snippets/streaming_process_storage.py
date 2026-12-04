#!/usr/bin/env python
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

# [START dataflow_streaming_process_storage]
import argparse
from typing import List, Optional, Tuple

import apache_beam as beam
from apache_beam.io import fileio
from apache_beam.io import PubsubMessage
from apache_beam.options.pipeline_options import PipelineOptions
from apache_beam.transforms import window


def to_gcs_path(message: PubsubMessage) -> str:
    """Builds a gs:// path from a notification's attributes."""
    attrs = message.attributes
    return f"gs://{attrs['bucketId']}/{attrs['objectId']}"


def parse_record(line: str) -> Tuple[str, float]:
    """Parses a CSV line into a (product, amount) tuple."""
    _, product, amount = line.split(",")
    return product, float(amount)


def run(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--subscription",
        required=True,
        help="Pub/Sub subscription, such as projects/PROJECT/subscriptions/SUB",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Folder for output, such as gs://bucket/output/",
    )
    known_args, pipeline_args = parser.parse_known_args(argv)
    options = PipelineOptions(pipeline_args, streaming=True)

    with beam.Pipeline(options=options) as pipeline:
        (
            pipeline
            | "ReadNotifications"
            >> beam.io.ReadFromPubSub(
                subscription=known_args.subscription, with_attributes=True
            )
            | "KeepNewObjects"
            >> beam.Filter(
                lambda msg: msg.attributes.get("eventType") == "OBJECT_FINALIZE"
            )
            | "ToPath" >> beam.Map(to_gcs_path)
            | "ReadNewFiles" >> beam.io.ReadAllFromText(skip_header_lines=1)
            | "Parse" >> beam.Map(parse_record)
            | "Window" >> beam.WindowInto(window.FixedWindows(60))
            | "SumByProduct" >> beam.CombinePerKey(sum)
            | "Format" >> beam.MapTuple(lambda product, total: f"{product},{total:.2f}")
            | "WriteToGCS"
            >> fileio.WriteToFiles(
                path=known_args.output,
                file_naming=fileio.default_file_naming(prefix="sales", suffix=".csv"),
                sink=fileio.TextSink,
            )
        )


if __name__ == "__main__":
    run()
# [END dataflow_streaming_process_storage]
