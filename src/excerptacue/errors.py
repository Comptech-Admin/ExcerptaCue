class ExcerptaCueError(Exception):
    """A problem worth showing to the user, worded in plain language."""


class Cancelled(ExcerptaCueError):
    """The user stopped the export."""
