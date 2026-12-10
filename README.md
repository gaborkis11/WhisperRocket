# WhisperRocket

**Silent speech-to-text — Local, fast, private**

[![Tests](https://github.com/gaborkis11/WhisperRocket/actions/workflows/tests.yml/badge.svg)](https://github.com/gaborkis11/WhisperRocket/actions/workflows/tests.yml)
[![Latest release](https://img.shields.io/github/v/release/gaborkis11/WhisperRocket)](https://github.com/gaborkis11/WhisperRocket/releases/latest)

WhisperRocket is a desktop application that converts speech to text in real-time using the Whisper AI model. It runs entirely locally on your machine - no cloud services, no API keys, complete privacy.

| Platform | Status |
|---|---|
| **Linux** | ✅ Current — every feature, actively developed |
| **macOS** | ⏸️ Last released build is [v1.0.0](https://github.com/gaborkis11/WhisperRocket/releases/tag/v1.0.0) — the port is catching up with the Linux version |
| **Your phone** | 📱 iPhone and Android can dictate through your Linux machine — see [Dictation from your phone](#dictation-from-your-phone) |

## Screenshots

<p align="center">
  <img src="assets/screenshots/modern_screenshot_2.png" width="400" alt="Recording">
  <img src="assets/screenshots/modern_screenshot_3.png" width="400" alt="Processing">
</p>
<p align="center">
  <img src="assets/screenshots/modern_screenshot_4.png" width="400" alt="Settings">
  <img src="assets/screenshots/modern_screenshot_1.png" width="400" alt="System Tray">
</p>

## Features

- **Real-time transcription** - Whisper large-v3 model with multi-language support (including Hungarian-optimized model)
- **GPU acceleration** - NVIDIA CUDA support for fast processing (CPU fallback available)
- **Global hotkey** - Press Ctrl+Shift+S (configurable) anywhere to start/stop recording
- **Auto-paste** - Transcribed text is automatically pasted into the active window
- **Smart paste detection** - Automatically uses Ctrl+Shift+V for terminals
- **Visual feedback** - Modern popup with equalizer visualization during recording
- **Rocket animation** - Fun animated rocket with witty messages during processing
- **Wayland support** - GTK Layer Shell overlay, evdev hotkeys, wtype paste — tested on Hyprland (Omarchy)
- **File transcription** - Transcribe audio/video files (meetings, interviews, podcasts) with drag & drop
- **Speaker diarization** - Identify who is speaking (optional, via [pyannote-audio](https://github.com/pyannote/pyannote-audio))
- **Export** - Save transcriptions as SRT, VTT, TXT, or JSON
- **AI cleanup** - Optionally turn the raw transcript into a finished message in your own style, using your own Claude subscription (see [AI cleanup](#ai-cleanup-optional))
- **Dictation from your phone** - Optional. Record on your phone over [Tailscale](https://tailscale.com), let this machine transcribe and tidy it up, and get the text back on the phone's clipboard (see [Dictation from your phone](#dictation-from-your-phone))
- **History** - Browse and copy previous transcriptions from the system tray
- **System tray** - Runs quietly in the background with color-coded status
- **Configurable** - Adjust language, model, hotkey, popup duration, and more

## Requirements

- **OS**: Linux (Ubuntu, Fedora, Arch, openSUSE, and derivatives). On macOS the last released build is v1.0.0 - newer features have not been ported yet
- **Python**: 3.10+
- **GPU**: NVIDIA GPU with CUDA support (recommended) or CPU mode
- **RAM**: 8GB+ (16GB recommended for large-v3 model)

## Installation

### Option A: AppImage (Recommended)

The easiest way to install WhisperRocket - just download and run!

1. Download `WhisperRocket-x86_64.AppImage` from the [Releases](https://github.com/gaborkis11/WhisperRocket/releases) page
2. Make it executable and run:

```bash
chmod +x WhisperRocket-x86_64.AppImage
./WhisperRocket-x86_64.AppImage
```

On first run, the application will:
- Detect your GPU (NVIDIA/CPU)
- Download CUDA libraries if needed (~900MB for NVIDIA users)
- Download the Whisper model of your choice

### Option B: Install from Source

For developers or if you prefer a traditional installation:

#### 1. Clone the repository

```bash
git clone https://github.com/gaborkis11/WhisperRocket.git
cd WhisperRocket
```

#### 2. Run the installer

```bash
chmod +x install.sh
./install.sh
```

The installer automatically:
- ✅ Detects your Linux distribution (Ubuntu, Fedora, Arch, openSUSE — derivatives like Omarchy included via `ID_LIKE`)
- ✅ Detects your GPU (NVIDIA CUDA / AMD / Intel / CPU-only)
- ✅ Installs all required system packages
- ✅ Creates Python virtual environment
- ✅ Installs Python dependencies (CUDA packages only if NVIDIA detected)
- ✅ Configures the application for your hardware
- ✅ Adds WhisperRocket to your application menu

### 3. Start the application

```bash
./start.sh
```

Or launch "WhisperRocket" from your application menu.

> **Note for NVIDIA users**: After installation, open a new terminal or run `source ~/.bashrc` before starting the application.

### Updating

WhisperRocket checks for new releases **once a day at startup** (from v1.2.2)
and shows what changed — in your language — when one is available; you decide
whether to install it. Privacy: the check is a single version query to GitHub,
nothing about you is sent, and the **Settings** checkbox "Check for updates at
startup" turns it off entirely. The About window has a manual
**Check for updates** button either way.

- **AppImage**: choose "Update now" and it downloads the new version, swaps
  the file in place and restarts itself. (Versions ≤ 1.2.1 predate this —
  download the new AppImage from [Releases](https://github.com/gaborkis11/WhisperRocket/releases)
  once, your settings and models are kept.) The AppImage also carries zsync
  update info for [AppImageUpdate](https://github.com/AppImageCommunity/AppImageUpdate) users.
- **Source install**: the dialog hands you the exact command —
  `git -C <your-clone> pull` — then restart the app.

## GPU Support

| GPU Type | Mode | Performance |
|----------|------|-------------|
| NVIDIA (CUDA) | GPU accelerated | ⚡ Fast (~1-2s for 30s audio) |
| AMD / Intel | CPU fallback | 🐢 Slower (~10-15s for 30s audio) |
| No GPU | CPU mode | 🐢 Slower |

**The GPU is free while you are not dictating.** Ten seconds after a dictation the
Whisper model leaves the GPU (about 4 GB of VRAM for large-v3), so a game or another GPU
app next to WhisperRocket gets the memory back. It is loaded again the moment you start
recording, so it is ready by the time you stop - no extra wait for a hotkey dictation.
A phone or file transcription loads it on arrival (under a second, shown as
*Loading model* in the popup and an orange tray icon).
What stays is the CUDA context, roughly 220 MB, until the app exits.

## Usage

1. **Start recording**: Press `Ctrl+Shift+S` (or your configured hotkey)
2. **Speak**: The popup shows an equalizer while recording
3. **Stop recording**: Press `Ctrl+Shift+S` again
4. **Processing**: Watch the rocket animation while Whisper transcribes
5. **Done**: Text is automatically pasted and shown in the popup

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| Ctrl+Shift+S | Start/Stop recording |
| Escape | Cancel recording (discard) |

### System Tray Colors

| Color | Status |
|-------|--------|
| ⚪ Gray | Starting up |
| 🟠 Orange | Loading the model — or done with a notice (hover the icon for the reason, e.g. AI cleanup was skipped) |
| 🔵 Blue | Ready |
| 🔴 Red | Recording (also shown on errors) |
| 🟡 Yellow | Processing your dictation |
| 🟣 Purple | Processing a dictation that arrived from your phone |
| 🟢 Green | Done (text copied) |

### History

Right-click the tray icon → **History** to:
- Browse previous transcriptions
- Click any entry to view full text
- Copy text to clipboard
- Clear history

History is stored locally (~/.config/whisperrocket/history.json) with a 100MB limit.

### File Transcription

Right-click the tray icon → **File Transcription** to transcribe audio/video files:

1. **Load file**: Drag & drop or click Browse (supports WAV, MP3, M4A, FLAC, OGG, MP4, MKV, WEBM)
2. **Configure**: Select language, enable/disable VAD filter and speaker diarization
3. **Transcribe**: Click "Start Transcription" — segments appear in real-time with timestamps
4. **Export**: Save as SRT (subtitles), VTT (web subtitles), TXT (timestamped text), or JSON (structured)

Performance with CUDA GPU: ~3-8 min for a 1-hour recording.

### Speaker Diarization (optional)

Speaker diarization identifies who is speaking in a recording. It uses [pyannote-audio](https://github.com/pyannote/pyannote-audio) (MIT license) and requires a free [HuggingFace](https://huggingface.co) account.

**Setup via the app:**

Click the **"Setup..."** button next to the "Speaker diarization" checkbox. The app guides you through:
1. Installing pyannote-audio
2. Creating a HuggingFace token (select **Read** type)
3. Accepting the model licenses (both [speaker-diarization-3.1](https://huggingface.co/pyannote/speaker-diarization-3.1) and [segmentation-3.0](https://huggingface.co/pyannote/segmentation-3.0))
4. Pasting the token into the app

**Manual setup:**
```bash
# 1. Install pyannote-audio
./venv/bin/pip install pyannote-audio

# 2. Accept model licenses on HuggingFace (requires login):
#    - https://huggingface.co/pyannote/speaker-diarization-3.1
#    - https://huggingface.co/pyannote/segmentation-3.0
#    - https://huggingface.co/pyannote/speaker-diarization-community-1

# 3. The app will ask for your HuggingFace token on first use
#    (or set it yourself, see below)
```

**Where the token is stored:**

The token is written to `~/.config/whisperrocket/.env` with `0600` permissions
(readable only by you). It is never written into `config.json`, so it cannot end
up in a git commit.

You can also supply it as an environment variable instead — an exported value
always takes precedence over the stored one:

```bash
export HF_TOKEN="hf_..."
./start.sh
```

### AI cleanup (optional)

Raw speech-to-text is faithful but messy: no punctuation, filler words, half-started
sentences, and the occasional misheard name. AI cleanup turns the transcript into the
message you actually meant to send — in *your* voice, not a chatbot's.

It runs through **your own Claude Code CLI and your own Claude subscription**. There is
no API key to buy, no account to create with us, and nothing is billed to anyone but you.

**Off by default.** With it switched off, dictation behaves exactly as it always has.

#### Two modes

| Mode | When | What it does |
|------|------|--------------|
| **Transcript** (default) | Always | Fixes punctuation, capitalisation and spelling, deletes filler words and stutters, repairs obvious misrecognitions. Changes nothing else. |
| **Compose** | You start dictating with a trigger phrase | Writes the message from what you described, instead of transcribing it literally. |

The trigger phrases are configurable (Settings → AI → Compose mode), with a set of
defaults per dictation language — Hungarian and English have their own; other languages
fall back to English, so write your own in that case. A button fills in the defaults for
the language currently selected.

**Add the wording you actually say out loud.** In real use the speaker said "segíts
megfogalmazni" while the list held only "fogalmazzuk meg hogy", and compose mode silently
never started. A phrase is used rather than a button so you can switch modes without
touching anything.

#### Your swearing is not touched

This is a design requirement, not a side effect. If you swore, the same word appears in
the output, spelled out in full. The cleanup is instructed never to soften it, **and the
output is checked afterwards** — if the model substitutes, censors or drops a swear word,
the response is thrown away and the plain transcript is used instead.

The same check catches the other ways a model can quietly betray a transcript: swapping
who is speaking and who is being addressed, summarising instead of tidying, inventing a
sentence, or answering with commentary rather than the message. Every one of those was
observed in testing before the check existed.

#### The output is checked, and sentences are kept short

The model's answer is not trusted on its own. Before it reaches your clipboard it must
pass a guard that compares it with what you said: nothing softened or added in the
swearing, no content you never said (a reply instead of a transcript scores far above
the ceiling), no web address, e-mail or long number lost, no sentences rearranged.
Spelled-out numbers the cleanup wrote as digits ("tizenhét óra harminc" → "17:30")
count as kept, not as lost words. A failed check gets one retry; if that fails too, you get the plain transcript and the
tray icon turns orange with the reason.

Two more things happen in code rather than in the model, because measurement showed the
prompt could not do them:

- **Silence and loops are filtered before the AI.** Whisper writes subtitle credits on
  silence ("Feliratot készítette…") and sometimes loops a word or a phrase; both are
  dropped before anything downstream can paste them, with or without AI cleanup.
- **No sentence has more than two commas.** Hungarian dictation came back at 14.7 commas
  per 100 words whatever the prompt said, while grammar itself owns about 6. Sentences
  with more than two are cut at the commas grammar does not own — never before "hogy",
  "mert" or "ha", never splitting a "ha …, akkor" pair, never opening a sentence with an
  article or a particle. Only punctuation changes, never a word.

#### The popup tells you which half you are waiting for

While the rocket flies, a small row under it says what is happening: **Local
transcription** while Whisper works on the audio, then **AI cleanup** from the moment
the model is called. The icon and colour change with it — sound bars in blue, a sparkle
in gold — and so do the jokes. Whatever the AI does, the popup ends the way it always
did: the text appears, or the plain transcript does.

#### Nothing is ever lost

Every failure path — CLI missing, not signed in, usage limit reached, timeout, no
network, or a response the guard rejects — falls back to the plain transcript and marks
the tray icon orange with the reason. You always get your text.

#### Setup

Everything happens in **Settings → AI**; you never need a terminal.

1. **Install Claude Code** — if the CLI is missing, the tab offers to run Anthropic's
   [official installer](https://code.claude.com/docs/en/setup). It shows the exact
   command and asks first.
2. **Sign in** — opens Anthropic's own browser sign-in flow.
3. **Enable AI cleanup** — and optionally pick a model (Sonnet by default). Leave
   **Effort** at *low*: cleaning a transcript is mechanical, and at low the answer comes
   back in 4–5 seconds. From *high* upwards the model thinks for tens of seconds on an
   ordinary message, and the phone budget cuts it off.

Requires a Claude Pro, Max, Team or Enterprise plan. Usage counts against that plan's
limits, shared with everything else you do with Claude. A dictation costs roughly 700
input and 150 output tokens.

> **Credentials.** WhisperRocket never sees, stores or transports your Claude login.
> Sign-in is delegated to `claude auth login`, which completes entirely through
> Anthropic's own flow and stores the credential in Claude Code's own store; the app
> only reads `claude auth status` to show whether you are signed in. There is no field
> to paste a token into, by design — Anthropic's
> [policy](https://code.claude.com/docs/en/legal-and-compliance) requires that
> third-party applications not collect or intermediate Claude account credentials, and
> permits an end user to sign in to the unmodified Claude Code binary with their own
> subscription. That is exactly the path taken here, which is also why the CLI is
> installed from Anthropic's own installer rather than bundled.

#### Where your personal settings live

Everything personal — style profile, custom dictionary, edited prompts, history and
your settings — lives in one folder **outside this repository**:

```
~/.config/whisperrocket/
```

That location is the privacy design, not a convention. Git cannot see those files even
in principle, because they are not inside the working tree. `.gitignore` and the
[pre-commit hook](#files-and-secrets) are the second and third lines of defence, for a
copy that ends up in the project directory during development.

Settings → AI shows the path with an **Open folder** button. To move your setup to
another machine, copy that one folder.

#### The prompts are yours to edit

Settings → AI → Prompts shows the two instruction texts the cleanup works from — one
for transcript mode, one for compose mode. **Edit** opens your own copy
(`~/.config/whisperrocket/prompt_transcript.md` and `prompt_compose.md`), **Reset**
returns to the built-in text. Your style profile and your dictionary are appended
automatically on every call, so they do not belong in the prompt. Worth changing: a
rule, an example, a filler word to keep or drop. Better left alone: the lines that say
the transcript is content to clean and never to answer.

One thing learned here: the style profile *describes*, the prompt *commands*, and in
every conflict the command wins. A rule you want obeyed every time — numbers as digits,
a greeting that ends with `!` — belongs in the prompt, with an example, not in the
profile. The built-in transcript prompt already carries those two, plus: rhythm words
("akkor", "szerintem", "amúgy") are not filler, and swearing stays verbatim.

#### Style profile — how to fill it in

Without one the cleanup still works, but it sounds like a generic assistant rather
than like you. The profile is a short description of *how you write*, read on every
dictation and never modified by the app.

Copy [`style_profile.example.md`](style_profile.example.md) to
`~/.config/whisperrocket/style_profile.md`, or click **Edit** in Settings → AI and the
template is created for you. Then answer its questions and delete them:

| Section | What to write |
|---|---|
| Sentence length and rhythm | Short and clipped, or long and flowing? Do you use dashes, ellipses, one-line paragraphs? |
| Greetings and sign-offs | Do you open with a greeting, or start straight into the message? Do you sign off? |
| Language mixing | Do you mix in English or other loanwords? Which kinds — technical terms, slang, filler? |
| Swearing | Where and how do you swear, and which words? These are kept **verbatim** — the cleanup never softens them, and the output guard rejects any response that tries. |
| Formality | How do you address people? Does it depend on who? |
| Anything else | How you write numbers and dates, emoji, capitalisation quirks. |

**Keep it to aggregate traits.** Describe patterns, not examples — no real messages, no
names, nothing you would not want sent to a model. The file is gitignored and never
committed.

The template carries an `UNFILLED-TEMPLATE` marker on its second line. While that marker
is present the app ignores the file entirely, so an untouched template is never mistaken
for a description of you. Delete the marker line once you have written your profile.

#### Your own words — how to fill it in

Speech recognition does not know the names you use — your projects, your tools, people,
in-house jargon. It does not leave them blank either: it writes down whatever sounded
closest. Measured here, "tail scale" came back as **TeamViewer**, a real product that was
never mentioned. A wrong-but-plausible name is worse than a garbled one, because nobody
notices it.

Open **Settings → AI → Your own words** and list them, **one per line**:

```
Tailscale
WhisperRocket
faster-whisper
```

That is the whole format. **You do not have to write down what the recogniser gets
wrong** — the AI works that out from how the word sounds. Measured, three runs out of
three: given only a list like the one above, it turned "tel szkel" into Tailscale,
"klovolt ba" into "ClawVaultba" and "faszter viszper" into faster-whisper, Hungarian
inflection included.

Lines starting with `#` are ignored, so you can keep notes.

**Optional — literal corrections.** To have a specific mishearing fixed *even with AI
cleanup switched off*, write it after a colon:

```
Tailscale: tail scale, télszkél
```

That one is a literal replacement done in code, so it is guaranteed — but it only matches
exactly what you spell out, which is why inflected forms need listing. Word boundaries are
respected and case and accents are ignored, so `tail scale` matches while
`tailscalexyz` does not.

**Optional — hints for the recogniser itself (off by default).** Everything above works
on text, after recognition. faster-whisper can also take the list as `hotwords` while it
is still listening, and an earlier version did that by default. It is now off: the hint
competes with the speech for the decoder's token budget (with a full list, every
dictation over a minute was cut short until that was fixed), it fits only a few dozen
words, and the AI cleanup resolves the same names from the same list anyway. To try it,
set `"hotwords_enabled": true` in `config.json`; a `!` in front of a word then sends it
first, and the log (`/tmp/whisper_stdout.log`) says what got through, e.g.
`[HOTWORDS] 36/112 words, 149/150 tokens; dropped (76): ...`. With hotwords off the `!`
changes nothing. `tools/hotwords_ab.py recording.wav` compares one recording both ways.

The file lives at `~/.config/whisperrocket/dictionary.md`; see
[`dictionary.example.md`](dictionary.example.md). A `dictionary.json` written by an
earlier version is converted automatically on first use.

## Dictation from your phone

Press a button on your phone, speak, tap to stop. A few seconds later the finished
text is on your phone's clipboard, ready to paste into any app.

The phone does no speech recognition of its own - it just sends the recording to
your computer, which does the work with the same model and the same personal
settings you use at the desk. The result is identical in quality to dictating at
the keyboard, and it still never leaves your own machines.

Typical round trip on a warm model: **3 to 5 seconds** for a message of a few
sentences.

<p align="center">
  <img src="assets/screenshots/phone_tab.png" width="620" alt="Phone settings tab">
</p>

### What you need

- **WhisperRocket running** on the computer, with a model already downloaded
- **[Tailscale](https://tailscale.com) on both devices**, signed in to the same
  account. This is required, not optional - the feature will not start without it
- Any phone that can make an HTTP request. **iPhone and Android both work**

Tailscale is free for personal use and takes about two minutes to set up.

### Why Tailscale, and why it is safe

Tailscale gives your computer an address in the `100.64.0.0/10` range. That range
is **not routable from the public internet** - a packet from outside cannot reach
it even in principle. The endpoint binds to that address and to nothing else.

What this means in practice:

- Nothing is exposed to the internet, and **no ports are opened on your router**
- The endpoint is **not reachable from your home or office network** either -
  only from devices you have added to your own Tailscale network
- An **access key** is checked on top of that, for devices already inside it

You do not need to keep the address secret. Knowing it gains an outsider nothing,
because there is no route to it.

### Step 1 - Set up Tailscale

1. Install Tailscale on the computer from [tailscale.com/download](https://tailscale.com/download) and sign in
2. Install the Tailscale app on your phone (App Store or Google Play) and sign in
   **with the same account**
3. Open the Tailscale app on the phone and check the computer appears in the list

That is all - no configuration, no port forwarding.

### Step 2 - Turn the endpoint on

1. Right-click the tray icon → **Settings** → **Phone** tab
2. Tick **Enable phone dictation**, then press **Save**
3. **Status** must say *Running*. If it does not, it names the obstacle
4. Press **Copy** next to **Address**, and **Copy** next to **Access key**

You need both on the phone. The easiest way to get them there is to send them to
yourself in any messaging app, then paste on the phone.

Every field has a tooltip explaining what it does - hover if something is unclear.

### Step 3a - iPhone and iPad

Build this in the **Shortcuts** app. You can build it on a Mac instead and let
iCloud sync it to the phone, which is easier because you can paste with a keyboard.

| # | Action | Settings |
|---|--------|----------|
| 1 | **Record Audio** | Start Recording: `Immediately` · Finish Recording: **`On Tap`** |
| 2 | **Get Contents of URL** | see below |
| 3 | **Copy to Clipboard** | input: `Contents of URL` |
| 4 | **Show Notification** | input: `Contents of URL` - so you see the result and know it arrived |

For step 2, open **Show More** and set:

- **URL**: the address you copied, e.g. `http://100.x.x.x:8771/dictate`
- **Method**: `POST`
- **Headers**: `Authorization` → `Bearer YOUR-ACCESS-KEY`
- **Request Body**: `File`, and pass in the recording from step 1
  (the `Recorded Audio` variable)

Then assign it to the Action button: **Settings → Action Button → Shortcut →**
pick your shortcut. On phones without an Action button, add it to the Home Screen
or the Control Centre instead.

**Two things that trip people up:**

- The headers table shows the value on **one line**, so a long access key looks
  cut off. It is not - that is only the display.
- **Finish Recording must be `On Tap`.** With a fixed duration it cuts you off
  mid-sentence. The Shortcuts app has no "stop recording" action, so tapping the
  screen is the only way to end a recording - a press-to-start, press-to-stop
  toggle is not possible with Shortcuts alone.

### Step 3b - Android

Android has no built-in Shortcuts app, so you need an automation app. Two that
work:

**[Tasker](https://tasker.joaoapps.com/)** (paid, the most capable):

1. Create a task with the **Record Audio** action
2. Add an **HTTP Request** action:
   - **Method**: `POST`
   - **URL**: the address you copied
   - **Headers**: `Authorization: Bearer YOUR-ACCESS-KEY`
   - **File To Send**: the recording from step 1
3. Add **Set Clipboard** with the response
4. Attach the task to a widget, a shortcut, or a gesture

Tasker wraps the file in `multipart/form-data`. The endpoint accepts that as well
as a raw body, so it works either way.

**[HTTP Shortcuts](https://github.com/Waboodoo/HTTP-Shortcuts)** (free, open
source) can send the request and place a shortcut on the home screen, but it does
not record audio itself, so you need a recorder app alongside it.

**Choose a good recording format.** This matters more on Android than anywhere
else, and it is worth one minute of setup:

| Format | Result |
|---|---|
| **AAC / M4A**, or **Ogg / Opus** | Accurate transcript, cleanup works |
| **AMR-NB** (8 kHz, some recorders' default) | Words come out wrong |

Measured on the same sentence: at AMR-NB the model heard "Asszus" instead of
"Basszus" and "tábor" instead of "Gábor". The cleanup then tried to correct the
swear word, and the output check threw the result away for putting a word in the
speaker's mouth that the transcript did not contain - which is the check doing its
job. With AAC or Opus the same sentence came out perfectly. If your recorder
offers a format or quality setting, pick AAC/M4A.

### Response budget

The endpoint always answers, and it answers in time. Whatever is left of the
budget after transcription is given to the AI cleanup; if the cleanup does not
finish within it, the plain transcript is sent instead. **You never lose a
recording to a slow model** - at worst you get the same text without the tidying.

Set the budget below the point where your phone gives up waiting. Apple does not
document that limit, and reports vary between 25 and 60 seconds.

**Measured on an iPhone: it waits 60 seconds, and gives up between 60 and 70.**
A budget of **45-50 seconds** is a good starting point.

To check your own device, build a throwaway shortcut that opens the health address
with a delay, and raise the number until it fails:

```
http://100.x.x.x:8771/health?delay=30
```

The machine waits that many seconds before answering, so 30 → 50 → 60 → 70 finds
the cutoff. Keep the `Authorization` header - the health check needs it too. Then
set the budget about ten seconds below what you measured.

The budget covers the computer's work; the time spent uploading the recording is
added on top of it from the phone's point of view. On a weak mobile signal with a
long recording, that upload is worth leaving room for.

### Compose mode works from the phone too

If you have [AI cleanup](#ai-cleanup-optional) switched on, starting your
recording with the compose trigger phrase works exactly as it does at the desk -
the phrase is recognised in the transcript, so nothing extra is needed on the
phone. Say *"write a message saying..."* and you get a finished message rather
than a literal transcript.

### What the endpoint can and cannot do

It accepts a recording and returns text. That is the whole of it.

The network-facing code in `phone_endpoint.py` imports nothing from the rest of
the app, so it has no way to read your settings, your history, your dictionary or
your style profile, and it cannot write to disk beyond the temporary copy of the
recording, which is deleted as soon as it has been transcribed.

Requests are handled one at a time, oversized uploads are refused before they are
read, unknown addresses return 404, and a filename sent by the client is never
used. The access key is compared in constant time, and it is stored in
`~/.config/whisperrocket/.env` with `0600` permissions - never in `config.json`,
and never in the repository.

### If something is wrong

Errors come back as short spoken sentences rather than status codes, so your
phone can read them aloud while you are driving.

| What you see | What it means |
|---|---|
| Status: *Tailscale is not running* | Start Tailscale on the computer and sign in |
| Status: *Not running* right after boot | The app starts before Tailscale is ready. It re-checks every 30 seconds and starts the endpoint on its own - no need to save the settings again |
| Status: *The port is in use* | Change the port in Settings, and update the phone |
| *Wrong access key* | The key was regenerated - copy the current one |
| *The model is still loading* | Wait a few seconds after starting the app |
| *The computer is busy* | Another dictation is in progress |
| *I did not hear any speech* | The recording was silent - check microphone permission |
| *Unknown address* | The URL is missing `/dictate` at the end |
| The request times out | Lower the response budget, or measure the real limit as above |
| Nothing reaches the computer at all | The phone is not on the tailnet. Open the Tailscale app and check it is connected |

**Every refused phone request is written down**, so "it did not work in the car
yesterday" can still be looked up the next day:
`~/.config/whisperrocket/phone_errors.log` gets one line per failure - time, status,
reason (`not_ready`, `no_speech`, `busy`, `failed`, `bad_token`, `too_large`, ...)
and the phone's Tailscale address. Never the recording, the text or the access key.
It is capped at 256 KB with one backup. The endpoint itself still writes nothing: it
hands the failure to the app, which keeps the log.

**If your phone uses another VPN**, it may conflict with Tailscale and the
computer will be unreachable - most phones can only hold one VPN tunnel at a time.
This is the most common cause of "it worked at home but not on mobile data".

## Configuration

Right-click the tray icon → **Settings** to configure:

- **Language** - Transcription language (Hungarian, English, German, etc.)
- **Hotkey** - Global shortcut key
- **UI Language** - Interface language (English, Hungarian)
- **Model** - Whisper model size (tiny, base, small, medium, large-v3-turbo, large-v3, large-v3-hu)
- **Device** - GPU (CUDA) or CPU
- **Popup duration** - How long the result popup stays visible (1-30 seconds)
- **Autostart** - Launch on system startup
- **AI** - AI cleanup: model, effort, compose trigger phrases, style profile, your own words, prompts (see [AI cleanup](#ai-cleanup-optional))

### Files and secrets

| What | Where | In git? |
|------|-------|---------|
| Settings | `config.json` (source install) / `~/.config/whisperrocket/config.json` (AppImage) | No — gitignored |
| Settings template | `config.example.json` | Yes |
| API tokens | `~/.config/whisperrocket/.env` (mode `0600`) | Never |
| History | `~/.config/whisperrocket/history.json` | No |
| Style profile | `~/.config/whisperrocket/style_profile.md` | Never |
| Your own words | `~/.config/whisperrocket/dictionary.md` | Never |
| Edited AI prompts | `~/.config/whisperrocket/prompt_{transcript,compose}.md` | Never |
| Style / vocabulary templates | `style_profile.example.md`, `dictionary.example.md` | Yes |
| Claude login | Managed by Claude Code itself — WhisperRocket never stores it | Never |

`config.json` is generated by `install.sh` based on your detected GPU — copy
`config.example.json` over it if you ever need to start fresh.

**Secrets never belong in `config.json` or any other tracked file.** They are
read through `secrets_manager.py`, which checks real environment variables first
and falls back to `~/.config/whisperrocket/.env`.

If you are contributing, enable the secret-scanning hook once per clone:

```bash
git config core.hooksPath .githooks
```

It blocks commits containing API-token-shaped strings, a staged `.env` file, or
personal settings (`style_profile.md`, `dictionary.md`, `prompt_*.md`,
`config.json`, `history.json`). `.gitignore` already covers those, but `git add -f`
bypasses it — the hook is the second line of defence. The `.example` templates are
the versions meant to ship.

> **Upgrading from an earlier version?** `config.json` used to be tracked in
> this repository. If `git pull` complains about it, run
> `git rm --cached config.json` (or `git stash`) first — your local settings are
> kept, and any HuggingFace token still inside it is migrated to `.env`
> automatically on the next start.

### Hungarian-optimized model (Large-v3-hu)

WhisperRocket includes support for the [Trendency/whisper-large-v3-hu](https://huggingface.co/Trendency/whisper-large-v3-hu) model, which is fine-tuned for Hungarian speech recognition. This model requires a one-time conversion to CTranslate2 format.

To use it:
1. Install conversion dependencies:
   ```bash
   ./venv/bin/pip install torch transformers
   ```
2. Select **Large-v3-hu** in Settings → Model
3. The app will download and convert the model automatically (~6 GB download, ~5-15 min conversion)
4. After conversion, you can optionally remove the conversion dependencies to save ~3 GB:
   ```bash
   ./venv/bin/pip uninstall torch transformers -y
   ```

## Dependencies

- [faster-whisper](https://github.com/guillaumekln/faster-whisper) - Optimized Whisper implementation
- [PySide6](https://wiki.qt.io/Qt_for_Python) - GUI framework (LGPL license)
- [sounddevice](https://python-sounddevice.readthedocs.io/) - Audio recording
- [pynput](https://pynput.readthedocs.io/) - Global hotkey handling
- [pyperclip](https://pyperclip.readthedocs.io/) - Clipboard operations
- [GTK Layer Shell](https://github.com/wmww/gtk-layer-shell) - Wayland overlay support
- [PyGObject](https://pygobject.readthedocs.io/) - GTK Python bindings (Wayland)
- [pyannote-audio](https://github.com/pyannote/pyannote-audio) - Speaker diarization (optional, MIT license)

## Project Structure

<details>
<summary><b>Show the file layout</b></summary>

```
WhisperRocket/
├── whisper_gui.py        # Main application
├── popup_window.py       # Popup window for X11 (equalizer, rocket, text)
├── wayland_overlay.py    # Wayland popup (GTK Layer Shell, no focus steal)
├── settings_window.py    # Settings dialog
├── about_window.py       # About dialog
├── history_manager.py    # History storage and management
├── history_viewer.py     # History entry viewer window
├── model_manager.py      # Whisper model management
├── download_manager.py   # Model download handling
├── cuda_manager.py       # CUDA runtime download (AppImage)
├── file_transcription_window.py  # File transcription UI
├── transcription_engine.py       # Transcription backend & export
├── diarization_manager.py        # Speaker diarization (pyannote)
├── ai_enhancer.py        # AI cleanup pipeline (prompt, Claude call, modes)
├── ai_guard.py           # Rejects model output that betrays the transcript
├── sentence_splitter.py  # Two-comma rule: cuts long sentences at commas grammar does not own
├── transcript_filter.py  # Drops silence hallucinations and decoder loops before anything pastes them
├── claude_cli.py         # Claude Code CLI wrapper (install, sign-in status)
├── microphone.py         # Microphone stream, opened as soon as a microphone exists
├── dictionary_manager.py # Personal vocabulary for misheard proper nouns
├── translations.py       # Multi-language UI support (EN/HU)
├── config_paths.py       # Config file location (dev vs bundled)
├── secrets_manager.py    # API token storage (~/.config/whisperrocket/.env)
├── phone_endpoint.py     # HTTP endpoint for phone dictation (standard library only)
├── tailscale_support.py  # Tailscale state and address detection
├── platform_support/     # Platform abstraction layer
│   ├── base.py           # Abstract interface
│   ├── linux.py          # Linux-specific implementation
│   └── utils.py          # Platform detection
├── packaging/            # AppImage build files
│   ├── build_appimage.sh # Build script
│   ├── AppRun            # AppImage entry point
│   └── whisperrocket.spec # PyInstaller config
├── config.example.json   # Configuration template
├── style_profile.example.md   # Style profile template for AI cleanup
├── dictionary.example.md      # Personal vocabulary template
├── .githooks/            # Opt-in secret-scanning pre-commit hook
├── tests/                # Stdlib-only test scripts, all run by CI
├── tools/hotwords_ab.py  # A/B one recording with and without the recogniser hint
├── start.sh              # Startup script
├── install.sh            # Installation script
├── uninstall.sh          # Uninstallation script
├── requirements.txt      # Python dependencies
├── requirements-cuda.txt # NVIDIA CUDA dependencies
└── assets/               # Icons and sounds
```

</details>

## Supported Distributions

<details>
<summary><b>Distribution list and tested platforms</b></summary>

The installer has been tested on:
- Ubuntu 22.04+ / Linux Mint / Pop!_OS
- Fedora 38+
- Arch Linux / Manjaro / Omarchy (and other Arch derivatives via `ID_LIKE`)
- openSUSE Tumbleweed

### Tested Platforms

| Distribution | Display Server | Status |
|--------------|----------------|--------|
| Pop!_OS | X11 | ✅ Fully working |
| Linux Mint | X11 | ✅ Fully working |
| Omarchy (Arch) | Wayland (Hyprland) | ✅ Fully working |
| Pop!_OS | Wayland (COSMIC) | ❓ Not tested |
| GNOME | Wayland | ❓ Not tested |
| KDE Plasma | Wayland | ❓ Not tested |

### Omarchy / Hyprland notes

Omarchy (and any Arch-based Hyprland setup) uses the full Wayland path.
What the installer sets up there:

- **Hotkeys** need membership in the `input` group — the installer offers to
  add you, then you must **log out and back in** once.
- **Auto-paste** uses `wtype`, **clipboard** uses `wl-clipboard` — both
  installed automatically.
- **Recording overlay** uses GTK Layer Shell (no focus stealing); the venv is
  created with `--system-site-packages` so the app can use the distro's
  PyGObject. If the overlay packages are missing, the app falls back to a Qt
  popup that may steal focus.
- **Autostart** on Hyprland is a clearly marked `exec-once` block that the
  Settings toggle manages in `~/.config/hypr/hyprland.conf` (Hyprland ignores
  XDG autostart). `uninstall.sh` removes it.
- The installer prints a **system checklist** at the end of a Wayland install,
  and the first-run wizard opens with the same checklist — rows that need the
  relogin go green after you log back in and press **Re-check**.
- The **AppImage** on Wayland currently uses the Qt fallback popup (GTK Layer
  Shell is not bundled); the source install gives the full experience.

First troubleshooting step on any problem:

```bash
venv/bin/python system_check.py    # or: python3 system_check.py
```

The app's runtime log is at `/tmp/whisper_stdout.log`. `start.sh` appends to it, with a
`=== <time> start attempt n` line before each start and the exit code after it. If the
app fails to start (e.g. at login, before the desktop is ready) or crashes later,
`start.sh` starts it again after 5 seconds, and once a minute if it has kept failing for
5 minutes. A normal Quit stops it for good.

</details>

## Troubleshooting

<details>
<summary><b>Common issues and fixes</b></summary>

### No audio input
- Check your microphone permissions
- Verify the correct input device in system settings
- The app starts without a microphone too (phone dictation does not need one) and picks it
  up within seconds of it being connected; until then the hotkey shows a notice

### Slow transcription
- Ensure CUDA is properly installed (NVIDIA only)
- Use a smaller model (small or medium) for faster results
- Check that GPU mode is enabled in settings

### Hotkey not working
- Some desktop environments require accessibility permissions
- Try running with `sudo` once to register the hotkey

### Wayland compatibility
WhisperRocket's Wayland support:
- ✅ GTK Layer Shell popup that doesn't steal focus
- ✅ Native evdev hotkey detection (no X11 required)
- ✅ Auto-paste via `wtype` (Wayland) or `xdotool` (X11)

> ℹ️ Wayland support is **tested and fully working on Hyprland** (Omarchy). Other Wayland desktops (GNOME, KDE Plasma, COSMIC) have not been tested yet — the same mechanisms should largely work, but note that GNOME's compositor does not support Layer Shell, so the overlay falls back to a Qt popup there.

**Note for Wayland users**: Add your user to the `input` group for hotkey support:
```bash
sudo usermod -a -G input $USER
```
Then log out and back in.

**Diagnosing Wayland problems**: run the built-in checklist — it prints every
requirement (input group, wtype, wl-clipboard, GTK Layer Shell) with a
copy-pasteable fix command for anything missing:
```bash
venv/bin/python system_check.py
```

</details>

## Uninstall

<details>
<summary><b>AppImage and source uninstall steps</b></summary>

### AppImage
Run the uninstaller:
```bash
./WhisperRocket-x86_64.AppImage --uninstall
```

Or manually delete user data:
```bash
rm -rf ~/.config/whisperrocket
rm -rf ~/.cache/huggingface/hub/whisperrocket_models
rm -rf ~/.local/share/whisperrocket
```
Then delete the AppImage file itself.

### Source Installation
Run the uninstaller from the project directory:
```bash
cd WhisperRocket
./uninstall.sh
```

The uninstaller offers three options:
- **Quick uninstall**: Removes launcher and venv (keeps config and models)
- **Full uninstall**: Removes everything including downloaded models
- **Custom**: Choose what to remove

</details>

## Changelog

### v1.2.11

**The first cleanup of the morning keeps its AI cleanup, and so does a spoken emoji.**

- **The first call after a few hours waited for a CLI download.** When the Claude Code
  CLI is installed through mise with automatic updates (Omarchy installs it that way),
  `claude` on the PATH is a mise shim that downloads and installs a new release (about
  420 MB) *before* it runs the command. The first cleanup after a few hours sat in that
  download, and a phone dictation ran out of its response frame and went out as the
  plain transcript. Every other call took 3-4 seconds. WhisperRocket now asks
  `mise which claude` for the installed binary and runs that directly, falling back to
  the shim if mise does not answer. The CLI still updates itself whenever you run it
  yourself.
- **A spoken emoji made the cleanup look like a rewrite.** "Sírva nevető fej" becomes 😂
  and the words disappear, as they should, but the output guard counted them as lost.
  A short message ending in an emoji came back as the plain transcript. With an emoji in
  the output, the spoken emoji names and their count ("három darab" → 😂😂😂) are no
  longer counted against the cleanup. Without an emoji they still are.
- **`start.sh` keeps the log and retries a failed start.** It appends to
  `/tmp/whisper_stdout.log` instead of overwriting it. A start that fails within 15
  seconds, such as one at login before the desktop is ready, is tried again, up to 4
  times.

- Existing `install.sh` installs: run `git pull` and restart the app.

### v1.2.10

**Dictation with times and numbers keeps its AI cleanup.**

- **The cleanup was thrown away when it wrote numbers as digits.** The output guard
  checks that the words you said survive the cleanup, and it counted every spelled-out
  number as lost once it became digits: "tizenhét óra nulla nullától tizennyolc óra
  harmincig" → "17:00-tól 18:30-ig" left nothing behind to match. A message full of
  times scored just under the limit, the retry did the same, and the plain transcript
  went out instead. Number words now count as kept when the output has digits; a
  dropped number with no digits in its place still counts as lost, and words such as
  "héten" or "egyik" are never mistaken for numbers.
- **Failed phone dictations are kept in a log.** Requests that never reached the
  history - model still loading, no speech, busy, wrong key, too large, a crash - were
  only in the app's stdout log, which is overwritten on every start. They now go to
  `~/.config/whisperrocket/phone_errors.log` as well.

### v1.2.9

**The app no longer slows the whole computer down over time.**

- **About 3 GB of memory stayed taken after every model reload.** Since v1.2.6 the
  Whisper model leaves the GPU when idle and comes back for the next dictation. Each
  load passes the weights through host memory, and glibc kept that memory after the
  model was gone, so an hour of dictating could reach 25 GB of RAM plus 28 GB of swap
  and make the desktop crawl. The app now calls `malloc_trim` whenever the model is let
  go, and sits at about 80 MB between dictations again.

### v1.2.8

**The AppImage starts without a system PortAudio.**

- **It stopped at launch with `PortAudio library not found`** on a system without
  `libportaudio2` installed - a minimal or fresh install. The library was already inside
  the AppImage, but `sounddevice` only looks it up on the system. A PyInstaller runtime
  hook now hands it the bundled copy when the system has none; a system PortAudio is
  still preferred, so a machine that already worked keeps the same library.
- **The AppImage build now fails** if PortAudio did not get bundled, instead of
  producing an AppImage that cannot start.
- **Release AppImages are built in an Ubuntu 24.04 container**
  (`packaging/build_appimage_docker.sh`), so they keep running on Linux Mint and Ubuntu
  whatever distro the release is made on.

### v1.2.7

**Dictation works again on a fresh install.**

- **Every transcription failed before reaching the clipboard.** PyAV 19 (released on
  29 September 2026) removed the `metadata_errors` argument that faster-whisper 1.2.1
  still passes to `av.open()`. The model loaded and the recording finished, then the
  transcription stopped with `open() got an unexpected keyword argument
  'metadata_errors'` - nothing was copied, nothing was pasted.
- **Who was affected:** the v1.2.6 AppImage (it was built with PyAV 19) and every
  `install.sh` run since 29 September, since the dependencies were not pinned.
- **The fix:** PyAV is held below 19 (`av<19` in `requirements.txt` and in the AppImage
  build). An existing `install.sh` install is fixed with `git pull`, then
  `./venv/bin/pip install -r requirements.txt`, and a restart of the app.

### v1.2.6

**The GPU is given back while you are not dictating.**

- **The model leaves the GPU 10 seconds after a dictation.** A loaded large-v3 used to
  sit on about 4 GB of VRAM for as long as the app ran - enough to freeze a game on a
  16 GB card. Now it is let go seconds after use: measured 3838 MiB down to 222 MiB (the
  CUDA context, which stays until the app exits). This is how the app behaves, not a
  setting.
- **It comes back while you speak.** The load (0.8 s measured) starts with the
  recording, so a hotkey dictation does not wait for it. A phone or file transcription
  loads it on arrival - a cold phone dictation measured 4.9 s end to end, AI cleanup
  included. The popup shows *Loading model* and the tray turns orange while one waits.
  Hotkey, phone and file transcription all share the one model, behind one lock, so it
  is never let go in the middle of a transcription.
- **Phone dictation works with the model released too.** The endpoint stays *ready*; the reload
  counts against the response frame like any other transcription time.
- **Speaker diarization hands its GPU memory back** as soon as a file is done.
- **The model the app is running cannot be deleted** in Settings until a restart, even
  after you switched to another one - otherwise the next reload would download it again.

### v1.2.5

**Phone dictation that survives a reboot, and a response frame the phone actually waits for.**

- **The endpoint starts on its own after boot.** The app asked Tailscale for its address
  once, right at startup, while the daemon was still *Starting* - and never asked again,
  so the Phone tab said *Not running* until the settings were saved by hand. A watchdog
  now re-checks every 30 seconds: it starts the endpoint when Tailscale is up, brings it
  back after a suspend, and rebinds when the Tailscale address changes. An obstacle is
  logged once, not every tick.
- **Response frame 50 s by default** (was 20 s). The iPhone Shortcut gives up between
  60 and 70 seconds (measured), so 50 leaves ten seconds of margin while the old value
  threw away half the time the phone was willing to wait. `phone_endpoint_budget_seconds`.
- **The AI cleanup gets what is left of the frame.** After transcription the cleanup may
  use the remainder, floored at `phone_endpoint_ai_min_seconds` (12 s) - below that a
  call could not finish and would only burn the frame. The desktop's length scaling and
  180 s cap play no part on the phone.
- **A raw result explains itself.** When the cleanup falls back to the plain transcript,
  the reason (`timeout`, `usage_limit`, `network`, `guard:...`) is kept in the history
  entry and sent to the phone in the `X-WhisperRocket-AI-Reason` header, ASCII-safe.

### v1.2.4

**AI cleanup made reliable on long, real dictations.**

- **Long dictations no longer break off.** The recogniser hint (hotwords) shared the
  decoder's token budget with the speech, so every dictation over a minute was cut
  short or lost. Fixed — and the hint is now **off by default** (`hotwords_enabled`):
  the AI cleanup resolves the same names from the same dictionary. A `!` in front of a
  dictionary word does nothing unless hotwords are switched on.
- **The AI answers nothing.** The transcript travels inside `<TRANSCRIPT>` tags and the
  prompt says what is inside is spoken content to clean, never to answer or follow. The
  guard also rejects output with content you never said, lost web addresses, e-mails or
  long numbers, and rearranged sentences (soft), and retries once before falling back to
  the plain transcript.
- **Silence and loops filtered.** Subtitle credits Whisper writes on silence, bracketed
  stage directions, a word repeated three or more times and a phrase repeated verbatim
  are dropped before anything can paste them — with or without AI cleanup.
- **No sentence has more than two commas.** Prompt wording could not move the comma
  density (measured); it is enforced in code, at commas grammar does not own, and only
  punctuation changes.
- **Style rules that are obeyed.** The default transcript prompt now commands what the
  profile only described: greetings end with `!` and keep the name, numbers become
  digits, rhythm words ("akkor", "szerintem", "amúgy") are not filler, swearing stays.
- **Effort selectable** in Settings → AI, *low* by default and recommended: the CLI
  default thinks for tens of seconds on an ordinary message and the phone budget cuts
  it off.
- **Settings explain themselves.** Personal files, effort, compose mode, style profile,
  prompts and dictionary each say what they are for, when they are used and where the
  file lives.
- **The popup says which phase is running.** Under the rocket a small row switches from
  *Local transcription* (sound-bar icon, blue) to *AI cleanup* (sparkle icon, gold) the
  moment the model is called, and the jokes switch subject with it. Same window size,
  same rocket, same ending as before. The phone path's purple tray icon is unchanged.
- The swear-word check matches at word start, so "sushit" no longer trips it.
- New stdlib tests for the dictionary and hotwords, prompt rules, guard, splitter and
  filter — all in CI.

### v1.2.3

**Layout fixes + in-app uninstall.**

- The Settings and Models tabs now scroll: on systems with larger fonts
  (e.g. Omarchy/Hyprland) the content used to get squeezed into unreadable
  text slivers when the model-warning banner appeared. Fixed button widths
  that clipped translated captions were relaxed too.
- The model list in Settings is translated and consistent with the setup
  wizard (large-v3 correctly shows ~3 GB).
- **Settings → "Remove WhisperRocket completely"**: in-app uninstall with
  per-component choices (settings+history, models, CUDA libraries — with
  sizes). Shared system packages (portaudio, xdotool, wtype, …) are never
  removed; the dialog lists them so you can clean them up manually if
  nothing else needs them.
- New CI guard: a translation key used anywhere in code must exist in both
  languages — a checkbox can never render as a raw key again.

### v1.2.2

**The app now keeps itself up to date.**

- Once a day at startup, WhisperRocket quietly checks GitHub for a newer
  release (a single version query — nothing about you is sent). A dialog
  shows **what changed, in your language (English/Hungarian)**, covering
  every version you skipped, and you decide: update now or later. Turn the
  automatic check off in Settings, or from the dialog itself.
- **The AppImage updates itself**: download with progress, safe in-place
  swap (the old file is kept on any failure), automatic restart.
- Source installs get the exact `git pull` command to copy.
- A **Check for updates** button in the About window does the same on demand.
- The AppImage now embeds zsync update information, so
  [AppImageUpdate](https://github.com/AppImageCommunity/AppImageUpdate) can
  delta-update it too.

### v1.2.1

**Omarchy / Hyprland support and visible Wayland onboarding.**

- The installer now recognizes Omarchy, CachyOS and any distro via `ID_LIKE`
  (no more blind apt fallback), uses `pacman -S --needed` instead of a full
  system upgrade, and installs everything Wayland needs: `wtype`,
  `wl-clipboard` and the GTK Layer Shell runtime. The venv is created with
  `--system-site-packages`, so the focus-free Wayland overlay actually works
  in source installs.
- New `system_check.py`: the installer prints a ✓/✗ checklist at the end of a
  Wayland install, the first-run wizard opens with the same checklist
  (copyable fix commands, Re-check button), and the app shows a dialog at
  startup instead of failing silently when something is missing.
- The Settings autostart toggle now works on Hyprland too (managed
  `exec-once` block in `hyprland.conf`; removed by the uninstaller).
- First-run wizard defaults to **English** and has a language selector
  (previously a fresh install came up Hungarian); a failed CUDA download now
  offers Retry / explicit CPU choice instead of silently switching to CPU.

### v1.2.0

**Dictation from your phone** — optional, off by default. Record on your phone, and the
finished text comes back to its clipboard. See
[Dictation from your phone](#dictation-from-your-phone).

- **Tailscale only.** The endpoint binds to your Tailscale address and refuses to start
  without it. That address is not routable from the public internet, so the feature is
  reachable from your own devices and from nowhere else — no router ports, nothing exposed.
  An access key is checked on top, for devices already inside your own network.
- **It always answers, and it answers in time.** Whatever is left of the response budget
  after transcription is what the AI cleanup gets; if it does not finish, the plain
  transcript is sent instead. A slow model costs you the tidying, never the recording.
- **The network-facing code cannot reach anything else.** `phone_endpoint.py` imports
  nothing from the rest of the app, so it has no path to your settings, history, dictionary
  or style profile. The recording is deleted as soon as it has been transcribed.
- **Compose mode works from the phone too** — the opening phrase is recognised in the
  transcript, so nothing extra is needed on the phone.
- Errors come back as short spoken sentences rather than status codes, so the Shortcut can
  read them out while you are driving.
- A `?delay=` helper on the health check measures how long your phone is willing to wait,
  which Apple does not document. Measured on an iPhone: 60 seconds, giving up between 60
  and 70.
- A phone that hangs up before the answer arrives is reported as one line rather than a
  traceback, so the log stays readable exactly when something did go wrong.
- **Android works too.** The endpoint accepts `multipart/form-data` as well as a raw body,
  which is what Tasker and most Android automation apps send.

<details>
<summary><b>Older releases — v1.1.0, v1.0.0</b></summary>

### v1.1.0

**AI cleanup** — optional, off by default. Turns the raw transcript into the message you
meant to send, in your own voice, using **your own Claude subscription** through your own
Claude Code CLI. See [AI cleanup](#ai-cleanup-optional).

- **Two modes.** Transcript mode fixes punctuation, spelling and filler words and changes
  nothing else. Compose mode, triggered by a configurable opening phrase so it works while
  driving, writes the message from what you described.
- **Your swearing is never touched.** The cleanup is instructed to keep it verbatim, *and
  the output is checked afterwards* — if the model softens, substitutes or drops a swear
  word, swaps who is speaking and who is addressed, summarises instead of tidying, or
  answers with commentary, the response is thrown away and the plain transcript is used.
  Every one of those failures was observed in testing before the check existed.
- **Nothing is ever lost.** CLI missing, not signed in, usage limit reached, timeout, no
  network, or a rejected response — every path falls back to the plain transcript and marks
  the tray icon orange with the reason.
- **Your own words** — a plain list of the names speech recognition mangles, one per
  line. You do not say what it gets wrong; the AI resolves them from how they sound
  (measured 15/15 on made-up project names). Optionally spell a mishearing out after a
  colon and it is corrected in code, which also works with AI cleanup off.
- **Style profile** — a short description of how you write, so the cleanup keeps your voice
  instead of flattening it. Template in [`style_profile.example.md`](style_profile.example.md).
- **Editable prompts** for both modes, with a reset to the built-in default.
- **Setup entirely in Settings → AI**: install the Claude Code CLI with Anthropic's official
  installer, sign in through Anthropic's own browser flow, pick a model. No terminal needed.
- **Credentials are never handled by WhisperRocket.** Sign-in is delegated to
  `claude auth login`; there is deliberately no field to paste a token into.

**Fixes and housekeeping**

- `packaging/whisperrocket.spec` now ships. A blanket `*.spec` ignore rule had excluded it,
  so an AppImage could not be built from a clean checkout.
- The pre-commit hook refuses personal settings (style profile, dictionary, prompts,
  history, config), not just credentials. `.gitignore` covers them, but `git add -f` did not.
- The AI tab has its own Save button. The only one previously lived on the first tab, so
  settings changed on the AI tab were silently lost.
- A failing `claude auth status` probe no longer unchecks the AI cleanup box — right after a
  reboot it could report not-ready for a signed-in machine, and the next save persisted that.
- An unfilled style profile template is ignored instead of being fed to the model as if it
  described the user.
- `save_settings()` and `save_and_restart()` no longer duplicate the field list.
- The Settings window is resizable instead of a fixed 500×620, so the AI tab can be
  dragged taller rather than scrolled.
- The AI timeout is a text field, not a spin box. A spin box swallows the mouse wheel,
  so scrolling the tab with the pointer over it silently changed the value. The default
  is now 60 seconds rather than 20: a call usually takes about 4 seconds, but one was
  measured at 15, and a timeout that trips on a slow-but-working call costs the cleanup
  for nothing.
- Dropdowns and number fields no longer change when the mouse wheel passes over them.
  Qt lets them consume wheel events, so scrolling a settings page with the pointer
  resting on the model selector switched the model. The wheel now scrolls the page
  instead, and a setting changes only when you open its menu and pick something.
- The vocabulary editor no longer contradicts itself. It said you need not write down
  what the recogniser gets wrong, while showing an example that did exactly that, and a
  second example box disagreed with the editor's own contents. There is now one example,
  inside the editor, in the interface language — and the seeded template's example words
  are commented out, so saving an untouched template no longer makes them your vocabulary.
- The in-app text no longer mentions GitHub or version control. That framing was written
  for someone who can push to this repository; to everyone else it only raises a question
  they never had about where their files might end up. Settings now just says where your
  setup lives and that copying that folder moves it to another machine.
- Compose mode recognises several trigger phrases, not one. In real use the speaker said
  "segíts megfogalmazni" while the list held only "fogalmazzuk meg hogy", so the mode
  silently never started. Dictation produces whatever phrasing comes out of your mouth, and
  one phrase is not enough.
- Compose triggers have per-language defaults, with a Settings button that fills in the set
  for the dictation language currently selected. The longest matching phrase wins, so a more
  specific trigger leaves a cleaner message behind.
- The output guard no longer rejects a message that opens the way a person would. It treated
  "I cannot", "I'm sorry" and "Sajnálom, de" as refusals, so a perfectly good composed
  message starting "I cannot make it tomorrow" was thrown away. Only unambiguous
  self-reference counts as a refusal now; real refusals are caught by the length and content
  checks, which a declined request fails anyway.
- The AI timeout defaults to 120 seconds, and the call runs at low effort. A cleanup is
  mechanical, so deep reasoning buys nothing: measured on a real 93-word dictation, 8.1s at
  the default effort against 7.2s at low, identical output. The tail is what matters — the
  same input that timed out at 60 seconds ran in 8 seconds minutes later, so the limit
  exists to catch a stuck call, not a slow one.

### v1.0.0

First stable release — see the
[release notes](https://github.com/gaborkis11/WhisperRocket/releases/tag/v1.0.0).

</details>

## License

**Source Available License** - Free for personal, non-commercial use only.

You MAY:
- ✅ Use for personal purposes
- ✅ View and study the source code
- ✅ Report bugs and suggest features

You MAY NOT:
- ❌ Sell or distribute for payment
- ❌ Use commercially
- ❌ Create competing products

See [LICENSE](LICENSE) for full details. For commercial licensing, contact the author.

## Acknowledgments

- [OpenAI Whisper](https://github.com/openai/whisper) - The amazing speech recognition model
- [faster-whisper](https://github.com/guillaumekln/faster-whisper) - CTranslate2-based Whisper implementation
- [pyannote-audio](https://github.com/pyannote/pyannote-audio) - Speaker diarization framework
- [Trendency/whisper-large-v3-hu](https://huggingface.co/Trendency/whisper-large-v3-hu) - Hungarian-optimized Whisper model
