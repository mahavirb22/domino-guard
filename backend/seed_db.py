"""Placeholder reproducible seed: the application uses the deterministic seed data in app/data.py."""
from app.data import ASSETS, DEPENDENCIES, SCENARIOS

print(f"Seeded {len(ASSETS)} assets, {len(DEPENDENCIES)} dependencies, {len(SCENARIOS)} scenarios.")
