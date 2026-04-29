from src.evaluation import EvaluationCase, evaluate_reliability
from src.recommender import Song, UserProfile, Recommender, recommendation_confidence

def make_small_recommender() -> Recommender:
    songs = [
        Song(
            id=1,
            title="Test Pop Track",
            artist="Test Artist",
            genre="pop",
            mood="happy",
            energy=0.8,
            tempo_bpm=120,
            valence=0.9,
            danceability=0.8,
            acousticness=0.2,
        ),
        Song(
            id=2,
            title="Chill Lofi Loop",
            artist="Test Artist",
            genre="lofi",
            mood="chill",
            energy=0.4,
            tempo_bpm=80,
            valence=0.6,
            danceability=0.5,
            acousticness=0.9,
        ),
    ]
    return Recommender(songs)


def test_recommend_returns_songs_sorted_by_score():
    user = UserProfile(
        favorite_genre="pop",
        favorite_mood="happy",
        target_energy=0.8,
        likes_acoustic=False,
    )
    rec = make_small_recommender()
    results = rec.recommend(user, k=2)

    assert len(results) == 2
    # Starter expectation: the pop, happy, high energy song should score higher
    assert results[0].genre == "pop"
    assert results[0].mood == "happy"


def test_explain_recommendation_returns_non_empty_string():
    user = UserProfile(
        favorite_genre="pop",
        favorite_mood="happy",
        target_energy=0.8,
        likes_acoustic=False,
    )
    rec = make_small_recommender()
    song = rec.songs[0]

    explanation = rec.explain_recommendation(user, song)
    assert isinstance(explanation, str)
    assert explanation.strip() != ""


def test_recommendation_confidence_is_higher_for_better_match():
    user_prefs = {
        "genre": "pop",
        "mood": "happy",
        "energy": 0.8,
    }

    strong_match = {
        "genre": "pop",
        "mood": "happy",
        "energy": 0.8,
    }
    weak_match = {
        "genre": "rock",
        "mood": "sad",
        "energy": 0.1,
    }

    assert recommendation_confidence(user_prefs, strong_match) > recommendation_confidence(
        user_prefs, weak_match
    )


def test_reliability_summary_counts_a_passing_case():
    songs = [
        {
            "id": 1,
            "title": "Test Pop Track",
            "artist": "Test Artist",
            "genre": "pop",
            "mood": "happy",
            "energy": 0.8,
            "tempo_bpm": 120,
            "valence": 0.9,
            "danceability": 0.8,
            "acousticness": 0.2,
        },
        {
            "id": 2,
            "title": "Chill Lofi Loop",
            "artist": "Test Artist",
            "genre": "lofi",
            "mood": "chill",
            "energy": 0.4,
            "tempo_bpm": 80,
            "valence": 0.6,
            "danceability": 0.5,
            "acousticness": 0.9,
        },
    ]

    summary = evaluate_reliability(
        songs,
        [
            EvaluationCase(
                name="Pop sanity check",
                prefs={"genre": "pop", "mood": "happy", "energy": 0.8},
                expected_genre="pop",
                expected_mood="happy",
            )
        ],
    )

    assert summary.total_cases == 1
    assert summary.passed_cases == 1
    assert summary.average_confidence >= 0.85
