# Android test app

Checks that everything SuomiAppi needs works on a phone.

## Build

```bash
uv sync
uv run flet build apk --arch arm64-v8a
```

The first build downloads Flutter, and Java and the Android SDK if they are missing,
into the home directory. The app is written to `build/apk/`.

## Install

Copy the `.apk` file to the phone, open it there and allow installing from this source.
Android 7 or newer on a 64-bit phone is needed.

## Test

1. **Typing:** type the words, then put the cursor in the middle of a word and press
   a letter button. The letter should appear at the cursor.
2. **Speech:** download the voice, switch on flight mode, press Speak.
3. **Reminder:** press the button and close the app. The reminder should appear after
   about 5 minutes, sometimes later. Restart the phone before the same time the next
   day, and it should appear again. Then press Stop reminders.
4. **Saving:** close and open the app. The number should grow by one.
5. **Private wordlists:** enter the address of a private repository and a token that
   can only read that repository. The token is not saved.

A failed check shows a message starting with `FAILED`.
