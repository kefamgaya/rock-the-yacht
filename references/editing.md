# Timing and effects for Rock The Yacht

## Owner audio

When several songs are supplied, compare the strongest usable passages at similar loudness. Listen for a recognizable opening, space for the guest reaction, a change in energy and a finish or loop point. A vocal can lead into the first strong drum hit over one moving shot. Try the most promising phrase against picture before committing.

To find candidate accents in an owner file, run from the skill directory with Python 3, NumPy and FFmpeg. Example numbers are replaceable. Listen to the full track first.

```bash
python3 scripts/onsets.py "/path/to/owner-song.wav" --start 12.5 --seconds 24 --fps 30000/1001
```

The script reads up to 30 seconds starting at the specified source time. It reports the decoded length, an estimated pulse and candidate sound attacks. Each attack has a source time, seconds since the trim and a zero-based frame assuming the excerpt starts at reel time zero. Relative strength is measured within the excerpt. Confirm hits against the sound and visible action. Half-time, double-time, syncopation, soft passages and tempo changes can mislead the estimate. A null BPM means the pulse is uncertain. Mark the phrasing manually if necessary.

Use the actual project frame rate. When changing the playback speed, analyze the rendered, retimed music stem from zero and record the original trim separately. For example, 25.2 seconds of source at 1.05× yields 24 seconds. Check the downbeat again after encoding. A musical hit can meet the splash, the turn or the moment a speed ramp settles within a continuous shot.

At 125 BPM, a beat is 0.48 s and four beats last 1.92 s. Twelve four-beat bars total 23.04 s. Use these as a worked example only. At 90 BPM the same twelve bars take 32 s, so try ten bars or choose a shorter phrase. Never stretch the edit just to reach 30 seconds.

## Rhythm and continuity

1. Listen to the music alone at normal speed and moderate volume. Mark the pulse a listener can easily tap, especially the recurring kick and clear backbeat. Mark the first strong hit of each bar and the drop separately. Check by ear where the drums stop and return. A tempo estimate can keep ticking through silence.
2. Make a short list of usable main beats with their times and nearest output frames. Check for drift against the actual audio after trims or splices. Leave out subdivisions, soft percussion, isolated synth notes and vocal syllables. An onset detector can find all of these, so its raw output is unsuitable as an automatic cut list.
3. Start on a visually strong gesture. Keep any pickup continuous. Land the first cut and first readable hook card together on the first clear main beat. When the track starts directly on that beat, put the hook on frame zero and cut on the next main beat. Put the answer on a strong downbeat and keep the text anchored across intervening cuts.
4. Use one full beat per view in the fast passages. Let a reveal, crossing or group reaction play through several beats where helpful. Hold through drum breaks and the echo after the final hit. Continue to time lyric words to the voice within a shot. A word entrance alone does not call for a picture cut.
5. Before adding effects, play the music at phone volume with the picture hidden. Tap again and check every picture change against the main pulse. Aim for the nearest frame to the audible attack. Move or drop any cut that needs an extra effect to make sense. Check the first card and biggest action again on the encoded reel.

In the 150 BPM six-yacht recut, the vocal pickup occupies about 1.2 seconds. The first card and first picture cut land together at frame 36. The answer arrives four beats later at frame 84. The camera stays with the diver through the quiet question, then the hands touch water at frame 420 as the kick returns. The last bass hit opens a single sunset shot at frame 564. These are zero-based frames at 29.97 fps for that particular music edit.

Cut to the gesture inside the shot. Trim the lead-in so a raised hand, turn or splash lands on the accent. If a face appears to sing, check the mouth against the actual syllables at normal speed. When the words differ, use a natural reaction, a profile, a detail or a wider angle over that phrase. A silent drone take can support a beat through movement alone.

Use the [offline demo](demo.html) to compare example shot timings at different tempos and inspect the ocean title layers. The demo uses fictional takes. Four details can fill one four-beat bar, followed by a held aerial. Keep returning to an identifiable person, object or colour so a change of scale still feels like part of the same event.

## Stabilization

Assess each take with a little extra footage on both sides of the intended cut. Track the shoreline or other fixed features for camera shake. For a tight shot that follows a yacht, track rigid points on the hull. Exclude waves, spray and moving guests from the camera estimate. Smooth bumps and unintended roll while retaining the direction and speed of the orbit or push. Use the smallest crop that hides borders and keeps the action in frame.

