import argparse
import json
import random
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path


MODELS = [
    {
        "name": "gpt-4o",
        "provider": "OpenAI",
    },
    {
        "name": "claude-3-5-sonnet",
        "provider": "Anthropic",
    },
    {
        "name": "gemini-1-5-pro",
        "provider": "Google",
    },
    {
        "name": "llama-3-1-70b",
        "provider": "Meta",
    },
]


def parse_args():
    parser = argparse.ArgumentParser(
        description="Generate synthetic AI usage events"
    )

    parser.add_argument(
        "--events",
        type=int,
        default=100000,
        help="Number of events to generate"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed"
    )

    return parser.parse_args()


def random_timestamp(rng, start_date, days):
    day_offset = rng.randrange(days)

    date = start_date + timedelta(days=day_offset)

    # Weekdays should have more traffic than weekends.
    if date.weekday() >= 5:
        hour_weights = [
            1, 1, 1, 1, 1, 2,
            3, 5, 7, 8, 9, 10,
            10, 9, 8, 7, 6, 5,
            4, 3, 2, 1, 1, 1
        ]
    else:
        hour_weights = [
            1, 1, 1, 1, 1, 1,
            3, 6, 10, 12, 14, 15,
            15, 14, 13, 12, 10, 9,
            7, 5, 3, 2, 1, 1
        ]

    hour = rng.choices(
        range(24),
        weights=hour_weights,
        k=1
    )[0]

    minute = rng.randrange(60)
    second = rng.randrange(60)

    return datetime(
        date.year,
        date.month,
        date.day,
        hour,
        minute,
        second,
        tzinfo=timezone.utc
    )


def generate_tokens(rng):
    # Most requests are small/medium.
    size_type = rng.choices(
        ["small", "medium", "large", "outlier"],
        weights=[55, 30, 13, 2],
        k=1
    )[0]

    if size_type == "small":
        prompt = rng.randint(50, 500)
        completion = rng.randint(20, 300)

    elif size_type == "medium":
        prompt = rng.randint(500, 3000)
        completion = rng.randint(300, 1500)

    elif size_type == "large":
        prompt = rng.randint(3000, 15000)
        completion = rng.randint(1500, 8000)

    else:
        prompt = rng.randint(20000, 100000)
        completion = rng.randint(10000, 50000)

    return prompt, completion


def main():
    args = parse_args()

    if args.events <= 0:
        raise ValueError("--events must be greater than 0")

    rng = random.Random(args.seed)

    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "usage_events.jsonl"

    start_date = datetime(
        2026,
        6,
        1,
        tzinfo=timezone.utc
    )

    # Small number of users account for most traffic.
    users = list(range(1, 101))

    user_weights = []

    for user_id in users:
        if user_id <= 10:
            user_weights.append(20)
        elif user_id <= 30:
            user_weights.append(5)
        else:
            user_weights.append(1)

    generated = 0

    with output_file.open(
        "w",
        encoding="utf-8"
    ) as file:

        for _ in range(args.events):

            timestamp = random_timestamp(
                rng,
                start_date,
                90
            )

            user_id = rng.choices(
                users,
                weights=user_weights,
                k=1
            )[0]

            model = rng.choice(MODELS)

            prompt_tokens, completion_tokens = generate_tokens(rng)

            # Small percentage of events have missing token counts.
            token_missing = rng.random()

            if token_missing < 0.01:
                prompt_tokens = None

            if token_missing >= 0.01 and token_missing < 0.02:
                completion_tokens = None

            # Small failure rate.
            status = (
                "error"
                if rng.random() < 0.04
                else "success"
            )

            event_id = str(uuid.UUID(int=rng.getrandbits(128)))

            # Intentionally create duplicate IDs.
            if generated > 0 and generated % 5000 == 0:
                event_id = "DUPLICATE-EVENT-0001"

            event = {
                "event_id": event_id,
                "user_id": user_id,
                "model": model["name"],
                "provider": model["provider"],
                "timestamp": timestamp.isoformat(),
                "status": status,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
            }

            file.write(
                json.dumps(event) + "\n"
            )

            generated += 1

    print(f"Generated {generated:,} events")
    print(f"Output: {output_file}")


if __name__ == "__main__":
    main()