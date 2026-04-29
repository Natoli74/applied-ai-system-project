# Music Recommender Simulation: Reliability-Checked Applied AI

## Project Summary

This project extends the original **Music Recommender Simulation** from Module 3 into a more reliable applied AI system. The original project was a content-based recommender that ranked songs from a CSV catalog using genre, mood, and energy. This version keeps that scoring logic, adds confidence scoring, and runs a small evaluation harness so the system can check its own behavior instead of only printing ranked results.

## Video Walkthrough

[Loom walkthrough](https://www.loom.com/share/4ff3971917c44a1aa2284bc48fd044b4)

## What This System Does

The recommender takes a simple user profile and returns songs that match the requested vibe. It compares each song against the user’s genre, mood, and target energy, then ranks the catalog from best match to weakest match. The new reliability layer adds a confidence score for each recommendation and a summary report that shows how often the model behaves as expected on known profiles.

## Architecture Overview

```mermaid
flowchart LR
    A[User profile\nGenre, mood, energy] --> B[Score songs]
    B --> C[Rank results]
    C --> D[Attach confidence score]
    D --> E[CLI output]
    D --> F[Reliability harness]
    F --> G[Pass/fail summary]
    G --> H[Human review]
```

The main flow is input → scoring → ranking → confidence → output. The evaluation harness reuses the same scoring pipeline on a few known profiles, then reports a pass rate and average confidence so a human can quickly spot weak cases.

## Setup Instructions

1. Open the project folder:

```bash
cd /Users/fsnat/Documents/Projects/ai110/ai110-module3show-musicrecommendersimulation-starter
```

2. Create and activate a virtual environment if you want one:

```bash
python -m venv .venv
source .venv/bin/activate
```

3. Install the dependencies:

```bash
pip install -r requirements.txt
```

4. Run the recommender demo:

```bash
PYTHONPATH=. python -m src.main
```

5. Run the tests:

```bash
PYTHONPATH=. pytest tests/test_recommender.py
```

## Sample Interactions

### Example 1: High-Energy Pop

Input profile:

```text
genre = pop
mood = happy
energy = 0.9
```

Result:

```text
Title: Sunrise City
Artist: Neon Echo
Final Score: 3.84
Confidence: 0.99
Reasons:
- genre match (+1.0)
- mood match (+1.0)
- energy similarity (+1.84)
```

### Example 2: Chill Lofi

Input profile:

```text
genre = lofi
mood = chill
energy = 0.35
```

Result:

```text
Title: Library Rain
Artist: Paper Lanterns
Final Score: 4.00
Confidence: 0.99
Reasons:
- genre match (+1.0)
- mood match (+1.0)
- energy similarity (+2.00)
```

### Example 3: Reliability Check

The evaluation harness runs known profiles through the same ranking logic and summarizes the result.

```text
=== Reliability Check ===
- Passed: 3/4 (75%)
- Average confidence: 0.94
- Failures:
  - Low Energy / Intense Mood: top pick was Spacewalk Thoughts (score 2.74, confidence 0.78).
```

## Design Decisions

I kept the original content-based scorer because it is easy to explain and easy to test. The new confidence score is intentionally simple: it rewards exact genre and mood matches and gives extra weight to energy closeness. I also added a small diversity penalty to reduce repeated artists and genres in the top results, which makes the recommendations feel less repetitive.

The main trade-off is that the model is still shallow. It cannot use listening history, lyrics, or user feedback, so it can still miss emotional context. The reliability harness makes that limitation visible instead of hiding it.

## Testing Summary

The automated test file now covers four checks, and all four passed in the current run. The CLI also runs a reliability suite on four known profiles. Three of those profiles passed, while the low-energy / intense-mood edge case showed a weakness: the recommender still favored the closest energy match over the conflicting mood.

## Reflection

This project taught me that AI quality is not just about ranking outputs, but about proving that the ranking works consistently. The confidence score made the model’s certainty more visible, and the evaluation harness showed that even a simple recommender can fail in predictable ways when inputs conflict. That failure is useful because it makes the system’s limits measurable instead of invisible.

## Ethics and Limits

The system can be biased toward songs that match energy better than mood, especially when the profile is conflicting. It could also be misused as if it were a complete music taste model, even though it only uses a few metadata fields from a tiny catalog. To reduce misuse, the README and output should clearly describe the system as a class project and not a production recommendation engine.

## What I Learned About AI Collaboration

AI was helpful when it suggested a structured reliability approach and a confidence score that fit directly into the main workflow. One flawed suggestion was to treat the edge-case profile as a fully solved case just because the top recommendation looked plausible; the evaluation harness showed that the mood mismatch still mattered and should be reported.

## Files of Interest

- `src/recommender.py` contains the scoring, ranking, and confidence logic.
- `src/evaluation.py` contains the reliability harness and summary formatter.
- `src/main.py` runs the demo profiles and prints the reliability report.
- `tests/test_recommender.py` checks ranking, explanations, confidence, and the evaluation summary.
