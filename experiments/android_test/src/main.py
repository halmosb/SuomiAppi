"""Small app that checks what SuomiAppi needs from a phone."""

import asyncio
import os
import traceback
from collections.abc import Awaitable, Callable
from datetime import datetime, timedelta
from pathlib import Path

import checks
import flet as ft
import flet_audio as fta
import flet_notifications as ftn

FOLDER = Path(os.getenv("FLET_APP_STORAGE_DATA", "storage"))


def main(page: ft.Page) -> None:
    """Build the page."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    page.title = "SuomiAppi test"
    page.scroll = ft.ScrollMode.AUTO
    # Keep clear of the status bar and the navigation buttons
    page.padding = ft.Padding(left=10, top=50, right=10, bottom=50)
    notifications = ftn.Notifications()
    players: list[fta.Audio] = []

    def section(title: str, *controls: ft.Control) -> None:
        page.add(ft.Text(title, size=20, weight=ft.FontWeight.BOLD), *controls)

    def button(
        label: str, result: ft.Text, action: Callable[[], Awaitable[str]]
    ) -> ft.Button:
        """Make a button that writes the result or the error of an action."""

        async def click(event: ft.Event[ft.Button]) -> None:
            event.control.disabled = True
            result.value = "Working..."
            page.update()
            try:
                result.value = await action()
            except Exception as error:
                traceback.print_exc()
                result.value = f"FAILED: {type(error).__name__}: {error}"
            event.control.disabled = False
            page.update()

        return ft.Button(label, on_click=click)

    # 1. Typing
    field = ft.TextField(label="Type: tyttö syö äkkiä jäätelöä, őszi", multiline=True)

    def insert(letter: str) -> Callable[[], Awaitable[None]]:
        async def click() -> None:
            text = field.value or ""
            start = end = len(text)
            if field.selection and field.selection.is_valid:
                start, end = field.selection.start, field.selection.end
            field.value = text[:start] + letter + text[end:]
            field.selection = ft.TextSelection(start + 1, start + 1)
            await field.focus()

        return click

    letters = [ft.Button(x, on_click=insert(x)) for x in "äöåőűé"]
    section("1. Typing", field, ft.Row(letters, wrap=True))

    # 2. Speech
    speech = ft.Text("Download, then switch on flight mode and press Speak.")
    sentence = ft.TextField(value="Hyvää huomenta! Mitä sinulle kuuluu tänään?")

    async def download() -> str:
        await asyncio.to_thread(checks.download_voice, FOLDER)
        return "The voice is ready."

    async def speak() -> str:
        started = datetime.now()
        audio = await asyncio.to_thread(checks.speak, FOLDER, sentence.value or "")
        seconds = (datetime.now() - started).total_seconds()
        players[:] = [fta.Audio(src=audio, autoplay=True)]
        page.update()
        return f"Prepared in {seconds:.1f} s. Can you hear it?"

    section(
        "2. Speech",
        sentence,
        button("Download voice (20 MB)", speech, download),
        button("Speak", speech, speak),
        speech,
    )

    # 3. Reminder
    reminder = ft.Text("Press, close the app, and wait. It may be some minutes late.")

    async def remind() -> str:
        if not await notifications.request_permissions():
            return "FAILED: notifications are not allowed"
        when = datetime.now() + timedelta(minutes=5)
        await notifications.schedule(
            1,
            when=when,
            title="SuomiAppi",
            body="Aika harjoitella!",
            match_components=ftn.DateTimeComponents.TIME,
        )
        return f"Every day at {when:%H:%M}, starting today."

    async def stop() -> str:
        await notifications.cancel_all_pending()
        return "Reminders stopped."

    section(
        "3. Reminder",
        button("Remind me daily, first in 5 minutes", reminder, remind),
        button("Stop reminders", reminder, stop),
        reminder,
    )

    # 4. Saving
    try:
        saved = f"Started {checks.count_start(FOLDER)} times. Grows at every start."
    except Exception as error:
        saved = f"FAILED: {error}"
    section("4. Saving", ft.Text(saved))

    # 5. Private repository
    url = ft.TextField(label="HTTPS address of a git repository")
    token = ft.TextField(label="Access token (not saved)", password=True)
    repository = ft.Text()

    async def clone() -> str:
        names = await asyncio.to_thread(
            checks.download_wordlists, FOLDER, url.value or "", token.value or ""
        )
        return f"{len(names)} wordlists: {', '.join(names[:5])}"

    section(
        "5. Private wordlists",
        url,
        token,
        button("Download", repository, clone),
        repository,
    )


if __name__ == "__main__":
    ft.run(main)
