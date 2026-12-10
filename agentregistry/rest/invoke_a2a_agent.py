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

# [START agentregistry_rest_invoke_a2a_agent]
# [START agentregistry_rest_fetch_agent_resource]
import sys
from typing import Any
from urllib.parse import urlparse
import uuid

import google.auth
from google.auth.transport.requests import Request
from google.oauth2 import id_token
import httpx


def invoke_a2a_agent(
    project_id: str = "PROJECT_ID",
    location: str = "global",
    agent_id: str = "AGENT_ID",
) -> None:
    """Fetches a registered A2A agent from Agent Registry and sends a message.

    Note: Invoking non-googleapis.com endpoints (such as Cloud Run or IAP) uses
    id_token.fetch_id_token(), which requires a GCP metadata server or service
    account key and is not supported under local user ADC.
    """
    creds, _ = google.auth.default(
        scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    if not creds.valid:
        creds.refresh(Request())

    registry_url = (
        f"https://agentregistry.googleapis.com/v1/projects/{project_id}"
        f"/locations/{location}/agents/{agent_id}"
    )
    client = httpx.Client(timeout=60.0)
    try:
        reg_response = client.get(
            registry_url,
            # Send the OAuth bearer token and quota/billing project header.
            headers={
                "Authorization": f"Bearer {creds.token}",
                "X-Goog-User-Project": project_id,
            },
        )
        reg_response.raise_for_status()
    except httpx.HTTPError as err:
        print(f"error: failed to fetch agent {agent_id}: {err}", file=sys.stderr)
        client.close()
        return
    agent_resource = reg_response.json()
    # [END agentregistry_rest_fetch_agent_resource]

    # [START agentregistry_rest_extract_a2a_interface]
    card = agent_resource.get("card", {}).get("content", {})
    interfaces = card.get("supportedInterfaces") or (
        (agent_resource.get("protocols") or [{}])[0].get("interfaces", [])
    )
    iface = next(
        (
            i
            for i in interfaces
            if i.get("protocolBinding", "HTTP+JSON")
            in ("HTTP+JSON", "HTTP_JSON", "JSONRPC")
        ),
        None,
    )
    if iface is None:
        client.close()
        raise ValueError("No supported A2A interface found in the agent resource.")
    endpoint_url = iface["url"]
    binding = iface.get("protocolBinding", "HTTP+JSON")
    tenant = iface.get("tenant", "")
    # [END agentregistry_rest_extract_a2a_interface]

    # [START agentregistry_rest_prepare_a2a_headers]
    host = urlparse(endpoint_url).hostname or ""
    headers = {"Content-Type": "application/json", "A2A-Version": "1.0"}
    if host == "googleapis.com" or host.endswith(".googleapis.com"):
        headers["Authorization"] = f"Bearer {creds.token}"
        headers["X-Goog-User-Project"] = project_id
    else:
        # fetch_id_token() requires a GCP metadata server or service account key.
        oidc_audience = f"https://{host}"
        oidc_jwt = id_token.fetch_id_token(Request(), oidc_audience)
        headers["Authorization"] = f"Bearer {oidc_jwt}"
    # [END agentregistry_rest_prepare_a2a_headers]

    # [START agentregistry_rest_send_a2a_message]
    message = {
        "messageId": str(uuid.uuid4()),
        "role": "ROLE_USER",
        "parts": [{"text": "Summarize recent deployment status."}],
    }
    if binding == "JSONRPC":
        params: dict[str, Any] = {"message": message}
        if tenant:
            params["tenant"] = tenant
        payload: dict[str, Any] = {
            "jsonrpc": "2.0",
            "id": str(uuid.uuid4()),
            "method": "SendMessage",
            "params": params,
        }
        target_url = endpoint_url
    else:
        payload = {"message": message}
        prefix = f"/{tenant.strip('/')}" if tenant else ""
        target_url = f"{endpoint_url.rstrip('/')}{prefix}/message:send"

    try:
        response = client.post(target_url, headers=headers, json=payload)
        response.raise_for_status()
    except httpx.HTTPError as err:
        print(f"error: failed to send A2A message: {err}", file=sys.stderr)
        client.close()
        return
    body = response.json()
    if binding == "JSONRPC":
        if "error" in body:
            client.close()
            raise RuntimeError(f"JSON-RPC error: {body['error']}")
        send_message_response: dict[str, Any] = body["result"]
    else:
        send_message_response = body
    print(send_message_response)
    client.close()
    # [END agentregistry_rest_send_a2a_message]
# [END agentregistry_rest_invoke_a2a_agent]


if __name__ == "__main__":
    invoke_a2a_agent()
