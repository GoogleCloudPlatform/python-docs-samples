# Copyright 2019 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
from unittest import mock

from google.api_core.retry import Retry
from google.cloud import speech
import pytest

from transcribe_multichannel import (
    transcribe_file_with_multichannel,
    transcribe_gcs_with_multichannel,
)

RESOURCES = os.path.join(os.path.dirname(__file__), "resources")


@Retry()
def test_transcribe_multichannel_file(capsys: pytest.CaptureFixture) -> None:
    response = transcribe_file_with_multichannel(os.path.join(RESOURCES, "multi.wav"))
    out, _ = capsys.readouterr()

    assert "how are you doing" in out
    assert isinstance(response, speech.RecognizeResponse)
    assert response.results


@Retry()
def test_transcribe_multichannel_gcs(capsys: pytest.CaptureFixture) -> None:
    response = transcribe_gcs_with_multichannel(
        "gs://cloud-samples-data/speech/multi.wav"
    )
    out, _ = capsys.readouterr()

    assert "how are you doing" in out
    assert isinstance(response, speech.RecognizeResponse)
    assert response.results


def test_transcribe_multichannel_returns_full_response() -> None:
    expected_response = speech.RecognizeResponse(
        results=[
            speech.SpeechRecognitionResult(
                channel_tag=1,
                alternatives=[
                    speech.SpeechRecognitionAlternative(transcript="channel one")
                ],
            ),
            speech.SpeechRecognitionResult(
                channel_tag=2,
                alternatives=[
                    speech.SpeechRecognitionAlternative(transcript="channel two")
                ],
            ),
        ]
    )
    with mock.patch(
        "google.cloud.speech.SpeechClient", autospec=True
    ) as mock_client_cls:
        mock_client_cls.return_value.recognize.return_value = expected_response
        file_response = transcribe_file_with_multichannel(
            os.path.join(RESOURCES, "multi.wav")
        )
        gcs_response = transcribe_gcs_with_multichannel(
            "gs://cloud-samples-data/speech/multi.wav"
        )

    for response in (file_response, gcs_response):
        assert response is expected_response
        assert isinstance(response, speech.RecognizeResponse)
        assert len(response.results) == 2
        assert [r.alternatives[0].transcript for r in response.results] == [
            "channel one",
            "channel two",
        ]


def test_transcribe_multichannel_empty_results() -> None:
    empty_response = speech.RecognizeResponse(results=[])

    with mock.patch(
        "google.cloud.speech.SpeechClient", autospec=True
    ) as mock_client_cls:
        mock_client_cls.return_value.recognize.return_value = empty_response
        file_response = transcribe_file_with_multichannel(
            os.path.join(RESOURCES, "multi.wav")
        )
        gcs_response = transcribe_gcs_with_multichannel(
            "gs://cloud-samples-data/speech/multi.wav"
        )

    assert file_response is empty_response
    assert gcs_response is empty_response
