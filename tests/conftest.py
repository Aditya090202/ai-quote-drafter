from pathlib import Path

import pytest
from django.conf import settings

from quotes.management.commands.load_seed import load_seed


@pytest.fixture
def seeded(db):
    """Load the committed seed data (3 businesses, price books, 120 past quotes)."""
    load_seed(Path(settings.BASE_DIR) / "seed")
