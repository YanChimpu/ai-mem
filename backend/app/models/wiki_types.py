"""Wiki page type definitions and frontmatter constants."""

# Valid page types
PAGE_TYPES = ("fact", "todo", "event", "preference", "person")

# Valid status values
STATUS_VALUES = ("active", "completed", "archived", "stale")

# Valid confidence levels
CONFIDENCE_LEVELS = ("high", "medium", "low")

# Required frontmatter fields per type
REQUIRED_FIELDS: dict[str, tuple[str, ...]] = {
    "fact":       ("id", "type", "created", "updated", "status", "tags"),
    "todo":       ("id", "type", "created", "updated", "status", "priority", "tags"),
    "event":      ("id", "type", "created", "updated", "status", "date", "tags"),
    "preference": ("id", "type", "created", "updated", "status", "tags"),
    "person":     ("id", "type", "created", "updated", "status", "tags"),
}

# Optional frontmatter fields
OPTIONAL_FIELDS = ("confidence", "source_date", "deadline", "priority")
