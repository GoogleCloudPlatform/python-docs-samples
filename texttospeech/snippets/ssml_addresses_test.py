#!/usr/bin/env python
# Copyright 2018 Google LLC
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
#

import os
import shutil

from ssml_addresses import main, ssml_to_audio, text_to_ssml


def test_text_to_ssml(capsys):
    # Read expected SSML output from resources
    with open("resources/example.ssml") as f:
        expected_ssml = f.read()

    # Assert plaintext converted to SSML
    input_text = "resources/example.txt"
    tested_ssml = text_to_ssml(input_text)
    assert expected_ssml == tested_ssml


def test_ssml_to_audio(capsys):
    # Read SSML input from resources
    with open("resources/example.ssml") as f:
        input_ssml = f.read()

    # Assert audio file generated
    ssml_to_audio(input_ssml)
    out, err = capsys.readouterr()

    # Assert MP3 file created
    assert os.path.isfile("test_example.mp3")
    assert "Audio content written to file test_example.mp3" in out

    # Delete MP3 test file
    os.remove("test_example.mp3")


def test_main(capsys, monkeypatch, tmp_path):
    # main() uses relative paths, so run it in a temporary directory
    (tmp_path / "resources").mkdir()
    shutil.copy("resources/example.txt", tmp_path / "resources")
    monkeypatch.chdir(tmp_path)

    main()
    out, err = capsys.readouterr()

    # Assert the audio is saved under the name passed by main()
    assert "Audio content written to file resources/example.mp3" in out
    assert os.stat("resources/example.mp3").st_size > 0
