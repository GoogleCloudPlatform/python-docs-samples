# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import runpy
from unittest import mock

from google.api_core import exceptions
from google.cloud import spanner
from google.cloud import spanner_v1
import pytest
from spanner_transactions import isolation_level

from . import conftest

PROJECT_ID = "example-project-id"
INSTANCE_ID = "example-instance"
DATABASE_ID = "example-db"
SPANNER_CLIENT = "google.cloud.spanner.Client"


def _setup_txn(mock_client_class: mock.MagicMock) -> mock.MagicMock:
    database = (
        mock_client_class.return_value.instance.return_value.database.return_value
    )
    txn = mock.MagicMock()
    database.run_in_transaction.side_effect = lambda fn, *a, **kw: fn(txn)
    return txn


@mock.patch(SPANNER_CLIENT, autospec=True)
def test_run_transaction_with_isolation_level_success(
    mock_client_class: mock.MagicMock, capsys: pytest.CaptureFixture[str]
) -> None:
    txn = _setup_txn(mock_client_class)
    txn.execute_sql.return_value = [("Total Junk",)]
    txn.execute_update.return_value = 1

    isolation_level.run_transaction_with_isolation_level(
        PROJECT_ID, INSTANCE_ID, DATABASE_ID
    )

    database = (
        mock_client_class.return_value.instance.return_value.database.return_value
    )
    assert (
        database.run_in_transaction.call_args.kwargs["isolation_level"]
        == spanner_v1.TransactionOptions.IsolationLevel.REPEATABLE_READ
    )
    out, err = capsys.readouterr()
    assert f"Resource ID: {DATABASE_ID}" in out
    assert "Previous Title: Total Junk" in out
    assert "Updated Rows: 1" in out
    assert PROJECT_ID not in out
    assert err == ""


@pytest.mark.parametrize(
    "error, expected_prefix",
    [
        (exceptions.NotFound("missing"), "error: database 'example-db'"),
        (
            exceptions.PermissionDenied("denied"),
            "error: isolation-level transaction failed",
        ),
        (
            ValueError("Album row not found."),
            "error: isolation-level transaction failed",
        ),
    ],
)
@mock.patch(SPANNER_CLIENT, autospec=True)
def test_run_transaction_with_isolation_level_errors(
    mock_client_class: mock.MagicMock,
    capsys: pytest.CaptureFixture[str],
    error: Exception,
    expected_prefix: str,
) -> None:
    database = (
        mock_client_class.return_value.instance.return_value.database.return_value
    )
    database.run_in_transaction.side_effect = error

    isolation_level.run_transaction_with_isolation_level(
        PROJECT_ID, INSTANCE_ID, DATABASE_ID
    )

    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith(expected_prefix)
    assert PROJECT_ID not in err


@mock.patch(SPANNER_CLIENT, autospec=True)
def test_run_transaction_with_isolation_level_cli_entrypoint(
    mock_client_class: mock.MagicMock,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    txn = _setup_txn(mock_client_class)
    txn.execute_sql.return_value = [("Total Junk",)]
    txn.execute_update.return_value = 1
    monkeypatch.setattr(
        "sys.argv",
        [
            "isolation_level.py",
            "--project-id",
            PROJECT_ID,
            "--instance-id",
            INSTANCE_ID,
            "--database-id",
            DATABASE_ID,
        ],
    )

    runpy.run_module("spanner_transactions.isolation_level", run_name="__main__")

    assert "Updated Rows: 1" in capsys.readouterr().out


# Live integration test: skipped unless RUN_INTEGRATION_TESTS=true is set along with
# GOOGLE_CLOUD_PROJECT, SPANNER_INSTANCE_ID, and SPANNER_DATABASE_ID.
@conftest.live_only
def test_run_transaction_with_isolation_level_live(
    capsys: pytest.CaptureFixture[str],
) -> None:
    client = spanner.Client(project=conftest.LIVE_PROJECT_ID)
    db = client.instance(conftest.LIVE_INSTANCE_ID).database(conftest.LIVE_DATABASE_ID)
    with db.batch() as batch:
        batch.insert_or_update(
            table="Albums",
            columns=("SingerId", "AlbumId", "AlbumTitle"),
            values=[(1, 1, "Total Junk")],
        )
    try:
        isolation_level.run_transaction_with_isolation_level(
            conftest.LIVE_PROJECT_ID,
            conftest.LIVE_INSTANCE_ID,
            conftest.LIVE_DATABASE_ID,
        )
        out, err = capsys.readouterr()
        assert err == ""
        assert conftest.LIVE_PROJECT_ID not in out
        assert "Updated Rows: 1" in out
    finally:
        with db.batch() as batch:
            batch.insert_or_update(
                table="Albums",
                columns=("SingerId", "AlbumId", "AlbumTitle"),
                values=[(1, 1, "Total Junk")],
            )
