# notify.py - where a notification goes (Week 10, slides 6-8: abstraction and send())
#
#   Notice            the contract: send(title, body) returns a short result text
#   TerminalNotice    no phone set up: the message stays in the terminal
#   NtfyNotice        publishes the message to an ntfy topic (phone notification)
#
# The caller only knows Notice.send(). Adding a new channel (for example e-mail)
# means one new subclass; the code that sends the messages does not change.
import os
from abc import ABC, abstractmethod

import requests                     # pip install requests


class Notice(ABC):
    """Every notice channel keeps the same promise: send() gives back a result text."""

    def clean(self, text):
        """Shared helper: removes extra spaces, so every channel sends tidy text."""
        return " ".join(text.split())

    @abstractmethod
    def send(self, title, body):
        pass                        # Notice() itself cannot be created: TypeError


class TerminalNotice(Notice):
    """Used when STUDY_NTFY_URL is not set. The caller already printed the message."""

    def send(self, title, body):
        return "shown here only (STUDY_NTFY_URL is not set)"


class NtfyNotice(Notice):
    """Publishes to an ntfy topic. The address and the token come from the environment."""

    def __init__(self, topic_url, token=""):
        self.topic_url = topic_url
        self.token = token

    def send(self, title, body):
        headers = {"Title": self.clean(title)}
        if self.token != "":
            headers["Authorization"] = f"Bearer {self.token}"
        try:
            r = requests.post(self.topic_url, data=self.clean(body).encode("utf-8"),
                              headers=headers, timeout=10)
            r.raise_for_status()
        except requests.HTTPError:
            return f"FAILED: the service answered {r.status_code}"     # e.g. 401/403: check the token
        except requests.RequestException:
            return "FAILED: could not reach the notification service"  # visible, never labelled as sent
        return "sent"                                       # accepted, not proof it was read


def pick_notice():
    """Chooses the channel from the environment. Secrets stay out of the code."""
    topic_url = os.environ.get("STUDY_NTFY_URL", "")
    if topic_url == "":
        return TerminalNotice()
    return NtfyNotice(topic_url, os.environ.get("STUDY_NTFY_TOKEN", ""))


# quick test: runs only with "python notify.py" (nothing is sent to the internet)
if __name__ == "__main__":
    class FakeNotice(Notice):                     # a test channel: keeps the messages in a list
        def __init__(self):
            self.sent = []

        def send(self, title, body):
            self.sent.append(self.clean(title + ": " + body))
            return "saved for the test"

    channels = [TerminalNotice(), FakeNotice()]   # one loop, two implementations of send()
    for channel in channels:
        print(type(channel).__name__, "->", channel.send("Reminder", "  Lab 2   is due  "))
    print(channels[1].sent)                       # ['Reminder: Lab 2 is due']
    try:
        Notice()
    except TypeError:
        print("Notice() cannot be created: send() is abstract")
