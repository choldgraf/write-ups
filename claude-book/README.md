# Claude Book

AI-powered book detection and recommendation system using Claude Vision.

## Features

- **Book Detection**: Upload a photo of your bookshelf and Claude Vision will identify all visible books
- **OCR**: Reads book titles and authors from spines and covers
- **Smart Recommendations**: Get personalized book recommendations based on your collection

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set your Anthropic API key:
```bash
export ANTHROPIC_API_KEY=your_api_key_here
```

3. Run the server:
```bash
uvicorn app.main:app --reload
```

4. Open http://localhost:8000 in your browser

## API Endpoints

### `POST /api/detect`
Detect books in an uploaded image.

**Request**: Multipart form with `file` field containing an image.

**Response**:
```json
{
  "detected_books": [
    {"title": "Book Title", "author": "Author Name", "confidence": 0.95}
  ],
  "total_count": 1
}
```

### `POST /api/recommend`
Get recommendations based on a list of books.

**Request**:
```json
[
  {"title": "Book Title", "author": "Author Name"}
]
```

**Response**:
```json
{
  "based_on": ["Book Title"],
  "recommendations": [
    {"title": "Recommended Book", "author": "Author", "genre": "Fiction", "reason": "Similar themes..."}
  ]
}
```

### `GET /api/recommend/genre/{genre}`
Get recommendations for a specific genre.

### `POST /api/analyze`
Full analysis: detect books and get recommendations in one call.

**Request**: Multipart form with `file` field containing an image.

## Tech Stack

- **Backend**: FastAPI + Python
- **Vision/OCR**: Claude Vision API
- **Recommendations**: Claude LLM
- **Frontend**: Vanilla HTML/CSS/JavaScript

## License

MIT
