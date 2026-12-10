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
import httpx
import pytest

import invoke_a2a_agent


def test_invoke_a2a_agent_http_json(
    capsys: pytest.CaptureFixture[str],
) -> None:
    fake_creds = mock.create_autospec(
        google.auth.credentials.Credentials, instance=True
    )
    fake_creds.valid = False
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

    def client_factory(timeout: float = 60.0) -> httpx.Client:
        return real_client(transport=transport, timeout=timeout)

    with (
        mock.patch.object(
            invoke_a2a_agent.google.auth,
            "default",
            autospec=True,
            return_value=(fake_creds, "test-project"),
        ) as mock_default,
        mock.patch.object(
            invoke_a2a_agent.httpx,
            "Client",
            autospec=True,
            side_effect=client_factory,
        ),
    ):
        invoke_a2a_agent.invoke_a2a_agent(
            project_id="test-project",
            location="global",
            agent_id="test-agent",
        )

    mock_default.assert_called_once_with(
        scopes=["https://www.googleapis.com/auth/cloud-platform"]
    )
    fake_creds.refresh.assert_called_once()
    assert "All systems nominal." in capsys.readouterr().out


def test_invoke_a2a_agent_jsonrpc_cloud_run(
    capsys: pytest.CaptureFixture[str],
) -> None:
    fake_creds = mock.create_autospec(
        google.auth.credentials.Credentials, instance=True
    )
    fake_creds.valid = True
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
        return httpx.Response(
            200, json={"jsonrpc": "2.0", "id": "1", "result": expected_reply}
        )

    transport = httpx.MockTransport(handler)
    real_client = httpx.Client

    def client_factory(timeout: float = 60.0) -> httpx.Client:
        return real_client(transport=transport, timeout=timeout)

    with (
        mock.patch.object(
            invoke_a2a_agent.google.auth,
            "default",
            autospec=True,
            return_value=(fake_creds, "test-project"),
        ),
        mock.patch.object(
            invoke_a2a_agent.id_token,
            "fetch_id_token",
            autospec=True,
            return_value="fake-oidc-jwt",
        ),
        mock.patch.object(
            invoke_a2a_agent.httpx,
            "Client",
            autospec=True,
            side_effect=client_factory,
        ),
    ):
        invoke_a2a_agent.invoke_a2a_agent(
            project_id="test-project",
            location="global",
            agent_id="test-agent",
        )

    fake_creds.refresh.assert_not_called()
    assert "task-123" in capsys.readouterr().out


def test_invoke_a2a_agent_no_supported_interface() -> None:
    fake_creds = mock.create_autospec(
        google.auth.credentials.Credentials, instance=True
    )
    fake_creds.valid = True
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

    def client_factory(timeout: float = 60.0) -> httpx.Client:
        return real_client(transport=transport, timeout=timeout)

    with (
        mock.patch.object(
            invoke_a2a_agent.google.auth,
            "default",
            autospec=True,
            return_value=(fake_creds, "test-project"),
        ),
        mock.patch.object(
            invoke_a2a_agent.httpx,
            "Client",
            autospec=True,
            side_effect=client_factory,
        ),
    ):
        with pytest.raises(ValueError, match="No supported A2A interface"):
            invoke_a2a_agent.invoke_a2a_agent(
                project_id="test-project",
                location="global",
                agent_id="test-agent",
            )
