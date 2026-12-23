# Choosing shots from a batch

## Review the entire delivery

Use only the project files the user supplied. If available, put footage, owner music, examples and outputs in separate working locations. Keep the originals unchanged. When files are already organized, work in place.

Run the optional helper from the skill root. Store its output outside the source folder and the public repository.

```bash
python3 scripts/inventory.py "/path/to/footage" > "/path/to/project/inventory.json"
```

The scan reads nested folders of common video formats, skips symbolic links and records relative paths, identifiers, picture durations, encoded dimensions, orientation, average frame rates, audio presence and exact duplicates. Exit code 1 means the JSON includes problems. Read the errors, recover what you can and account for the rest. Exit code 2 means the command could not start the scan.

Compare the list with the delivery, including unsupported formats and separately attached files. For sources outside the scan, keep a separate manual review log with distinct IDs and include it in the final coverage count. Run the CSV checker on scanned IDs only. The same sorted paths give the same IDs. Preserve the inventory for the life of the cut because adding files can change the numbering. When revising an inventory, match files by path and content before reusing a decision.

The inventory does not review creative content. Watch and listen to each unique source in full, dividing long clips into logged time ranges. Mark the strongest moments and inspect their neighboring frames. Revisit short or fast events at a higher sampling rate. Review exact copies once. Compare alternate encodes and camera angles separately. Keep clean handles around the chosen interval for revisions.

## Pick a winner for each role

Describe the story in one sentence using something actually visible. For example, a guest spots a cake before their friends start cheering. Choose a handful of distinct moments that make that story understandable on mute.

| Role | Favor | Cut or demote |
| --- | --- | --- |
| Opening | Motion or an expression that raises a question immediately | A long approach before the action |
| Setup | A cue that explains who or where we are | A second establishing shot with no new information |
| Detail | A specific hand movement, object or sound that leads to the next angle | Attractive but unrelated inserts |
| Payoff | A complete, readable action in a vertical crop | A take that stops before impact or hides the key subject |
| Reaction | A genuine response from the same people | A reaction staged as a response to a different event |
| Drone pass | Open water, a clear bow path and a trackable camera move | A stationary group of boats for a moving title effect |
| Ending | A clean final gesture, a loop or one invitation | Dead frames and competing messages |

Check action direction, light, wardrobe, weather and guest identity across cuts. A sharp wide that loses the subject in a vertical crop may lose to a tighter handheld take. Prefer the take that tells the story over a technically cleaner repeat. A real laugh or splash can break a tie. Do not mix different trips in a way that fabricates a sequence.

## Record the choices

Use elapsed seconds from the first displayed picture. Start is inclusive and end is exclusive. For variable-rate footage, read actual timestamps rather than dividing frame numbers by an average rate. In the user-facing list, include the filename as well as its ID. Explain close calls with observable facts.

For a large batch, use a CSV with one decision per source and another row for each additional selected interval from the same source. A short table is enough for a few clips. Here is a fictional example from a birthday outing.

| Source | Decision | Source seconds | Reel seconds | Why |
| --- | --- | --- | --- | --- |
| C0001 · deck.mov | Use | 3.20–4.40 | 0.00–1.20 | The guest turns as a friend steps into frame. |
| C0002 · cake-wide.mp4 | Alternate | 0.80–2.20 | — | The table shows the setting but a shoulder obscures the candles. |
| C0003 · cake-close.mov | Use | 4.10–5.50 | 1.20–2.60 | Both hands and the candles stay inside the crop. |
| C0004 · deck-copy.mov | Duplicate | — | — | Exact copy of C0001. |
| C0005 · skyline.mp4 | Skip | — | — | Breaks the eye line between the cake and the smile. |
| C0001 · deck.mov | Use | 6.50–8.50 | 2.60–4.60 | The same guest smiles and the cheer finishes cleanly. |

The corresponding CSV can include extra columns such as filename, speed and audio cue. Quote fields containing commas. When including the filename column, use the exact relative path from the inventory.

```csv
source_id,decision,source_in_s,source_out_s,reel_in_s,reel_out_s,role,reason,filename
C0001,use,3.20,4.40,0.00,1.20,hook,Guest turns,deck.mov
C0002,alternate,0.80,2.20,,,reveal,Shoulder hides candles,cake-wide.mp4
C0003,use,4.10,5.50,1.20,2.60,reveal,Hands and candles both visible,cake-close.mov
C0004,duplicate,,,,,,Identical to C0001,deck-copy.mov
C0005,skip,,,,,,Breaks eye line,skyline.mp4
C0001,use,6.50,8.50,2.60,4.60,reaction,Smile and complete cheer,deck.mov
```

Use `unreadable` with a reason when inspection fails. Mark exact repeats as `duplicate` and reference the first ID. Keep source ranges for uses and alternates. Only selected shots need reel times. Save a fresh list for each variant, with the final placements after retiming.

```bash
python3 scripts/check_selects.py "/path/to/project/inventory.json" "/path/to/project/selects.csv"
```

For selects before sequencing, keep both reel columns blank and pass `--selects-only`. The default mode checks coverage, IDs, duplicate decisions, time ranges, known source limits and the last picture out. It allows transitions, repeated source intervals and speed changes. Check any unknown lengths by hand. Verify the cut by watching it. The list cannot establish editorial quality, track licensing, timeline continuity or final audio length.
