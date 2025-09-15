import base64
from io import BytesIO
from PIL import Image
from fastapi.responses import StreamingResponse
from google import genai
from config import GEMINI_API_KEY as api_key
from prompt import linkedin_prompt, instagram_prompt, twitter_prompt
from fastapi import APIRouter, File, Form, UploadFile, HTTPException
from google.generativeai import types

api_key = api_key
client = genai.Client(api_key=api_key)

router = APIRouter()


@router.post("/generate-profile-picture")
async def generate_profile_picture(platform: str = Form(...), file: UploadFile = File(...)):
    prompts = {
                "LinkedIn": linkedin_prompt,
                "Instagram": instagram_prompt,
                "Twitter": twitter_prompt,
              }

    if platform not in prompts:
        raise HTTPException(status_code=400, detail="Invalid platform")

    content = await file.read()
    prompt = prompts[platform]

    image_part = types.Part(
        inline_data=types.Blob(
                                mime_type=file.content_type,
                                data=content
                              )
                           )

    response = client.models.generate_content(
                                                model="gemini-2.5-flash-image-preview",
                                                contents=[
                                                types.Part.from_text(prompt),
                                                types.Part.from_data(mime_type="image/jpeg", data=content),
                                                        ]               
                                            )

    for candidate in response.candidates:
        for part in candidate.content.parts:
            if part.inline_data:
                image = Image.open(BytesIO(part.inline_data.data))
                output_path = f"generated_{platform}.png"
                image.save(output_path)
                return {"message": "Image generated", "file": output_path}

    raise HTTPException(status_code=500, detail="No image generated")