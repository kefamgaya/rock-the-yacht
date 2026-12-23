# Rock The Yacht

An AI editing skill for turning a folder of yacht footage into **one vertical reel of 30 seconds or less**. Give the editor the whole shoot and the owner's songs. It chooses the takes, records the exact source ranges and explains the decisions.

[Skill instructions](SKILL.md) · [Shot selection](references/selection.md) · [Music and effects](references/editing.md) · [Interactive demo](references/demo.html)

## Install with an AI agent

Paste this into an agent that can install local skills.

> Install https://github.com/kefamgaya/rock-the-yacht from the repository root on the main branch as the skill rock-the-yacht. The root contains SKILL.md. Keep agents, references and scripts together. Check for Python, FFmpeg, FFprobe and NumPy, then tell me how to invoke it. Preserve any existing private media and local effects.

### Codex

Choose one of these two installation methods.

In a Bash terminal with Git installed, clone the repository into a new skill directory.

```bash
skills="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills"
git clone --depth 1 https://github.com/kefamgaya/rock-the-yacht.git "$skills/rock-the-yacht"
cd "$skills/rock-the-yacht"
```

Start a new session and invoke `$rock-the-yacht`. If the folder already exists, review the installed copy before updating it.

With the Codex skill installer available, the equivalent repository path is `.` and the explicit installation name is `rock-the-yacht`.

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo kefamgaya/rock-the-yacht --path . --name rock-the-yacht
```

### Other AI editors

Clone or download the repo. Keep the folder named `rock-the-yacht` under your agent's supported skills directory, with [SKILL.md](SKILL.md) directly inside. For an editor without skill discovery, attach the folder and ask the agent to follow that file. Open `references/demo.html` locally to try the tempo and ocean title controls.

The agent needs video and audio review capabilities to judge a take, plus a timeline editor or rendering tools to finish a video. The helper scripts handle inventory, timing and verification. The agent makes the creative choices.

## Try it

> Use $rock-the-yacht. Review every clip in the supplied footage folder. Choose the best takes yourself and give me the filenames, source timecodes and reasons. Pick the best part of the owner's playlist and cut a 20–25 second reel. If there’s a clear drone pass, put ROCK THE YACHT on the water behind the boat.

For a selection pass alone, ask for the cut list before rendering. If the owner has not sent songs yet, the editor can choose the footage and propose picture timing now.

### What a choice looks like

| Take | Decision | Reason |
| --- | --- | --- |
| `cake-close.mov` · 4.10–5.50 s | Use for the reveal | Both hands and the candles stay visible in a vertical crop. |
| `cake-wide.mp4` · 0.80–2.20 s | Keep as an alternate | The setting is clear, but a shoulder hides the candles. |
| `deck.mov` · 6.50–8.50 s | Cut to the reaction | The same guest smiles and the cheer finishes cleanly. |

This fictional example is part of the [complete decision list](references/selection.md#record-the-choices). The skill accounts for duplicates, unused takes and unreadable files. It can use two different moments from the same source.

## Sound and picture

- **Music** comes only from the owner’s supplied files. The editor chooses the passage and speed, respects locked tracks and checks the musical accents after retiming.
- **Added effects** come only from a local EditX library. Without it, the editor leaves those cues clean. Preserve useful live sound such as a laugh or a splash.
- **Ocean title** uses a moving mask over tracked lettering. The yacht, passengers and rails stay in front. Save it for a shot with a clear crossing.
- **Privacy** matters when working with a public checkout. Store project media, inventories, selects and renders outside this repo. The public package contains no client footage, music or EditX audio files.

## Tools and checks

The instructions work on their own. The optional command-line helpers use Python 3.10 or newer. Install FFmpeg with FFprobe on your PATH for media operations. NumPy is needed for audio analysis and the full test suite. Run these commands from the repository root in a Python environment of your choice.

```bash
python3 -m pip install -r requirements.txt
ffmpeg -version
ffprobe -version
python3 -m unittest discover -s tests -v
```

The tests create their own temporary media. For a real job, substitute local paths below. The editor writes the [selects CSV](references/selection.md#record-the-choices) after watching the clips.

```bash
python3 scripts/inventory.py /project/footage > /project/inventory.json
python3 scripts/check_selects.py /project/inventory.json /project/selects.csv
python3 scripts/onsets.py /project/owner-song.wav --start 12 --seconds 24 --fps 30
python3 scripts/check_reel.py /project/reel.mp4 --decode
```

For a selection pass before sequencing, use `check_selects.py` with `--selects-only` and leave the reel time columns blank. The inventory reports metadata and byte-identical copies. The cut-list checker flags missing decisions, invalid source intervals and picture placements beyond 30 seconds. Treat detected accents as candidates. The export check verifies a vertical file with sound and measures the longest track, including delayed audio. Watch the final encode to confirm timing, masks and sound.
