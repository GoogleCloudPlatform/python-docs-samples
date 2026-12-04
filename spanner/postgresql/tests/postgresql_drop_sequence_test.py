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
from google.cloud import spanner_admin_database_v1
import pytest
from spanner_postgresql import postgresql_create_sequence
from spanner_postgresql import postgresql_drop_sequence

from . import conftest

PROJECT_ID = "example-project-id"
INSTANCE_ID = "example-instance"
DATABASE_ID = "example-pg-db"
ADMIN_CLIENT = "google.cloud.spanner_admin_database_v1.DatabaseAdminClient"


@mock.patch(ADMIN_CLIENT, autospec=True)
def test_drop_postgresql_sequence_success(
    mock_client_class: mock.MagicMock, capsys: pytest.CaptureFixture[str]
) -> None:
    mock_client_class.return_value.instance_path.return_value = (
        f"projects/{PROJECT_ID}/instances/{INSTANCE_ID}"
    )
    mock_client_class.return_value.database_path.return_value = (
        f"projects/{PROJECT_ID}/instances/{INSTANCE_ID}/databases/{DATABASE_ID}"
    )
    postgresql_drop_sequence.drop_postgresql_sequence(
        PROJECT_ID, INSTANCE_ID, DATABASE_ID
    )

    req = mock_client_class.return_value.update_database_ddl.call_args.kwargs["request"]
    assert len(req.statements) == 2
    out, err = capsys.readouterr()
    assert f"Resource ID: {DATABASE_ID}" in out
    assert "Dropped Sequence: Seq" in out
    assert PROJECT_ID not in out
    assert err == ""


@pytest.mark.parametrize(
    "error, expected_prefix",
    [
        (
            exceptions.FailedPrecondition("in use"),
            "error: sequence 'Seq' is still referenced or missing",
        ),
        (
            TimeoutError("deadline"),
            "error: timed out waiting to drop PostgreSQL sequence 'Seq'",
        ),
        (
            exceptions.PermissionDenied("denied"),
            "error: failed to drop PostgreSQL sequence 'Seq'",
        ),
    ],
)
@mock.patch(ADMIN_CLIENT, autospec=True)
def test_drop_postgresql_sequence_errors(
    mock_client_class: mock.MagicMock,
    capsys: pytest.CaptureFixture[str],
    error: Exception,
    expected_prefix: str,
) -> None:
    mock_client_class.return_value.instance_path.return_value = (
        f"projects/{PROJECT_ID}/instances/{INSTANCE_ID}"
    )
    mock_client_class.return_value.database_path.return_value = (
        f"projects/{PROJECT_ID}/instances/{INSTANCE_ID}/databases/{DATABASE_ID}"
    )
    if isinstance(error, TimeoutError):
        mock_client_class.return_value.update_database_ddl.return_value.result.side_effect = (
            error
        )
    else:
        mock_client_class.return_value.update_database_ddl.side_effect = error

    postgresql_drop_sequence.drop_postgresql_sequence(
        PROJECT_ID, INSTANCE_ID, DATABASE_ID
    )

    _out, err = capsys.readouterr()
    assert err.startswith(expected_prefix)
    assert PROJECT_ID not in err


@mock.patch(ADMIN_CLIENT, autospec=True)
def test_drop_postgresql_sequence_cli_entrypoint(
    mock_client_class: mock.MagicMock,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    mock_client_class.return_value.instance_path.return_value = (
        f"projects/{PROJECT_ID}/instances/{INSTANCE_ID}"
    )
    mock_client_class.return_value.database_path.return_value = (
        f"projects/{PROJECT_ID}/instances/{INSTANCE_ID}/databases/{DATABASE_ID}"
    )
    monkeypatch.setattr(
        "sys.argv",
        [
            "postgresql_drop_sequence.py",
            "--project-id",
            PROJECT_ID,
            "--instance-id",
            INSTANCE_ID,
            "--database-id",
            DATABASE_ID,
        ],
    )

    runpy.run_module("spanner_postgresql.postgresql_drop_sequence", run_name="__main__")

    assert "Dropped Sequence: Seq" in capsys.readouterr().out


# Live integration test: skipped unless RUN_INTEGRATION_TESTS=true is set along with
# GOOGLE_CLOUD_PROJECT, SPANNER_INSTANCE_ID, and SPANNER_PG_DATABASE_ID.
@conftest.live_only
def test_drop_postgresql_sequence_live(capsys: pytest.CaptureFixture[str]) -> None:
    admin = spanner_admin_database_v1.DatabaseAdminClient()
    db_path = admin.database_path(
        conftest.LIVE_PROJECT_ID,
        conftest.LIVE_INSTANCE_ID,
        conftest.LIVE_DATABASE_ID,
    )
    admin.update_database_ddl(
        request={
            "database": db_path,
            "statements": [
                "DROP TABLE IF EXISTS Customers",
                "DROP SEQUENCE IF EXISTS Seq",
            ],
        }
    ).result(timeout=240)
    try:
        postgresql_create_sequence.create_postgresql_sequence(
            conftest.LIVE_PROJECT_ID,
            conftest.LIVE_INSTANCE_ID,
            conftest.LIVE_DATABASE_ID,
        )
        capsys.readouterr()
        postgresql_drop_sequence.drop_postgresql_sequence(
            conftest.LIVE_PROJECT_ID,
            conftest.LIVE_INSTANCE_ID,
            conftest.LIVE_DATABASE_ID,
        )
        out, err = capsys.readouterr()
        assert err == ""
        assert conftest.LIVE_PROJECT_ID not in out
        assert "Dropped Sequence: Seq" in out
    finally:
        admin.update_database_ddl(
            request={
                "database": db_path,
                "statements": [
                    "DROP TABLE IF EXISTS Customers",
                    "DROP SEQUENCE IF EXISTS Seq",
                ],
            }
        ).result(timeout=240)
