"""Reliability checks for the music recommender."""

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence

from .recommender import recommend_songs_with_confidence


@dataclass
class EvaluationCase:
    """A small reliability check for a known user profile."""

    name: str
    prefs: Dict[str, object]
    expected_genre: str
    expected_mood: str
    min_confidence: float = 0.70


@dataclass
class EvaluationSummary:
    """Summary returned by the reliability harness."""

    total_cases: int
    passed_cases: int
    average_confidence: float
    failure_messages: List[str]

    @property
    def pass_rate(self) -> float:
        if self.total_cases == 0:
            return 0.0
        return round(self.passed_cases / self.total_cases, 2)


def default_evaluation_cases() -> List[EvaluationCase]:
    return [
        EvaluationCase(
            name="High-Energy Pop",
            prefs={"genre": "pop", "mood": "happy", "energy": 0.9},
            expected_genre="pop",
            expected_mood="happy",
        ),
        EvaluationCase(
            name="Chill Lofi",
            prefs={"genre": "lofi", "mood": "chill", "energy": 0.35},
            expected_genre="lofi",
            expected_mood="chill",
        ),
        EvaluationCase(
            name="Deep Intense Rock",
            prefs={"genre": "rock", "mood": "intense", "energy": 0.95},
            expected_genre="rock",
            expected_mood="intense",
        ),
        EvaluationCase(
            name="Low Energy / Intense Mood",
            prefs={"genre": "ambient", "mood": "intense", "energy": 0.15},
            expected_genre="ambient",
            expected_mood="intense",
        ),
    ]


def evaluate_reliability(
    songs: List[Dict], cases: Optional[Sequence[EvaluationCase]] = None
) -> EvaluationSummary:
    """Run a small reliability suite and summarize the results."""
    case_list = list(cases or default_evaluation_cases())
    if not songs:
        return EvaluationSummary(
            total_cases=len(case_list),
            passed_cases=0,
            average_confidence=0.0,
            failure_messages=["No songs were loaded, so the evaluation could not run."],
        )

    passed_cases = 0
    confidence_total = 0.0
    failure_messages: List[str] = []

    for case in case_list:
        ranked_songs = recommend_songs_with_confidence(case.prefs, songs, k=1)
        if not ranked_songs:
            failure_messages.append(f"{case.name}: no recommendation was returned.")
            continue

        song, score, _explanation, confidence = ranked_songs[0]
        confidence_total += confidence

        genre_match = str(song.get("genre", "")).strip().lower() == case.expected_genre.lower()
        mood_match = str(song.get("mood", "")).strip().lower() == case.expected_mood.lower()
        confidence_ok = confidence >= case.min_confidence

        if genre_match and mood_match and confidence_ok:
            passed_cases += 1
            continue

        failure_messages.append(
            f"{case.name}: top pick was {song.get('title')} (score {score:.2f}, confidence {confidence:.2f})."
        )

    average_confidence = round(confidence_total / len(case_list), 2) if case_list else 0.0

    return EvaluationSummary(
        total_cases=len(case_list),
        passed_cases=passed_cases,
        average_confidence=average_confidence,
        failure_messages=failure_messages,
    )


def format_evaluation_summary(summary: EvaluationSummary) -> str:
    """Format the reliability summary for CLI output."""
    lines = [
        "Reliability Check",
        f"- Passed: {summary.passed_cases}/{summary.total_cases} ({summary.pass_rate:.0%})",
        f"- Average confidence: {summary.average_confidence:.2f}",
    ]

    if summary.failure_messages:
        lines.append("- Failures:")
        for failure in summary.failure_messages:
            lines.append(f"  - {failure}")
    else:
        lines.append("- Failures: none")

    return "\n".join(lines)
