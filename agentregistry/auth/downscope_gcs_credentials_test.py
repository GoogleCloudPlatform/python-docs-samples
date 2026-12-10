# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from unittest import mock

import google.auth
from google.auth.exceptions import RefreshError
import pytest

import downscope_gcs_credentials


def test_downscope_gcs_credentials(capsys: pytest.CaptureFixture[str]) -> None:
    fake_source_creds = mock.create_autospec(
        google.auth.credentials.Credentials, instance=True, spec_set=True
    )

    with (
        mock.patch.object(
            downscope_gcs_credentials.google.auth,
            "default",
            autospec=True,
            return_value=(fake_source_creds, "test-project"),
        ) as mock_default,
        mock.patch.object(
            downscope_gcs_credentials.downscoped,
            "CredentialAccessBoundary",
            wraps=downscope_gcs_credentials.downscoped.CredentialAccessBoundary,
        ) as mock_cab,
        mock.patch.object(
            downscope_gcs_credentials.downscoped.Credentials,
            "refresh",
            autospec=True,
        ) as mock_refresh,
    ):
        downscope_gcs_credentials.downscope_gcs_credentials(
            bucket_name="example-bucket"
        )

    mock_default.assert_called_once_with(
        scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    mock_refresh.assert_called_once()
    rules = mock_cab.call_args.kwargs["rules"]
    assert len(rules) == 1
    assert rules[0].to_json() == {
        "availableResource": (
            "//storage.googleapis.com/projects/_/buckets/example-bucket"
        ),
        "availablePermissions": ["inRole:roles/storage.objectViewer"],
    }
    out = capsys.readouterr().out
    assert "Downscoped credentials for bucket example-bucket" in out


def test_downscope_gcs_credentials_refresh_error(
    capsys: pytest.CaptureFixture[str],
) -> None:
    fake_source_creds = mock.create_autospec(
        google.auth.credentials.Credentials, instance=True, spec_set=True
    )

    with (
        mock.patch.object(
            downscope_gcs_credentials.google.auth,
            "default",
            autospec=True,
            return_value=(fake_source_creds, "test-project"),
        ),
        mock.patch.object(
            downscope_gcs_credentials.downscoped.Credentials,
            "refresh",
            autospec=True,
            side_effect=RefreshError("token exchange failed"),
        ),
    ):
        downscope_gcs_credentials.downscope_gcs_credentials(
            bucket_name="example-bucket"
        )

    err = capsys.readouterr().err
    assert err.startswith("error: ")
    assert "example-bucket" in err
