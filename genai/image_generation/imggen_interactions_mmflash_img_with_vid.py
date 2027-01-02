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
    # [START googlegenaisdk_interactions_imggen_mmflash_img_with_vid]
    import base64
    import os

    from google import genai
    from google.genai.interactions import (
        ImageResponseFormat,
        TextContent,
        VideoContent,
    )

    client = genai.Client()

    # A video on 'The ABCs of agent building'
    video_uri = "https://www.youtube.com/watch?v=rjoMZyxncUI"

    interaction = client.interactions.create(
        model="gemini-nano-banana-3",
        store=False,
        input=[
            VideoContent(uri=video_uri, mime_type="video/mp4"),
            TextContent(
                text="Generate an infographic of the topics covered in this video."
            ),
        ],
        response_format=ImageResponseFormat(mime_type="image/png"),
    )

    output_path = ""
    if interaction.output_image and interaction.output_image.data:
        output_dir = "output_folder"
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, "video-image.png")
        with open(output_path, "wb") as f:
            f.write(base64.b64decode(interaction.output_image.data))

    # [END googlegenaisdk_interactions_imggen_mmflash_img_with_vid]
    return output_path


if __name__ == "__main__":
    create_interaction()
