# SuomiAppi design

This describes how the features in
`DevelopmentPlan.md` will be built.
Items marked **(proposed)** are defaults that have not been discussed yet.

## 1. Decisions

| Topic | Decision |
|---|---|
| GUI | Flet, tested with a small Android app first. Kivy is the fallback. |
| Sync between devices | Manual export and import. Automatic sync may come later. |
| `{a}/{b}` in wordlists | All parts required, in any order. A setting makes one part enough. |
| Interface language | Follows the answer language. English is the fallback. |
| Interface languages at release | Finnish, English, Hungarian, French. Others can be added with one file. |
| Paid services | None, apart from an existing Claude Pro subscription. |
| Bundled wordlists | Written from scratch for this project. Each file has only the languages it needs. |
| Streak | A day counts when the daily goal is met. The goal can be any number of minutes. |
| Priority | Vocabulary training first. Essay writing is postponed. |
| Wordlists from other sources | Kept in a separate repository. |

## 2. Structure

The practice logic does not import Flet. It can be unit tested without a
window, and it survives a change of GUI framework.

```text
src/suomiappi/
  core/       sessions, answer checking, points, streaks, goals
  wordlists/  CSV reading, notation, external git sources
  storage/    SQLite database, export, import
  speech/     offline text to speech
  finnish/    gap filling exercises, essay feedback
  i18n/       interface texts, one file per language
  gui/        Flet screens
  data/       bundled wordlists and gap filling texts
tests/
docs/
```

Tooling follows docker-builder: pytest, coverage badge, Sphinx, pre-commit,
strict mypy, NumPy docstrings, versions from git tags. Differences **(proposed)**:

- uv manages packages and the lock file.
- Ruff does formatting and docstring checks, so Black and pydocstyle are not needed.
- Python 3.13 or newer. The Android app uses 3.14, the default in Flet and the only
  version with ready-made speech packages for Android.

## 3. Android test app

Built before anything else. It passes if all of these work on a real phone:

1. Typing `ä`, `ö` and `ő` in a text field, and inserting them with buttons.
2. Speaking a Finnish sentence in flight mode.
3. A reminder that appears at a set time while the app is closed, also after a restart.
4. Saving to SQLite and reading it back after the app is closed.
5. Downloading a wordlist from a private git repository.

Speech and reminders are the main risks. If either cannot be made to work, the
same test is repeated with Kivy.

## 4. Wordlists

### Format

The v1.0.0 format is kept: UTF-8 CSV, `;` as separator, languages in the first row.

```text
# Lines starting with # are comments
Finnish;English;Hungarian
omena;apple;alma
```

- A header may have a note: `Finnish (partitive)`. The language is still Finnish.
- Text in `(...)` is optional in answers, controlled by a setting as before.
- Errors are shown with the file name and line number.

### Order notation

Parts written as `{...}/{...}` are accepted in any order.

| In the wordlist | Accepted by default |
|---|---|
| `{hei}/{moi}` | `hei / moi`, `moi / hei` |
| `Minä {syön}/{juon} nyt` | `Minä syön / juon nyt`, `Minä juon / syön nyt` |

- With the setting "one is enough", one of the parts is accepted alone:
  `hei`, or `Minä syön nyt`.
- The parts of an answer may be separated by `/` or a comma.
- Braces only have this meaning when joined by `/`. Anywhere else, `{`, `}` and `/`
  are ordinary text, as in v1.0.0.
- Optional words are written in `(...)`, not in braces.

### Organisation

Each list is stored once. The app reads the header row and shows the list under
every language that has a column. A list with Finnish, English and French columns
appears under all three, without copies or links. Links were considered, but they
do not work reliably on Windows or in pip packages.

```text
wordlists/
  beginner/
    food.csv              Finnish;English;Hungarian;French
    finnish-partitive.csv Finnish;Finnish (partitive);English
  intermediate/
  advanced/
```

- Folders give the level. In external repositories any folders can be used, and the
  app shows them as they are.
- No language is required. A list needs at least two columns.
- A cell may be empty. That row is skipped when the language is practised, so a
  language can be added to a list gradually.
- A grammar list can have the line `# for: Finnish`. It is then shown only under
  Finnish, although it also has an English column.

### Adding a language

Languages are described in one file: name, code, other spellings and voice.
Finnish, English, Hungarian and French are included at first, all with speech.
A wordlist in an unlisted language still works, but without speech.

### Sources

- **Bundled:** new lists for beginner, intermediate and advanced level, by topic.
  They are not derived from the v1.0.0 lists. The simple lists are reviewed by the
  project owner.
- **External:** any git repository, by HTTPS address. Private ones need an access
  token, stored in the system keyring on computers and in app-private storage on Android.
  Lists are cached, so internet is only needed to update them.

