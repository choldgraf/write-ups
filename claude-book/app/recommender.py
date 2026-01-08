"""Book recommendation system using Claude."""

import anthropic
import json
import re
from typing import Optional

from .models import Book, BookRecommendation


def get_recommendations(
    books: list[Book],
    num_recommendations: int = 5,
    client: Optional[anthropic.Anthropic] = None
) -> list[BookRecommendation]:
    """Get book recommendations based on a list of books.

    Args:
        books: List of books the user owns/likes.
        num_recommendations: Number of recommendations to generate.
        client: Optional Anthropic client instance.

    Returns:
        List of BookRecommendation objects.
    """
    if client is None:
        client = anthropic.Anthropic()

    if not books:
        return []

    # Format book list for the prompt
    book_list = "\n".join([
        f"- {book.title}" + (f" by {book.author}" if book.author else "")
        for book in books
    ])

    prompt = f"""Based on this collection of books, recommend {num_recommendations} new books the reader would likely enjoy:

Books in collection:
{book_list}

For each recommendation, provide:
1. Title and author
2. Genre/category
3. A brief reason why this book fits their taste

Return your response as a JSON array with this exact format:
```json
[
    {{
        "title": "Recommended Book Title",
        "author": "Author Name",
        "genre": "Genre/Category",
        "reason": "Brief explanation of why this recommendation fits"
    }}
]
```

Important:
- Recommend real books that exist
- Consider genres, themes, writing styles, and authors from their collection
- Provide diverse recommendations (don't recommend 5 books by the same author)
- The reason should be personalized to their collection
- Return ONLY the JSON array, no other text"""

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    response_text = message.content[0].text

    # Extract JSON from response
    json_match = re.search(r'\[[\s\S]*\]', response_text)
    if json_match:
        recs_data = json.loads(json_match.group())
    else:
        recs_data = []

    recommendations = []
    for rec in recs_data:
        recommendations.append(BookRecommendation(
            title=rec.get("title", "Unknown"),
            author=rec.get("author", "Unknown"),
            genre=rec.get("genre"),
            reason=rec.get("reason", ""),
        ))

    return recommendations


def get_recommendations_by_genre(
    genre: str,
    num_recommendations: int = 5,
    exclude_titles: Optional[list[str]] = None,
    client: Optional[anthropic.Anthropic] = None
) -> list[BookRecommendation]:
    """Get book recommendations for a specific genre.

    Args:
        genre: The genre to get recommendations for.
        num_recommendations: Number of recommendations to generate.
        exclude_titles: Titles to exclude from recommendations.
        client: Optional Anthropic client instance.

    Returns:
        List of BookRecommendation objects.
    """
    if client is None:
        client = anthropic.Anthropic()

    exclude_text = ""
    if exclude_titles:
        exclude_text = f"\n\nDo NOT recommend these books (user already has them):\n" + \
                       "\n".join(f"- {title}" for title in exclude_titles)

    prompt = f"""Recommend {num_recommendations} excellent books in the {genre} genre.

For each recommendation, provide:
1. Title and author
2. A brief reason why this book is worth reading

{exclude_text}

Return your response as a JSON array with this exact format:
```json
[
    {{
        "title": "Book Title",
        "author": "Author Name",
        "genre": "{genre}",
        "reason": "Brief explanation of why this book is great"
    }}
]
```

Return ONLY the JSON array, no other text."""

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    response_text = message.content[0].text

    # Extract JSON from response
    json_match = re.search(r'\[[\s\S]*\]', response_text)
    if json_match:
        recs_data = json.loads(json_match.group())
    else:
        recs_data = []

    recommendations = []
    for rec in recs_data:
        recommendations.append(BookRecommendation(
            title=rec.get("title", "Unknown"),
            author=rec.get("author", "Unknown"),
            genre=rec.get("genre", genre),
            reason=rec.get("reason", ""),
        ))

    return recommendations
