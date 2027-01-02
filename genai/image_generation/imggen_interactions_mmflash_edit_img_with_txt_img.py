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
    # [START googlegenaisdk_interactions_imggen_mmflash_edit_img_with_txt_img]
    import base64
    import os

    from google import genai
    from google.genai.interactions import (
        ImageContent,
        ImageResponseFormat,
        TextContent,
    )

    client = genai.Client()

    # Using an image of the Eiffel Tower with fireworks in the background.
    with open("test_resources/example-image-eiffel-tower.png", "rb") as f:
        image_b64 = base64.b64encode(f.read()).decode("utf-8")

    interaction = client.interactions.create(
        model="gemini-nano-banana-3",
        store=False,
        input=[
            ImageContent(data=image_b64, mime_type="image/png"),
            TextContent(text="Edit this image to make it look like a cartoon."),
        ],
        response_format=ImageResponseFormat(mime_type="image/png"),
    )

    output_path = ""
    if interaction.output_image and interaction.output_image.data:
        output_dir = "output_folder"
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, "cartoon-image.png")
        with open(output_path, "wb") as f:
            f.write(base64.b64decode(interaction.output_image.data))

    # [END googlegenaisdk_interactions_imggen_mmflash_edit_img_with_txt_img]
    return output_path


if __name__ == "__main__":
    create_interaction()
