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

# [START dataflow_batch_process_storage]
import argparse
import csv
from typing import List, Optional, Tuple

import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions


def parse_record(line: str) -> Tuple[str, float]:
    """Parses a CSV line into a (product, amount) tuple."""
    _, product, amount = next(csv.reader([line]))
    return product, float(amount)


def run(argv: Optional[List[str]] = None) -> None:
    """Calculates total sales for each product from CSV files.

    Each input file must start with a header row, which the pipeline skips.
    Every other row must have three columns: order ID, product, and amount.
    Fields can be quoted, such as "widget, large", but can't contain line
    breaks. A blank line, a missing field, or a non-numeric amount causes the
    job to fail.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        required=True,
        help=(
            "CSV files with a header row and three columns: order ID, product, "
            "amount. Use a bucket path or glob, such as gs://bucket/input/*.csv"
        ),
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Bucket path prefix, such as gs://bucket/output/sales",
    )
    known_args, pipeline_args = parser.parse_known_args(argv)

    with beam.Pipeline(options=PipelineOptions(pipeline_args)) as pipeline:
        (
            pipeline
            | "ReadFromGCS"
            >> beam.io.ReadFromText(known_args.input, skip_header_lines=1)
            | "Parse" >> beam.Map(parse_record)
            | "SumByProduct" >> beam.CombinePerKey(sum)
            | "Format" >> beam.MapTuple(lambda product, total: f"{product},{total:.2f}")
            | "WriteToGCS"
            >> beam.io.WriteToText(
                known_args.output,
                file_name_suffix=".csv",
                header="product,total_sales",
            )
        )


if __name__ == "__main__":
    run()
# [END dataflow_batch_process_storage]
