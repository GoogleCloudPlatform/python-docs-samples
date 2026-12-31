# Copyright 2016 Google LLC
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

from datetime import timedelta
import os
import re
from unittest import mock

from google.api_core.retry import Retry
from google.cloud import speech
import pytest

import transcribe_word_time_offsets

RESOURCES = os.path.join(os.path.dirname(__file__), "resources")


@Retry()
def test_transcribe_file_with_word_time_offsets(capsys: pytest.CaptureFixture) -> None:
    result = transcribe_word_time_offsets.transcribe_file_with_word_time_offsets(
        os.path.join(RESOURCES, "audio.raw")
    )
    out, _ = capsys.readouterr()

    print(out)
    match = re.search(r"Bridge, start_time: ([0-9.]+)", out, re.DOTALL | re.I)
    time = float(match.group(1))

    assert time > 0
    assert isinstance(result, speech.RecognizeResponse)
    assert result.results


@Retry()
def test_transcribe_gcs_with_word_time_offsets(capsys: pytest.CaptureFixture) -> None:
    result = transcribe_word_time_offsets.transcribe_gcs_with_word_time_offsets(
        "gs://python-docs-samples-tests/speech/audio.flac"
    )
    out, _ = capsys.readouterr()

    print(out)
    match = re.search(r"Bridge, start_time: ([0-9.]+)", out, re.DOTALL | re.I)
    time = float(match.group(1))

    assert time > 0
    assert isinstance(result, speech.LongRunningRecognizeResponse)
    assert result.results


def test_transcribe_gcs_with_word_time_offsets_multiple_results() -> None:
    expected_response = speech.LongRunningRecognizeResponse(
        results=[
            speech.SpeechRecognitionResult(
                alternatives=[
                    speech.SpeechRecognitionAlternative(
                        transcript="first segment",
                        confidence=0.95,
                        words=[
                            speech.WordInfo(
                                word="first",
                                start_time=timedelta(seconds=0),
                                end_time=timedelta(seconds=1),
                            )
                        ],
                    )
                ]
            ),
            speech.SpeechRecognitionResult(
                alternatives=[
                    speech.SpeechRecognitionAlternative(
                        transcript="second segment",
                        confidence=0.92,
                        words=[
                            speech.WordInfo(
                                word="second",
                                start_time=timedelta(seconds=1),
                                end_time=timedelta(seconds=2),
                            )
                        ],
                    )
                ]
            ),
        ]
    )
    mock_operation = mock.MagicMock()
    mock_operation.result.return_value = expected_response
    mock_client = mock.MagicMock()
    mock_client.long_running_recognize.return_value = mock_operation

    with mock.patch("google.cloud.speech.SpeechClient", return_value=mock_client):
        response = transcribe_word_time_offsets.transcribe_gcs_with_word_time_offsets(
            "gs://python-docs-samples-tests/speech/audio.flac"
        )

    assert response is expected_response
    assert isinstance(response, speech.LongRunningRecognizeResponse)
    assert len(response.results) == 2
    assert [r.alternatives[0].transcript for r in response.results] == [
        "first segment",
        "second segment",
    ]
