import csv
import logging

from dataclasses import asdict, dataclass
from typing import Dict, List, Optional, Tuple


logger = logging.getLogger(__name__)

@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool

class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        """Initialize the recommender with a song catalog."""
        self.songs = songs

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        """Return up to k recommended songs for a user profile."""
        user_prefs = {
            "genre": user.favorite_genre,
            "mood": user.favorite_mood,
            "energy": user.target_energy,
            "likes_acoustic": user.likes_acoustic,
        }
        song_dicts = [asdict(song) for song in self.songs]
        ranked_songs = recommend_songs_with_confidence(user_prefs, song_dicts, k=k)
        song_lookup = {song.id: song for song in self.songs}

        return [song_lookup[int(song_dict["id"])] for song_dict, _, _, _ in ranked_songs]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        """Return a human-readable explanation for a song recommendation."""
        user_prefs = {
            "genre": user.favorite_genre,
            "mood": user.favorite_mood,
            "energy": user.target_energy,
            "likes_acoustic": user.likes_acoustic,
        }
        song_dict = asdict(song)
        score, reasons = score_song(user_prefs, song_dict)
        confidence = recommendation_confidence(user_prefs, song_dict, score=score)
        reason_text = "; ".join(reasons)
        return (
            f"{song.title} is a strong match for {user.favorite_genre} / {user.favorite_mood} "
            f"with confidence {confidence:.2f}. Reasons: {reason_text}."
        )


def _normalize_text(value: object) -> str:
    return str(value).strip().lower()


def _safe_float(value: object, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _energy_similarity(target_energy: float, song_energy: float) -> float:
    return max(0.0, 1.0 - abs(target_energy - song_energy))

def load_songs(csv_path: str) -> List[Dict]:
    """Load songs from a CSV file into a list of dictionaries."""
    numeric_fields = {
        "id",
        "energy",
        "tempo_bpm",
        "valence",
        "danceability",
        "acousticness",
        "instrumentalness",
        "speechiness",
    }

    try:
        with open(csv_path, mode="r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            songs: List[Dict] = []

            for row in reader:
                song: Dict = {}
                for key, value in row.items():
                    if key in numeric_fields and value != "":
                        if key == "id":
                            song[key] = int(float(value))
                        else:
                            song[key] = float(value)
                    else:
                        song[key] = value
                songs.append(song)

            return songs
    except FileNotFoundError:
        logger.error("File not found at %s", csv_path)
    except OSError as error:
        logger.error("Error reading %s: %s", csv_path, error)

    return []


def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """Score one song against user preferences and return score reasons."""
    total_score = 0.0
    reasons: List[str] = []

    user_genre = _normalize_text(user_prefs.get("genre", ""))
    song_genre = _normalize_text(song.get("genre", ""))
    if user_genre and user_genre == song_genre:
        total_score += 1.0
        reasons.append("genre match (+1.0)")

    user_mood = _normalize_text(user_prefs.get("mood", ""))
    song_mood = _normalize_text(song.get("mood", ""))
    if user_mood and user_mood == song_mood:
        total_score += 1.0
        reasons.append("mood match (+1.0)")

    target_energy = _safe_float(user_prefs.get("energy", 0.0))
    song_energy = _safe_float(song.get("energy", 0.0))
    energy_similarity = _energy_similarity(target_energy, song_energy)
    energy_points = 2.0 * energy_similarity
    total_score += energy_points
    reasons.append(f"energy similarity (+{energy_points:.2f})")

    return total_score, reasons


def recommendation_confidence(
    user_prefs: Dict, song: Dict, score: Optional[float] = None
) -> float:
    """Return a 0.0 to 1.0 confidence estimate for a recommendation."""
    user_genre = _normalize_text(user_prefs.get("genre", ""))
    song_genre = _normalize_text(song.get("genre", ""))
    user_mood = _normalize_text(user_prefs.get("mood", ""))
    song_mood = _normalize_text(song.get("mood", ""))

    genre_match = 1.0 if user_genre and user_genre == song_genre else 0.0
    mood_match = 1.0 if user_mood and user_mood == song_mood else 0.0

    target_energy = _safe_float(user_prefs.get("energy", 0.0))
    song_energy = _safe_float(song.get("energy", 0.0))
    energy_similarity = _energy_similarity(target_energy, song_energy)

    confidence = 0.20 + (0.25 * genre_match) + (0.25 * mood_match) + (0.30 * energy_similarity)
    if score is not None:
        confidence += 0.10 * max(0.0, min(score / 4.0, 1.0))

    return round(min(0.99, confidence), 2)

def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """Return the top-k songs ranked by recommendation score."""
    # Diversity penalties discourage repeated artists/genres in top results.
    artist_penalty_weight = 0.35
    genre_penalty_weight = 0.20

    candidates: List[Dict] = []
    for song in songs:
        base_score, reasons = score_song(user_prefs, song)
        candidates.append(
            {
                "song": song,
                "base_score": base_score,
                "base_reasons": reasons,
            }
        )

    selected: List[Tuple[Dict, float, str]] = []
    selected_artist_counts: Dict[str, int] = {}
    selected_genre_counts: Dict[str, int] = {}

    top_k = max(0, min(k, len(candidates)))

    for _ in range(top_k):
        best_index = -1
        best_adjusted_score = float("-inf")
        best_penalty = 0.0

        for index, candidate in enumerate(candidates):
            song = candidate["song"]
            artist = str(song.get("artist", "")).strip().lower()
            genre = str(song.get("genre", "")).strip().lower()

            artist_repeat_count = selected_artist_counts.get(artist, 0)
            genre_repeat_count = selected_genre_counts.get(genre, 0)

            penalty = (
                artist_repeat_count * artist_penalty_weight
                + genre_repeat_count * genre_penalty_weight
            )
            adjusted_score = candidate["base_score"] - penalty

            if adjusted_score > best_adjusted_score:
                best_adjusted_score = adjusted_score
                best_index = index
                best_penalty = penalty

        chosen = candidates.pop(best_index)
        chosen_song = chosen["song"]
        chosen_reasons = list(chosen["base_reasons"])

        if best_penalty > 0:
            chosen_reasons.append(f"diversity penalty (-{best_penalty:.2f})")

        selected.append((chosen_song, best_adjusted_score, ", ".join(chosen_reasons)))

        chosen_artist = str(chosen_song.get("artist", "")).strip().lower()
        chosen_genre = str(chosen_song.get("genre", "")).strip().lower()
        selected_artist_counts[chosen_artist] = selected_artist_counts.get(chosen_artist, 0) + 1
        selected_genre_counts[chosen_genre] = selected_genre_counts.get(chosen_genre, 0) + 1

    return selected


def recommend_songs_with_confidence(
    user_prefs: Dict, songs: List[Dict], k: int = 5
) -> List[Tuple[Dict, float, str, float]]:
    """Return ranked songs along with a confidence score for each result."""
    ranked_songs = recommend_songs(user_prefs, songs, k=k)
    results: List[Tuple[Dict, float, str, float]] = []

    for song, score, explanation in ranked_songs:
        confidence = recommendation_confidence(user_prefs, song, score=score)
        results.append((song, score, explanation, confidence))

    return results
