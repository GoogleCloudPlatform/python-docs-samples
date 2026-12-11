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

# [START agentregistry_auth_downscope_gcs_credentials]
import sys

import google.auth
from google.auth import downscoped
from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request


def downscope_gcs_credentials(
    bucket_name: str = "BUCKET_NAME",
) -> None:
    """Restricts a Cloud Storage token with a Credential Access Boundary."""
    source_creds, _ = google.auth.default(
        scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )

    access_boundary_rule = downscoped.AccessBoundaryRule(
        available_resource=(
            f"//storage.googleapis.com/projects/_/buckets/{bucket_name}"
        ),
        available_permissions=["inRole:roles/storage.objectViewer"],
    )
    cab = downscoped.CredentialAccessBoundary(rules=[access_boundary_rule])

    downscoped_creds = downscoped.Credentials(
        source_credentials=source_creds,
        credential_access_boundary=cab,
    )
    try:
        downscoped_creds.refresh(Request())
    except RefreshError as err:
        print(
            f"error: failed to refresh downscoped credentials for bucket "
            f"{bucket_name}: {err}",
            file=sys.stderr,
        )
        return
    print(
        f"Downscoped credentials for bucket {bucket_name} "
        f"(expiry: {downscoped_creds.expiry})"
    )
# [END agentregistry_auth_downscope_gcs_credentials]


if __name__ == "__main__":
    downscope_gcs_credentials()
