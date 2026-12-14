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

# [START agentregistry_client_configure_regional_endpoint]
from google.api_core import client_options
from google.cloud import agentregistry_v1


def configure_regional_endpoint(
    endpoint: str = "agentregistry.us-central1.rep.googleapis.com",
) -> agentregistry_v1.AgentRegistryClient:
    """Creates an AgentRegistryClient targeting a regional API endpoint."""
    options = client_options.ClientOptions(api_endpoint=endpoint)

    # Instantiate the client
    client = agentregistry_v1.AgentRegistryClient(client_options=options)
    return client
# [END agentregistry_client_configure_regional_endpoint]


if __name__ == "__main__":
    configure_regional_endpoint()
