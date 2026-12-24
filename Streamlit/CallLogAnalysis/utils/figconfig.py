"""Contact rankings available in the call dashboard."""

from typing import NamedTuple


class Ranking(NamedTuple):
    status: str
    unit: str
    by_direction: bool = False


RANKINGS = {
    "Talk time by direction": Ranking("Answered", "Minutes", True),
    "Total talk time": Ranking("Answered", "Minutes"),
    "Average call length": Ranking("Answered", "Seconds", True),
    "Answered calls by direction": Ranking("Answered", "Calls", True),
    "Missed calls": Ranking("Missed", "Calls"),
    "Rejected incoming calls": Ranking("Call Rejected", "Calls"),
    "Unanswered outgoing calls": Ranking("Unanswered", "Calls"),
}
SCHEDULE = "Answered calls by hour"
CONTACT = "Contact details"
