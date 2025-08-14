NULLABLE = {"blank": True, "null": True}

ABILITY_SCORES = ['strength', 'dexterity', 'constitution', 'intelligence', 'wisdom', 'charisma']

DIE_CHOICES = [
    (4, 'd4'),
    (6, 'd6'),
    (8, 'd8'),
    (10, 'd10'),
    (12, 'd12'),
    (20, 'd20'),
    (100, 'd100'),
]

SESSION_STATUSES = (
    ("active", "Active"),
    ("finished", "Finished"),
    ("abandoned", "Abandoned"),
    ("paused", "Paused"),
)
