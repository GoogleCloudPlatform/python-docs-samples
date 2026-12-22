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
    # [START googlegenaisdk_interactions_imggen_mmflash_txt_and_img_with_txt]
    import base64
    import os

    from google import genai
    from google.genai.interactions import ImageResponseFormat, TextResponseFormat

    client = genai.Client()
    interaction = client.interactions.create(
        model="gemini-nano-banana-3",
        store=False,
        input=(
            "Generate an illustrated recipe for paella. Create images to go "
            "alongside the text as you generate the recipe."
        ),
        response_format=[
            TextResponseFormat(),
            ImageResponseFormat(mime_type="image/png"),
        ],
    )

    output_dir = "output_folder"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "paella-recipe.md")
    with open(output_path, "w", encoding="utf-8") as fp:
        image_index = 1
        for step in interaction.steps or []:
            if step.type == "model_output":
                for item in step.content or []:
                    if item.type == "text" and item.text:
                        fp.write(item.text)
                    elif item.type == "image" and item.data:
                        image_name = f"example-image-{image_index}.png"
                        with open(os.path.join(output_dir, image_name), "wb") as img_fp:
                            img_fp.write(base64.b64decode(item.data))
                        fp.write(f"![image]({image_name})")
                        image_index += 1

    # [END googlegenaisdk_interactions_imggen_mmflash_txt_and_img_with_txt]
    return output_path


if __name__ == "__main__":
    create_interaction()
