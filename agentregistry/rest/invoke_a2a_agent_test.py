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

from typing import Any
from unittest import mock

import httpx

import invoke_a2a_agent


def test_invoke_a2a_agent_http_json() -> None:
    fake_creds = mock.Mock()
    fake_creds.token = "fake-access-token"

    agent_resource = {
        "card": {
            "content": {
                "supportedInterfaces": [
                    {
                        "url": "https://aiplatform.googleapis.com/v1/agents/test",
                        "protocolBinding": "HTTP+JSON",
                        "tenant": "default",
                    }
                ]
            }
        }
    }
    expected_reply = {"message": {"parts": [{"text": "All systems nominal."}]}}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            assert request.headers["Authorization"] == "Bearer fake-access-token"
            assert request.headers["X-Goog-User-Project"] == "test-project"
            return httpx.Response(200, json=agent_resource)
        assert request.method == "POST"
        assert str(request.url) == (
            "https://aiplatform.googleapis.com/v1/agents/test/default/message:send"
        )
        assert request.headers["A2A-Version"] == "1.0"
        return httpx.Response(200, json=expected_reply)

    transport = httpx.MockTransport(handler)
    real_client = httpx.Client

    def client_factory(**kwargs: Any) -> httpx.Client:
        return real_client(transport=transport, **kwargs)

    with (
        mock.patch.object(
            invoke_a2a_agent.google.auth,
            "default",
            return_value=(fake_creds, "test-project"),
        ),
        mock.patch.object(
            invoke_a2a_agent.httpx,
            "Client",
            side_effect=client_factory,
        ),
    ):
        result = invoke_a2a_agent.invoke_a2a_agent(
            project_id="test-project",
            location="global",
            agent_id="test-agent",
        )

    assert result == expected_reply


def test_invoke_a2a_agent_jsonrpc_cloud_run() -> None:
    fake_creds = mock.Mock()
    fake_creds.token = "fake-access-token"

    agent_resource = {
        "protocols": [
            {
                "interfaces": [
                    {
                        "url": "https://my-agent-xyz.run.app",
                        "protocolBinding": "JSONRPC",
                    }
                ]
            }
        ]
    }
    expected_reply = {"task": {"id": "task-123"}}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            return httpx.Response(200, json=agent_resource)
        assert request.headers["Authorization"] == "Bearer fake-oidc-jwt"
        assert "X-Goog-User-Project" not in request.headers
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": "1", "result": expected_reply})

    transport = httpx.MockTransport(handler)
    real_client = httpx.Client

    def client_factory(**kwargs: Any) -> httpx.Client:
        return real_client(transport=transport, **kwargs)

    with (
        mock.patch.object(
            invoke_a2a_agent.google.auth,
            "default",
            return_value=(fake_creds, "test-project"),
        ),
        mock.patch.object(
            invoke_a2a_agent.id_token,
            "fetch_id_token",
            return_value="fake-oidc-jwt",
        ),
        mock.patch.object(
            invoke_a2a_agent.httpx,
            "Client",
            side_effect=client_factory,
        ),
    ):
        result = invoke_a2a_agent.invoke_a2a_agent(
            project_id="test-project",
            location="global",
            agent_id="test-agent",
        )

    assert result == expected_reply


def test_invoke_a2a_agent_no_supported_interface() -> None:
    fake_creds = mock.Mock()
    fake_creds.token = "fake-access-token"

    agent_resource = {
        "card": {
            "content": {
                "supportedInterfaces": [
                    {
                        "url": "https://example.com",
                        "protocolBinding": "GRPC",
                    }
                ]
            }
        }
    }

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=agent_resource)

    transport = httpx.MockTransport(handler)
    real_client = httpx.Client

    def client_factory(**kwargs: Any) -> httpx.Client:
        return real_client(transport=transport, **kwargs)

    with (
        mock.patch.object(
            invoke_a2a_agent.google.auth,
            "default",
            return_value=(fake_creds, "test-project"),
        ),
        mock.patch.object(
            invoke_a2a_agent.httpx,
            "Client",
            side_effect=client_factory,
        ),
    ):
        try:
            invoke_a2a_agent.invoke_a2a_agent(
                project_id="test-project",
                location="global",
                agent_id="test-agent",
            )
            raise AssertionError("Expected ValueError")
        except ValueError as err:
            assert "No supported A2A interface" in str(err)
