from __future__ import annotations

import os

from pymongo import MongoClient


def main() -> None:
    mongodb_uri = os.environ.get("MONGODB_URI", "mongodb://localhost:27017")
    mongodb_db = os.environ.get("MONGODB_DB", "personapilot")

    client = MongoClient(mongodb_uri)
    db = client[mongodb_db]

    # Create collections (Mongo creates lazily; we create by touching + indexes)
    db.simulations.create_index("simulation_id", unique=True)
    db.events.create_index([("simulation_id", 1), ("sequence_number", 1)], unique=True)
    db.events.create_index([("simulation_id", 1), ("timestamp", 1)])
    db.transcripts.create_index([("simulation_id", 1), ("turn_number", 1)], unique=True)
    db.friction_points.create_index([("simulation_id", 1), ("timestamp", 1)])

    print(f"Initialized DB '{mongodb_db}' with collections and indexes.")


if __name__ == "__main__":
    main()
