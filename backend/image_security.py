
import hashlib
import sqlite3
from pathlib import Path
from PIL import Image
from PIL.ExifTags import TAGS

DB_PATH = Path(__file__).parent / "image_checks.db"


def get_image_hash(file_path):
    """Create a SHA-256 hash of the uploaded image."""
    hasher = hashlib.sha256()

    with open(file_path, "rb") as image_file:
        for chunk in iter(lambda: image_file.read(8192), b""):
            hasher.update(chunk)

    return hasher.hexdigest()


def check_image(file_path):
    """
    Validate the image and flag exact duplicate uploads.
    Returns a dictionary with the check results.
    """
    try:
        with Image.open(file_path) as image:
            image.verify()

        with Image.open(file_path) as image:
            if image.format not in ["JPEG", "PNG", "WEBP"]:
                return {
                    "accepted": False,
                    "reason": "Only JPG, PNG and WEBP images are allowed."
                }

            if image.width < 200 or image.height < 200:
                return {
                    "accepted": False,
                    "reason": "Image resolution is too small."
                }

            exif = image.getexif()
            camera_make = exif.get(271)  # Camera manufacturer
            camera_model = exif.get(272)  # Camera model
            software = exif.get(305)      # Editing software

        image_hash = get_image_hash(file_path)

        with sqlite3.connect(DB_PATH) as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS image_hashes (
                    image_hash TEXT PRIMARY KEY,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            existing = connection.execute(
                "SELECT image_hash FROM image_hashes WHERE image_hash = ?",
                (image_hash,)
            ).fetchone()

            if existing:
                return {
                    "accepted": False,
                    "reason": "This exact image has already been uploaded."
                }

            connection.execute(
                "INSERT INTO image_hashes (image_hash) VALUES (?)",
                (image_hash,)
            )

        warnings = []

        if not camera_make and not camera_model:
            warnings.append(
                "Camera information is missing. Please verify this photo."
            )

        if software:
            warnings.append(
                f"Image software metadata found: {software}"
            )

        return {
            "accepted": True,
            "warnings": warnings,
            "camera_make": camera_make,
            "camera_model": camera_model,
            "software": software
        }

    except Exception:
        return {
            "accepted": False,
            "reason": "Invalid or unreadable image file."
        }
