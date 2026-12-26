
import os
import uuid
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from image_security import check_image
from ai import recognize_item
from matching import compare_items
from database import initialize, save_item, get_items

app = FastAPI(title="FindIt API")

os.makedirs("uploads", exist_ok=True)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/static", StaticFiles(directory="../frontend"), name="static")

initialize()


@app.get("/")
def home():
    from fastapi.responses import FileResponse
    return FileResponse("../frontend/index.html")


@app.post("/report")
async def report_item(
    item_type: str = Form(...),
    email: str = Form(...),
    photo: UploadFile = File(...)
):

    if item_type not in ["lost", "found"]:
        raise HTTPException(400, "Invalid item type")

    if not photo.content_type or not photo.content_type.startswith("image/"):
        raise HTTPException(400, "Please upload an image")

    content = await photo.read()

    if len(content) > 8 * 1024 * 1024:
        raise HTTPException(400, "Image must be under 8 MB")

    extension = ".jpg"
    filename = str(uuid.uuid4()) + extension
    image_path = os.path.join("uploads", filename)

    from PIL import Image
    from io import BytesIO

    try:
        image = Image.open(BytesIO(content)).convert("RGB")
        image.thumbnail((1200, 1200))
        image.save(image_path, "JPEG", quality=85)
    except Exception:
        raise HTTPException(400, "Invalid image file")

    try:
        features = recognize_item(image_path)

        opposite_type = (
            "found" if item_type == "lost" else "lost"
        )

        existing_items = get_items(opposite_type)

        matches = []

        for item in existing_items:

            score = compare_items(
                features,
                item["features"]
            )

            if score >= 50:
                matches.append({
                    "item_id": item["id"],
                    "similarity": score,
                    "image": "/uploads/" + item["image"],
                    "features": item["features"]
                })

        save_item(
            item_type,
            filename,
            email,
            features
        )

        return {
            "message": "Report submitted successfully",
            "features": features,
            "matches": sorted(
                matches,
                key=lambda x: x["similarity"],
                reverse=True
            )
        }

    except Exception as error:
        if os.path.exists(image_path):
            os.remove(image_path)

        raise HTTPException(
            500,
            "AI processing failed. Check your Groq API key and try again."
        )


@app.get("/health")
def health():
    return {"status": "FindIt backend running"}
