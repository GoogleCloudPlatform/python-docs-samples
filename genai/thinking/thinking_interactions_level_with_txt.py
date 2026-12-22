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


def create_interaction() -> str:
    # [START googlegenaisdk_interactions_thinking_level_with_txt]
    from google import genai
    from google.genai.interactions import GenerationConfig

    client = genai.Client()
    interaction = client.interactions.create(
        model="gemini-4-neon",
        store=False,
        input="solve x^2 + 4x + 4 = 0",
        generation_config=GenerationConfig(
            thinking_level="high",
        ),
    )

    print(interaction.output_text)
    if interaction.usage:
        print(interaction.usage.total_thought_tokens)
        print(interaction.usage.total_tokens)
    # [END googlegenaisdk_interactions_thinking_level_with_txt]
    return interaction.output_text


if __name__ == "__main__":
    create_interaction()
