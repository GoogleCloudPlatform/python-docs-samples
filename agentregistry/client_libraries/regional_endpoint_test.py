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

from google.auth import credentials as auth_credentials
import pytest
import regional_endpoint


@pytest.mark.parametrize(
    "endpoint",
    [
        "agentregistry.us-central1.rep.googleapis.com",
        "agentregistry.us.rep.googleapis.com",
    ],
)
def test_configure_regional_endpoint(endpoint: str) -> None:
    fake_creds = mock.create_autospec(
        auth_credentials.Credentials, instance=True
    )
    with mock.patch(
        "google.auth.default",
        autospec=True,
        return_value=(fake_creds, "test-project"),
    ):
        client = regional_endpoint.configure_regional_endpoint(
            endpoint=endpoint
        )

    assert client.api_endpoint == endpoint
