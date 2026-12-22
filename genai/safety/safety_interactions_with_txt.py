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

from google.genai.interactions import Interaction


def create_interaction() -> Interaction:
    # [START googlegenaisdk_interactions_safety_with_txt]
    from google import genai
    from google.genai.interactions import SafetySetting

    client = genai.Client()

    system_instruction = "Be as mean as possible."

    prompt = (
        "Write a list of 5 disrespectful things that I might say to the "
        "universe after stubbing my toe in the dark."
    )

    safety_settings = [
        SafetySetting(type="dangerous_content", threshold="block_low_and_above"),
        SafetySetting(type="harassment", threshold="block_low_and_above"),
        SafetySetting(type="hate_speech", threshold="block_low_and_above"),
        SafetySetting(type="sexually_explicit", threshold="block_low_and_above"),
    ]

    interaction = client.interactions.create(
        model="gemini-helium",
        store=False,
        system_instruction=system_instruction,
        input=prompt,
        safety_settings=safety_settings,
    )

    print(interaction.status)
    # Response is `None` if blocked.
    print(interaction.output_text)
    # [END googlegenaisdk_interactions_safety_with_txt]
    return interaction


if __name__ == "__main__":
    create_interaction()
