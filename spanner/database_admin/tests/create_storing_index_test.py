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
import uuid

from google.api_core import exceptions
from google.cloud import spanner_admin_database_v1
import pytest
from spanner_database_admin import add_column
from spanner_database_admin import create_database
from spanner_database_admin import create_storing_index

from . import conftest

PROJECT_ID = "example-project-id"
INSTANCE_ID = "example-instance"
DATABASE_ID = "example-db"
ADMIN_CLIENT = "google.cloud.spanner_admin_database_v1.DatabaseAdminClient"


@mock.patch(ADMIN_CLIENT, autospec=True)
def test_create_storing_index_success(
    mock_client_class: mock.MagicMock, capsys: pytest.CaptureFixture[str]
) -> None:
    mock_client_class.return_value.database_path.return_value = (
        f"projects/{PROJECT_ID}/instances/{INSTANCE_ID}/databases/{DATABASE_ID}"
    )

    create_storing_index.create_storing_index(PROJECT_ID, INSTANCE_ID, DATABASE_ID)

    client = mock_client_class.return_value
    client.database_path.assert_called_once_with(PROJECT_ID, INSTANCE_ID, DATABASE_ID)
    client.update_database_ddl.assert_called_once()
    request = client.update_database_ddl.call_args.kwargs["request"]
    assert request.database == client.database_path.return_value
    (statement,) = request.statements
    assert "CREATE INDEX AlbumsByAlbumTitle2 ON Albums(AlbumTitle)" in statement
    assert "STORING (MarketingBudget)" in statement
    out, err = capsys.readouterr()
    assert f"Resource ID: {DATABASE_ID}" in out
    assert "Index Name: AlbumsByAlbumTitle2" in out
    assert PROJECT_ID not in out
    assert err == ""


@pytest.mark.parametrize(
    "error, expected_prefix",
    [
        (TimeoutError("deadline"), "error: timed out waiting for the operation"),
        (
            exceptions.FailedPrecondition("exists"),
            "error: storing index 'AlbumsByAlbumTitle2' already exists",
        ),
        (
            exceptions.PermissionDenied("denied"),
            "error: failed to create storing index 'AlbumsByAlbumTitle2'",
        ),
    ],
)
@mock.patch(ADMIN_CLIENT, autospec=True)
def test_create_storing_index_errors(
    mock_client_class: mock.MagicMock,
    capsys: pytest.CaptureFixture[str],
    error: Exception,
    expected_prefix: str,
) -> None:
    mock_client_class.return_value.database_path.return_value = (
        f"projects/{PROJECT_ID}/instances/{INSTANCE_ID}/databases/{DATABASE_ID}"
    )
    if isinstance(error, TimeoutError):
        mock_client_class.return_value.update_database_ddl.return_value.result.side_effect = (
            error
        )
    else:
        mock_client_class.return_value.update_database_ddl.side_effect = error

    create_storing_index.create_storing_index(PROJECT_ID, INSTANCE_ID, DATABASE_ID)

    _out, err = capsys.readouterr()
    assert err.startswith(expected_prefix)
    assert PROJECT_ID not in err


@mock.patch(ADMIN_CLIENT, autospec=True)
def test_create_storing_index_cli_entrypoint(
    mock_client_class: mock.MagicMock,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    mock_client_class.return_value.database_path.return_value = (
        f"projects/{PROJECT_ID}/instances/{INSTANCE_ID}/databases/{DATABASE_ID}"
    )
    monkeypatch.setattr(
        "sys.argv",
        [
            "create_storing_index.py",
            "--project-id",
            PROJECT_ID,
            "--instance-id",
            INSTANCE_ID,
            "--database-id",
            DATABASE_ID,
        ],
    )

    runpy.run_module("spanner_database_admin.create_storing_index", run_name="__main__")

    assert "Index Name: AlbumsByAlbumTitle2" in capsys.readouterr().out


# Live integration test: skipped unless RUN_INTEGRATION_TESTS=true is set along with
# GOOGLE_CLOUD_PROJECT, SPANNER_INSTANCE_ID, and SPANNER_DATABASE_ID (the shared test
# configuration requires all three).
@conftest.live_only
def test_create_storing_index_live(capsys: pytest.CaptureFixture[str]) -> None:
    admin = spanner_admin_database_v1.DatabaseAdminClient()
    temp_db_id = f"example-sti-{uuid.uuid4().hex[:6]}"
    db_path = admin.database_path(
        conftest.LIVE_PROJECT_ID, conftest.LIVE_INSTANCE_ID, temp_db_id
    )
    try:
        create_database.create_database(
            conftest.LIVE_PROJECT_ID, conftest.LIVE_INSTANCE_ID, temp_db_id
        )
        add_column.add_column(
            conftest.LIVE_PROJECT_ID, conftest.LIVE_INSTANCE_ID, temp_db_id
        )
        capsys.readouterr()
        create_storing_index.create_storing_index(
            conftest.LIVE_PROJECT_ID, conftest.LIVE_INSTANCE_ID, temp_db_id
        )
        out, err = capsys.readouterr()
        assert err == ""
        assert conftest.LIVE_PROJECT_ID not in out
        assert "Index Name: AlbumsByAlbumTitle2" in out
    finally:
        try:
            admin.drop_database(database=db_path)
        except exceptions.NotFound:
            pass
