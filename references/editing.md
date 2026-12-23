# Timing and effects for Rock The Yacht

## Owner audio

When several songs are supplied, compare the strongest usable passages at similar loudness. Listen for a recognizable opening, space for the guest reaction, a change in energy and a finish or loop point. Pick the best match for the actual outing. A vocal can set up a cut even if the drums enter later. Try the most promising phrase against picture before committing.

To find candidate accents in an owner file, run from the skill directory with Python 3, NumPy and FFmpeg. Example numbers are replaceable. Listen to the full track first.

```bash
python3 scripts/onsets.py "/path/to/owner-song.wav" --start 12.5 --seconds 24 --fps 30000/1001
```

The script reads up to 30 seconds starting at the specified source time. It reports the decoded length, an estimated pulse and candidate sound attacks. Each attack has a source time, seconds since the trim and a zero-based frame assuming the excerpt starts at reel time zero. Relative strength is measured within the excerpt. Confirm hits against the sound and visible action. Half-time, double-time, syncopation, soft passages and tempo changes can mislead the estimate. A null BPM means the pulse is uncertain. Mark the phrasing manually if necessary.

Use the actual project frame rate. When changing the playback speed, analyze the rendered, retimed music stem from zero and record the original trim separately. For example, 25.2 seconds of source at 1.05× yields 24 seconds. Check the downbeat again after encoding. A musical hit can meet the splash, the turn or the moment a speed ramp settles within a continuous shot.

At 125 BPM, a half beat is 0.24 s, a beat is 0.48 s and four beats last 1.92 s. Twelve four-beat bars total 23.04 s. Use these as a worked example only. At 90 BPM the same twelve bars take 32 s, so try ten bars or choose a shorter phrase. Never stretch the edit just to reach 30 seconds.

## Rhythm and continuity

Use the [offline demo](demo.html) to compare example shot timings at different tempos and inspect the ocean title layers. The demo uses fictional takes. In an actual cut, an energetic passage might support four details in under a second, followed by a held aerial. An uninterrupted jump can last three or four beats. Keep returning to an identifiable person, object or colour so a change of scale still feels like part of the same event.

## Shape the story around available shots

- **Party.** Open just before the jump, show friends at the rail, return for the splash and their reaction, then catch the next friend stepping up. A question like “Who’s going in first?” works if the footage answers it.
- **Escape.** Start with spray or a wake, follow a guest from the dock to open water, then hold the quiet sunset through a musical release. Use a gentler rhythm when the song calls for it.
- **Celebration.** Tease a face lighting up. Show hands preparing a surprise, the reveal and the same guest reacting. Keep the toast or laugh audible if the source allows it.

## Ocean title

Use a true moving pass with enough open water to read the name. Finish retiming, crop and stabilization before tracking. For an oblique shot, match the water plane's perspective using stable surroundings or a solved camera. For a straight-down pass, match translation, scale and rotation. Avoid tracking drifting foam.

Stack the grade-matched base, perspective-tracked **ROCK THE YACHT** in off-white, then a synchronized copy of the original yacht isolated with a moving mask. Begin with a bold clean face such as Manrope. Leave a beat or two of legibility before the bow reaches the words. Add very gentle water texture only to the lettering. Let foam reduce the title opacity behind the stern when convincing.

Protect fine rails, crew and rigging. Step through entry, widest overlap, sudden motion and exit. Look for sliding letters, halos and flicker. Correct the mask locally. If the drone is hovering over crowded boats or the mask cannot be made clean, use an unobstructed shot or skip the effect.

## EditX effects

Use the user's existing EditX library or an EditX effects folder the user supplies. Look for `assets/editx/air.flac` and `assets/editx/low.flac` in a local installation if present, or `assets/synth/air.flac` and `assets/synth/low.flac` under the installed EditX skill. This public distribution contains no audio. If the effects are absent, keep clean production sound, mark any missing cues and never substitute another library.

For the original EditX files, Air peaks near 0.315 s and Low near 0.024 s. For a sweep into a cut at 4.000 s, place Air at 3.685 s. For an impact at 9.600 s, place Low around 9.576 s. Listen for collisions with percussion. If another effect is needed, audition original or CC0 effects from the installed EditX library only. Use the effect library alone. Keep the music choice within the owner's supplied files.

## Retention test

If asked for variants, compare an action-first opening with a bow cutting through spray. Change the first 1.5 seconds only. Keep the remaining edit, music, speed, duration, caption and cover the same. Compare the retention curve at three seconds and the payoff, average watch time and shares per 1,000 views after comparable periods. If many viewers leave before the reveal, bring it forward. Repeat on another trip before making a default. Never infer performance from sample files alone.