## 5. Vocabulary training

### Modes

- **List:** read all terms.
- **Flashcards:** turn the card, then mark it known or unknown. A back button undoes
  the last answer.
- **Writing:** type the answer.
- **Listening:** hear the term, then type it or its translation **(proposed)**.

### Kept from v1.0.0

Shuffle, several question languages, answer language, batch size, correcting
mistakes in the round or at the end, repeating until correct, case sensitivity,
ignored punctuation, optional parentheses, speech and volume, duplicate warnings,
keyboard control, and translating a list (needs internet).

### New

- Quick start with a random list, or continue with the last one.
- Timed practice: terms repeat until the time is up. The timer can be hidden.
- The number of remaining terms can be hidden.
- Buttons for special characters, found automatically from the list.
- Optional correction while typing.
- A table view for lists with many columns.
- Settings apply immediately, without a separate save step.

### Fixes

- Punctuation is ignored in the typed answer too, not only in the wordlist.
- Mistakes are marked by comparing the texts, so one missing letter no longer
  marks everything after it.
- Every answer is saved at once, so stopping early loses nothing.

### Speech

`sherpa-onnx` with Piper voices is planned for both computers and Android. A voice is
downloaded once per language (about 20 MB) and then works offline. Version 1.13.8 is
used, because 2.x cannot turn text into sounds without a library that has no Android
version. Playing sound through Flet on Linux needs extra system libraries, so another
way to play it there will be looked for. The licence of each voice is
checked before it is offered.

## 6. Progress and motivation

Every answer is stored in SQLite with a unique id, time, device, wordlist, term,
mode, result and time spent. Everything else is calculated from this:

- **Terms:** known when the last two answers were correct **(proposed)**.
- **Wordlists:** share of known terms, number of practices, total time, last practice.
- **Points:** 1 for a flashcard, 2 for writing or listening **(proposed)**.
- **Goals:** daily and weekly, in minutes. Weekly goals can also be in points **(proposed)**.
- **Streak:** days in a row when the daily goal was met. The goal can be set to any
  number of minutes. It starts at 10.
- **Achievements:** for streaks, total time, points and completed lists.
- **Plots:** time and points per day, week and month.

At most 60 seconds count per question, so leaving the app open does not add
practice time **(proposed)**.

**Export and import:** one file holds the progress and settings. Import merges by
unique id, so nothing is lost or counted twice. Access tokens are never exported.
The `statistics.csv` from v1.0.0 can be imported as past sessions.

**Reminders:** scheduled notifications on Android. On computers they appear only
while the app is running, at first.

## 7. Interface language

- Each language is one JSON file in `i18n/`. Adding a file adds the language.
- A missing text falls back to English. A test lists missing texts.
- The interface switches when the answer language changes. It can also be fixed to
  one language in the settings **(proposed)**.
- The `?` button next to a setting shows its name and explanation in a help
  language chosen by the user.

## 8. Gap filling (Finnish)

Texts are prepared in advance and stored as JSON. For each gap the file holds the
correct form, the base form, hints and translations. The mode therefore works
offline, also on Android.

- The base form is always shown.
- Hints are revealed one at a time, for example: noun, plural, inessive.
- The number of attempts is a setting, three by default **(proposed)**.
- Finished gaps count towards points and time.

Bundled texts are newly written. They are drafted and annotated with Claude Code
during development, checked with the Voikko analyser, and reviewed by a person.
Preparing your own texts inside the app is left for later.

## 9. Essay writing (Finnish)

Postponed until vocabulary training works. This section is a first idea only.

### What the Claude Pro subscription allows

Anthropic does not allow other apps to offer Claude login or to send requests
through a user's subscription. The API is paid separately. See
[Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance).
The app therefore does not connect to Claude directly.

### Free solution

1. **Spelling, inside the app:** Voikko marks unknown words and suggests
   corrections. Computers only at first, because no ready-made Android package was found.
2. **Grammar, with Claude:** a button copies the essay together with instructions.
   The user pastes it into the normal Claude app or website, and pastes the answer
   back. SuomiAppi then shows each mistake, the suggestion and the explanation in the
   text. This works on computers and phones.

Feedback comes through one interface, so a free local model or a paid API can be
added later without changing the screen.

## 10. Order of work

Each step ends with something usable and tested.

1. Project tooling, CI and the Android test app.
2. Wordlist reading, answer checking, sessions and storage.
3. List, flashcard, writing and listening modes, with a first set of new wordlists.
4. Timer, goals, streaks, achievements, plots, reminders, all four interface
   languages, export and import.
5. External wordlist repositories.
6. Gap filling.
7. Essay writing, after a new discussion.
