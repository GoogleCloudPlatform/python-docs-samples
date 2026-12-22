# Copyright 2025 Google LLC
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


def create_interaction() -> str:
    # [START googlegenaisdk_interactions_textgen_with_txt]
    from google import genai

    client = genai.Client()
    interaction = client.interactions.create(
        model="gemini-helium",
        store=False,
        input="How does AI work?",
    )
    print(interaction.output_text)
    # Example response:
    # Okay, let's break down how AI works. It's a broad field, so I'll focus on the ...
    #
    # Here's a simplified overview:
    # ...
    # [END googlegenaisdk_interactions_textgen_with_txt]
    return interaction.output_text


if __name__ == "__main__":
    create_interaction()
