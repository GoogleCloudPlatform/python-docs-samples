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

# [START googlegenaisdk_interactions_labels_example]
import os

from google import genai
from google.genai.interactions import Interaction

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION = os.getenv("LOCATION_ID", "global")
GEMINI_MODEL = os.getenv("GEMINI_MODEL_ID", "gemini-helium")


def create_interaction() -> Interaction:
    client = genai.Client(enterprise=True, project=PROJECT_ID, location=LOCATION)

    labels = {
        "environment": "testing",
        "feature": "genai",
        "model": "gemini",
    }

    interaction = client.interactions.create(
        model=GEMINI_MODEL,
        store=False,
        input="What is Generative AI?",
        labels=labels,
    )

    print(interaction.output_text)
    return interaction


# [END googlegenaisdk_interactions_labels_example]
