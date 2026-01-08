"""Book detection and OCR using Claude Vision API."""

import anthropic
import base64
import json
import re
from pathlib import Path
from typing import Optional

from .models import Book


def encode_image(image_path: str) -> tuple[str, str]:
    """Encode an image file to base64.

    Args:
        image_path: Path to the image file.

    Returns:
        Tuple of (base64_data, media_type)
    """
    path = Path(image_path)
    suffix = path.suffix.lower()

    media_type_map = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }

    media_type = media_type_map.get(suffix, "image/jpeg")

    with open(path, "rb") as f:
        image_data = base64.standard_b64encode(f.read()).decode("utf-8")

    return image_data, media_type


def encode_image_bytes(image_bytes: bytes, content_type: str) -> tuple[str, str]:
    """Encode image bytes to base64.

    Args:
        image_bytes: Raw image bytes.
        content_type: MIME type of the image.

    Returns:
        Tuple of (base64_data, media_type)
    """
    image_data = base64.standard_b64encode(image_bytes).decode("utf-8")
    return image_data, content_type


def detect_books_from_image(
    image_data: str,
    media_type: str,
    client: Optional[anthropic.Anthropic] = None
) -> list[Book]:
    """Detect books in an image using Claude Vision.

    Args:
        image_data: Base64 encoded image data.
        media_type: MIME type of the image.
        client: Optional Anthropic client instance.

    Returns:
        List of detected Book objects.
    """
    if client is None:
        client = anthropic.Anthropic()

    prompt = """Analyze this image and identify all visible books. For each book you can see:

1. Read the title from the spine or cover
2. Read the author name if visible
3. Estimate your confidence level (0.0 to 1.0) in the reading

Return your response as a JSON array with this exact format:
```json
[
    {
        "title": "Book Title",
        "author": "Author Name or null if not visible",
        "confidence": 0.95
    }
]
```

Important:
- Only include books where you can read at least part of the title
- If a title is partially obscured, include what you can read with lower confidence
- If you can't read any books clearly, return an empty array []
- Do not make up or guess book titles - only report what you can actually read
- Return ONLY the JSON array, no other text"""

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_data,
                        },
                    },
                    {
                        "type": "text",
                        "text": prompt,
                    },
                ],
            }
        ],
    )

    response_text = message.content[0].text

    # Extract JSON from response
    json_match = re.search(r'\[[\s\S]*\]', response_text)
    if json_match:
        books_data = json.loads(json_match.group())
    else:
        books_data = []

    books = []
    for book_data in books_data:
        books.append(Book(
            title=book_data.get("title", "Unknown"),
            author=book_data.get("author"),
            confidence=book_data.get("confidence"),
        ))

    return books


def detect_books_from_file(
    image_path: str,
    client: Optional[anthropic.Anthropic] = None
) -> list[Book]:
    """Detect books from an image file.

    Args:
        image_path: Path to the image file.
        client: Optional Anthropic client instance.

    Returns:
        List of detected Book objects.
    """
    image_data, media_type = encode_image(image_path)
    return detect_books_from_image(image_data, media_type, client)
