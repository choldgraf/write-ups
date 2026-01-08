"""FastAPI application for Claude Book."""

import anthropic
from fastapi import FastAPI, File, UploadFile, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path

from .models import (
    Book,
    BookDetectionResponse,
    BookRecommendation,
    RecommendationResponse,
    AnalyzeResponse,
)
from .vision import encode_image_bytes, detect_books_from_image
from .recommender import get_recommendations, get_recommendations_by_genre

# Initialize FastAPI app
app = FastAPI(
    title="Claude Book",
    description="AI-powered book detection and recommendation system",
    version="0.1.0",
)

# Setup static files and templates
BASE_DIR = Path(__file__).resolve().parent.parent
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

# Initialize Anthropic client
client = anthropic.Anthropic()


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Render the home page."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/detect", response_model=BookDetectionResponse)
async def detect_books(file: UploadFile = File(...)):
    """Detect books in an uploaded image.

    Args:
        file: Uploaded image file.

    Returns:
        BookDetectionResponse with list of detected books.
    """
    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_types)}"
        )

    # Read and encode image
    contents = await file.read()
    image_data, media_type = encode_image_bytes(contents, file.content_type)

    # Detect books
    books = detect_books_from_image(image_data, media_type, client)

    return BookDetectionResponse(
        detected_books=books,
        total_count=len(books),
    )


@app.post("/api/recommend", response_model=RecommendationResponse)
async def recommend_books(books: list[Book], num_recommendations: int = 5):
    """Get book recommendations based on a list of books.

    Args:
        books: List of books to base recommendations on.
        num_recommendations: Number of recommendations to return.

    Returns:
        RecommendationResponse with recommendations.
    """
    if not books:
        raise HTTPException(status_code=400, detail="No books provided")

    recommendations = get_recommendations(books, num_recommendations, client)

    return RecommendationResponse(
        based_on=[book.title for book in books],
        recommendations=recommendations,
    )


@app.get("/api/recommend/genre/{genre}", response_model=RecommendationResponse)
async def recommend_by_genre(genre: str, num_recommendations: int = 5):
    """Get book recommendations for a specific genre.

    Args:
        genre: Genre to get recommendations for.
        num_recommendations: Number of recommendations to return.

    Returns:
        RecommendationResponse with recommendations.
    """
    recommendations = get_recommendations_by_genre(
        genre, num_recommendations, client=client
    )

    return RecommendationResponse(
        based_on=[f"Genre: {genre}"],
        recommendations=recommendations,
    )


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_bookshelf(
    file: UploadFile = File(...),
    num_recommendations: int = 5
):
    """Full analysis: detect books and get recommendations in one call.

    Args:
        file: Uploaded image file.
        num_recommendations: Number of recommendations to return.

    Returns:
        AnalyzeResponse with detected books and recommendations.
    """
    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_types)}"
        )

    # Read and encode image
    contents = await file.read()
    image_data, media_type = encode_image_bytes(contents, file.content_type)

    # Detect books
    books = detect_books_from_image(image_data, media_type, client)

    # Get recommendations if books were detected
    recommendations = []
    if books:
        recommendations = get_recommendations(books, num_recommendations, client)

    return AnalyzeResponse(
        detected_books=books,
        recommendations=recommendations,
    )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "claude-book"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
