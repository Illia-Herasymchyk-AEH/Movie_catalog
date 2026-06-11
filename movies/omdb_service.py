from __future__ import annotations

import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def fetch_movie_from_omdb(title: str) -> dict | None:
    api_key = getattr(settings, 'OMDB_API_KEY', 'trilogy')
    url = 'http://www.omdbapi.com/'
    params = {
        't': title.strip(),
        'apikey': api_key,
        'type': 'movie',
        'plot': 'short',
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        logger.error(f"OMDb API request failed for '{title}': {e}")
        return None

    if data.get('Response') == 'False':
        logger.warning(f"OMDb: Movie not found — '{title}': {data.get('Error')}")
        return None

    official_rating = _parse_imdb_rating(data.get('imdbRating', 'N/A'))

    poster_url = data.get('Poster', '')
    if poster_url == 'N/A':
        poster_url = ''

    director = data.get('Director', 'Unknown')
    if director == 'N/A':
        director = 'Unknown'

    description = data.get('Plot', '')
    if description == 'N/A':
        description = ''

    return {
        'title': data.get('Title', title.strip()),
        'director': director,
        'description': description,
        'poster_url': poster_url,
        'official_rating': official_rating,
    }


def _parse_imdb_rating(rating_str: str) -> int:
    try:
        rating = float(rating_str)
        return max(1, min(10, round(rating)))
    except (ValueError, TypeError):
        return 5


def search_movies_on_omdb(query: str) -> list[str]:
    api_key = getattr(settings, 'OMDB_API_KEY', 'trilogy')
    url = 'http://www.omdbapi.com/'
    params = {
        's': query.strip(),
        'apikey': api_key,
        'type': 'movie',
    }

    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        logger.error(f"OMDb Search API request failed for '{query}': {e}")
        return []

    if data.get('Response') == 'False':
        return []

    search_results = data.get('Search', [])
    titles = []
    for item in search_results:
        title = item.get('Title')
        if title and title.strip():
            clean_title = title.strip()
            if clean_title not in titles:
                titles.append(clean_title)
                if len(titles) == 4:
                    break

    return titles