Check the final vertical crop at delivery speed after every speed change. Watch the horizon, mast and rails for wobble, a sudden zoom or uneven steps from skipped or repeated frames. Ease the move, shorten the range or choose a cleaner angle if correction distorts the picture. Rebuild any water tracking and masks affected by framing or timing changes.

## Shape the story around available shots

- **Party.** Open just before the jump, show friends at the rail, return for the splash and their reaction, then catch the next friend stepping up. A question like “Who’s going in first?” works if the footage answers it.
- **Escape.** Start with spray or a wake, follow a guest from the dock to open water, then hold the quiet sunset through a musical release. Use a gentler rhythm when the song calls for it.
- **Celebration.** Tease a face lighting up. Show hands preparing a surprise, the reveal and the same guest reacting. Keep the toast or laugh audible if the source allows it.

## Motion graphics

Ease position, scale and rotation in and out. Start the move early enough for the word to land on the vocal, leave a readable hold, then clear the action. An occasional reverse curve can pull a title back slightly before it settles or send a graphic back along its path. Keep people, mouths, wakes, dives and splashes moving forward in time.

For depth, match the shot's perspective and light direction. Keep the letter faces crisp, use a short extrusion or soft contact shadow and let real foreground objects occlude the type when appropriate. Check on a phone that the sides of adjacent letters stay separate and that the words clear faces and the payoff.

### Fast party edits

The owner's reference for a high-energy edit is Warner FX. Use the requested movement and the music to shape an original cut. When an example is available, check which movements actually match it.

Here are starting points from the six-yacht edit at 29.97 fps. Adjust the timing to the new track and the space in each shot.

- Make the hook readable at full size on the first main hit. In a 48-frame phrase, try scale keys of 103% at frame 0, 99% at 9, 100% at 36 and 91% on exit. Ease into and out of the turnaround. Keep the hook anchored across the shot changes.
- For a lyric, start with the face tilted in perspective. Over four frames, lift it toward the viewer and just beyond its resting size. Ease back over six frames. Clear all words together before the action peaks. With a shorter vocal, reduce the travel first.
- For a deeper camera move, align the focal point on both sides of a cut. Accelerate into a 10–18% push over four or five frames. Reverse the scale curve and ease back to the new framing over five to eight frames. Use directional blur where velocity peaks, leaving faces and lettering readable. Let most cuts land cleanly.
- Check the shoreline separately from a moving boat. A tracker following a turn can tilt an otherwise steady horizon. In that case, stabilize translation separately, keep a fixed level angle and inspect both ends of the shot. Use a constant safety crop within each take.

## Ocean title

Use a true moving pass with enough open water to read the name. Finish retiming, crop and stabilization before tracking. For an oblique shot, match the water plane's perspective using stable surroundings or a solved camera. For a straight-down pass, match translation, scale and rotation. Avoid tracking drifting foam.

Stack the grade-matched base, perspective-tracked **ROCK THE YACHT** in off-white, then a synchronized copy of the original yacht isolated with a moving mask. Begin with a bold clean face such as Manrope. Leave a beat or two of legibility before the bow reaches the words. Add very gentle water texture only to the lettering. Let foam reduce the title opacity behind the stern when convincing.

Protect fine rails, crew and rigging. Step through entry, widest overlap, sudden motion and exit. Look for sliding letters, halos and flicker. Correct the mask locally. If the drone is hovering over crowded boats or the mask cannot be made clean, use an unobstructed shot or skip the effect.

## EditX effects

Use the user's existing EditX library or an EditX effects folder the user supplies. Look for `assets/editx/air.flac` and `assets/editx/low.flac` in a local installation if present, or `assets/synth/air.flac` and `assets/synth/low.flac` under the installed EditX skill. This public distribution contains no audio. If the effects are absent, keep clean production sound, mark any missing cues and never substitute another library.

For the original EditX files, Air peaks near 0.315 s and Low near 0.024 s. For a sweep into a cut at 4.000 s, place Air at 3.685 s. For an impact at 9.600 s, place Low around 9.576 s. Listen for collisions with percussion. If another effect is needed, audition original or CC0 effects from the installed EditX library only. Use the effect library alone. Keep the music choice within the owner's supplied files.

## Retention test

If asked for variants, compare an action-first opening with a bow cutting through spray. Change the first 1.5 seconds only. Keep the remaining edit, music, speed, duration, caption and cover the same. Compare the retention curve at three seconds and the payoff, average watch time and shares per 1,000 views after comparable periods. If many viewers leave before the reveal, bring it forward. Repeat on another trip before making a default. Never infer performance from sample files alone.
