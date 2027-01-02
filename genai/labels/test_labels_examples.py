# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import labels_example
import labels_interactions_example


def test_set_labels() -> None:
    response = labels_example.generate_content()
    assert response.text


def test_set_labels_interactions() -> None:
    interaction = labels_interactions_example.create_interaction()
    assert interaction.output_text
