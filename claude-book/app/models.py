"""Pydantic models for Claude Book API."""

from pydantic import BaseModel
from typing import Optional


class Book(BaseModel):
    """Represents a detected book."""
    title: str
    author: Optional[str] = None
    confidence: Optional[float] = None


class BookDetectionResponse(BaseModel):
    """Response from book detection endpoint."""
    detected_books: list[Book]
    total_count: int


class BookRecommendation(BaseModel):
    """A book recommendation."""
    title: str
    author: str
    reason: str
    genre: Optional[str] = None


class RecommendationResponse(BaseModel):
    """Response from recommendation endpoint."""
    based_on: list[str]
    recommendations: list[BookRecommendation]


class AnalyzeResponse(BaseModel):
    """Combined response for full analysis."""
    detected_books: list[Book]
    recommendations: list[BookRecommendation]
