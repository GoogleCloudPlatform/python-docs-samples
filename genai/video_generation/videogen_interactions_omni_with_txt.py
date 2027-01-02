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


def create_interaction(output_gcs_uri: str) -> str:
    # [START googlegenaisdk_interactions_videogen_omni_with_txt]
    from google import genai
    from google.genai.interactions import (
        GenerationConfig,
        TextContent,
        VideoConfig,
        VideoResponseFormat,
    )

    client = genai.Client()

    # TODO(developer): Update and un-comment below line
    # output_gcs_uri = "gs://your-bucket/your-prefix/"

    interaction = client.interactions.create(
        model="gemini-omni-1.2-flash",
        store=False,
        input=[TextContent(text="a cat reading a book")],
        response_format=[
            VideoResponseFormat(
                delivery="uri",
                gcs_uri=output_gcs_uri,
                aspect_ratio="16:9",
                resolution="720p",
                duration="5s",
            )
        ],
        generation_config=GenerationConfig(
            video_config=VideoConfig(task="text_to_video"),
        ),
    )

    output_uri = interaction.output_video.uri if interaction.output_video else ""
    if output_uri:
        print(output_uri)

    # [END googlegenaisdk_interactions_videogen_omni_with_txt]
    return output_uri


if __name__ == "__main__":
    create_interaction(output_gcs_uri="gs://your-bucket/your-prefix/")
