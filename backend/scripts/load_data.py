import json
from pathlib import Path

from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)

DATA_FILE = Path("data/usage_events.jsonl")


MODELS = {
    "gpt-4o": "OpenAI",
    "claude-3-5-sonnet": "Anthropic",
    "gemini-1-5-pro": "Google",
    "llama-3-1-70b": "Meta",
}


def load_events():
    print("Loading data...")

    with DATA_FILE.open("r", encoding="utf-8") as file:
        events = [json.loads(line) for line in file]

    print(f"Read {len(events):,} events")

    with engine.begin() as connection:

        # -------------------------
        # 1. Create seed users
        # -------------------------
        users = {}

        for event in events:
            user_id = event["user_id"]

            if user_id not in users:
                users[user_id] = {
                "id": user_id,
                "email": f"user{user_id}@example.com",
                "password_hash": "seed-user",
                "created_at": "2026-06-01 00:00:00"
            }

        connection.execute(
            text("""
                    INSERT INTO users
                    (id, email, password_hash, created_at)
                    VALUES
                    (:id, :email, :password_hash, :created_at)
                    ON CONFLICT (id) DO NOTHING
            """),
            list(users.values())
        )

        print(f"Users loaded: {len(users)}")

        # -------------------------
        # 2. Insert models
        # -------------------------
        model_rows = [
            {
                "name": name,
                "provider": provider
            }
            for name, provider in MODELS.items()
        ]

        connection.execute(
            text("""
                INSERT INTO models (name, provider)
                VALUES (:name, :provider)
                ON CONFLICT (name) DO NOTHING
            """),
            model_rows
        )

        model_result = connection.execute(
            text("""
                SELECT id, name
                FROM models
            """)
        )

        model_map = {
            row.name: row.id
            for row in model_result
        }

        print(f"Models loaded: {len(model_map)}")

        # -------------------------
        # 3. Historical pricing
        # -------------------------
        price_rows = []

        for model_name, model_id in model_map.items():

            price_rows.append({
                "model_id": model_id,
                "effective_from": "2026-06-01 00:00:00",
                "effective_to": "2026-07-15 00:00:00",
                "input_price": 2.0,
                "output_price": 8.0
            })

            price_rows.append({
                "model_id": model_id,
                "effective_from": "2026-07-15 00:00:00",
                "effective_to": None,
                "input_price": 3.0,
                "output_price": 10.0
            })

        connection.execute(
            text("""
                INSERT INTO model_prices
                (
                    model_id,
                    effective_from,
                    effective_to,
                    input_price_per_1m,
                    output_price_per_1m
                )
                VALUES
                (
                    :model_id,
                    :effective_from,
                    :effective_to,
                    :input_price,
                    :output_price
                )
                ON CONFLICT DO NOTHING
            """),
            price_rows
        )

        print(f"Price records loaded: {len(price_rows)}")

        # -------------------------
        # 4. Prepare usage events
        # -------------------------
        usage_rows = []

        seen_event_ids = set()

        for event in events:

            event_id = event["event_id"]

            # Handle duplicate event IDs
            if event_id in seen_event_ids:
                continue

            seen_event_ids.add(event_id)

            usage_rows.append({
                "event_id": event_id,
                "user_id": event["user_id"],
                "model_id": model_map[event["model"]],
                "timestamp": event["timestamp"],
                "status": event["status"],
                "prompt_tokens": event["prompt_tokens"],
                "completion_tokens": event["completion_tokens"]
            })

        # -------------------------
        # 5. Bulk insert events
        # -------------------------
        connection.execute(
            text("""
                INSERT INTO usage_events
                (
                    event_id,
                    user_id,
                    model_id,
                    timestamp,
                    status,
                    prompt_tokens,
                    completion_tokens
                )
                VALUES
                (
                    :event_id,
                    :user_id,
                    :model_id,
                    :timestamp,
                    :status,
                    :prompt_tokens,
                    :completion_tokens
                )
                ON CONFLICT (event_id) DO NOTHING
            """),
            usage_rows
        )

        print(f"Unique events loaded: {len(usage_rows):,}")

    print("Data loading completed successfully!")


if __name__ == "__main__":
    load_events()