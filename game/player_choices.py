"""Player choice placeholder."""


class PlayerChoices:
    """Manage policy choices selected by the player."""

    def __init__(self):
        self.choices = []

    def add_choice(self, choice: str) -> None:
        self.choices.append(choice)
