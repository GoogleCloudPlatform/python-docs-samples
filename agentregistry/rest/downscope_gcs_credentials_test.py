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

import downscope_gcs_credentials


def test_downscope_gcs_credentials() -> None:
    fake_source_creds = mock.Mock()

    with (
        mock.patch.object(
            downscope_gcs_credentials.google.auth,
            "default",
            return_value=(fake_source_creds, "test-project"),
        ),
        mock.patch.object(
            downscope_gcs_credentials.downscoped.Credentials,
            "refresh",
        ) as mock_refresh,
    ):
        creds = downscope_gcs_credentials.downscope_gcs_credentials(
            bucket_name="example-bucket"
        )

    mock_refresh.assert_called_once()
    assert creds._source_credentials is fake_source_creds
    rules = creds._credential_access_boundary.rules
    assert len(rules) == 1
    assert (
        rules[0].available_resource
        == "//storage.googleapis.com/projects/_/buckets/example-bucket"
    )
    assert rules[0].available_permissions == ("inRole:roles/storage.objectViewer",)
