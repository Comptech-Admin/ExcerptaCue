from .i18n import Message


class ExcerptaCueError(Exception):
    """A problem worth showing to the user. The wording is in locales/, under "engine."."""

    def __init__(self, key: str, **params: "str | int | list[Message]") -> None:
        self.message = Message(key, **params)
        super().__init__(self.message)


class Cancelled(ExcerptaCueError):
    """The user stopped the export."""

    def __init__(self) -> None:
        super().__init__("cancelled")
