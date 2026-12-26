
import os
import json
import base64
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def recognize_item(image_path):

    with open(image_path, "rb") as image_file:
        image_data = base64.b64encode(
            image_file.read()
        ).decode("utf-8")

    prompt = """
    Analyze this lost or found object.

    Return ONLY valid JSON with these fields:
    {
      "item_name": "object name",
      "category": "category",
      "color": "main color",
      "brand": "brand or unknown",
      "shape": "shape",
      "material": "material",
      "visible_features": ["feature 1", "feature 2"],
      "description": "short description"
    }

    Do not guess hidden details.
    Use unknown when a feature cannot be identified.
    """

    result = client.chat.completions.create(
        model="qwen/qwen3.8-27b",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": (
                                "data:image/jpeg;base64,"
                                + image_data
                            )
                        }
                    }
                ]
            }
        ],
        temperature=0.2,
        max_completion_tokens=800,
        response_format={"type": "json_object"}
    )

    return json.loads(
        result.choices[0].message.content
    )
