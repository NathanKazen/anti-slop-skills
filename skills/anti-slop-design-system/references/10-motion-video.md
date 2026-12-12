# 10 · Motion and Video

Explainer and short-form video built from code: vertical 9:16 for Reels, TikTok, and Shorts; horizontal 16:9 for lectures, course openings, and talks. The same two channels apply as everywhere else in this skill: the words on screen pass the copy gate, and the rendered frames pass the visual gate. Live-action editing, text-to-video generation, and 3D scenes are out of scope.

## Contents

1. Frame additions
2. Script and beats
3. Measured motion habits
4. Video slop tells
5. Visual direction in motion
6. Type and safe zones
7. Sound
8. Build stack and runtime contract
9. QA gates
10. Checklist

## 1. Frame Additions

Add these lines to the Stage 1 frame:

```text
FORMAT : 1080x1920 (9:16) | 1920x1080 (16:9); 30 fps; target length <seconds>
SOUND  : silent-first with on-screen text | voice-over by <person> | effects only; music <licensed source | none>
HOOK   : the picture and the question or claim on screen in the first 2 seconds
BEATS  : <n> beats, one idea each; what moves in each beat and why
```

**Silent-first is the default.** Build the cut so it works with the sound off, get it approved, then let a person record the voice-over and retime the beats to the recording. Every beat length lives in one array (`DUR` in the template), so retiming is one edit.

## 2. Script and Beats

1. **One idea per video.** A course opening covers what the first module covers, not the whole course.
2. **Hook from the material.** Take the hook from what the audience worries about or wants, as the source says it (a speaker note such as "no IT background needed" becomes "Audit a web app without an IT background?"). Generic openers (`Did you know`, `In today's world`) fail the copy gate.
3. **Beat table before code.** One row per beat: seconds, on-screen text, what moves, why it moves, and the target feeling (curious, then tense, then relieved).
4. **On-screen text budget.** At most about 12 words on screen at once, plus a source line. Give each new card at least 1 second plus about 0.3 seconds per word (house rule; check with a first-time viewer).
5. **Copy first.** Write every card in `copy.md` and pass `audit_slides.py --doc` and Vale before animating, like any other copy.
6. **Sources stay on screen.** A regulation, statistic, or study named in a beat gets a source line in mono type in the same beat.

## 3. Measured Motion Habits

The `motionmaxxing` project (Apache-2.0) analyzed 53 professional motion moments frame by frame, 4,288 moves in total. Its counts give the defaults this skill uses:

| Habit | Measurement | Runtime default |
|---|---|---|
| Short moves | median move 10 frames (0.33 s at 30 fps) | entries 0.30-0.42 s |
| Arrivals decelerate, exits accelerate | 58% of moves use ease-out | `land` = cubic out; `exit` = cubic in |
| Little overshoot | under 9% of moves | no back or elastic eases by default |
| Nothing grows from zero | logos and words arrive from oversize or from an edge | `crash` = quint out from scale 1.2-2.6 or from x -100 px |
| Transforms over fades | 3,392 transform entrances against 584 fades | opacity ramps only inside a moving entrance |
| Cut while things move | 96% of the 53 moments use hard cuts | exits start 8 frames before the cut and are still moving at it |
| No dead frames | motion in almost every frame | slow camera push and a drifting motif keep every frame alive |
| Short end hold | 0.6-1.4 s on the last frame | final card lands, then holds about 1 s |

Entries start three frames before their beat's cut (pre-roll), so the first frame of every beat already moves.

## 4. Video Slop Tells

Reject these on sight:

1. **Page chrome:** brand labels in corners, `02 / 05` counters, timecodes, progress bars, tracked-caps kickers above headlines.
2. **A slide layout set in motion:** headline parked on the left, card or device mockup on the right, nothing changing between beats but the text.
3. **Headlines typed letter by letter** with a blinking cursor.
4. **Vibe-coded UI cards:** status dots, `Good morning`, zinc grays, small cards floating in empty space.
5. **A new flat background color every beat,** a fade at every transition, or more than 3 dead frames in a row.
6. **Generative-video artifacts:** faces and objects that morph, characters that change between shots, broken physics, glossy clay 3D.
7. **A generic synthetic voice over stock music,** purple-neon gradients, a camera that floats for no reason.
8. **One stock icon per beat** (lock, shield, gear) instead of the subject's own screens, documents, and objects.

## 5. Visual Direction in Motion

Write the direction brief from `08` §2, then translate it per beat:

- **World to recurring object.** Pick one object from the subject's world (the app under review, the form, the ledger, the machine) and keep it on screen across beats. Show abstract ideas happening on that object: a confidentiality rule becomes the ID field masking itself on the app's own form; integrity becomes an edit that is rejected and snaps back.
- **Motif to background.** One motif from `08` §5 at about 1.3-1.6:1 against the background, drifting slowly (10-20 px per second) so no frame is dead.
- **Signature to one motion detail.** One recurring move tied to the world (a highlighter sweep behind the key word, a stamp landing, a ruler line drawing in), used on key words only, at most once per beat.
- **Rhythm by beat type.** Alternate typographic slams, object beats, and evidence beats (a number with its comparator, a document, a chart). Three or more object beats in a row with one layout read as a template.
- **Palette from the tokens.** When the video opens or promotes a deck, reuse the deck's palette and fonts so the two read as one piece.
- **Topic swap check (`08` §10).** If the objects, motif, and signature still fit after swapping the topic, the direction was never applied.

## 6. Type and Safe Zones

| Setting | Vertical 1080x1920 | Horizontal 1920x1080 |
|---|---|---|
| Headline | 96-112 px, Demi or Bold, up to about 18 characters per line | 72-96 px |
| Slam word | 160-200 px | 140-180 px |
| Body | 54 px, balanced wrap (`text-wrap: balance`) | 44 px |
| Source line | 28 px mono | 24 px mono |
| Safe zone for text | x 60-940, y 280-1540: platform captions cover about the bottom 20%, the top bar about 15%, and the action buttons the right 140 px | 5% graphics-safe margin on every side (EBU R 95) |

Check frames at phone size: view the contact sheet at 360 px width and read every card.

## 7. Sound

- **Silent-first.** Deliver the silent cut for approval; record voice-over after. When voice-over is added, keep on-screen text to key words so narration does not read long identical text (redundancy principle, `00`).
- **Effects are optional.** If used, synthesize them (`scripts/video/sfx.py`, NumPy) on landings: a whoosh on entries, a tick on checks, a hit or stamp on slams. Keep them 10-15 dB under any voice.
- **Synthetic voices.** A generic text-to-speech voice is a slop tell. If one is used anyway, check the voice model's license (some community voices only point to a dataset URL) and transcribe the output to check pronunciation of names, numbers, and acronyms.
- **Music** only from a source whose license covers the target platform.
- **Loudness.** Mix voice and music to about -14 LUFS integrated with true peak at or below -1 dBTP, a common target for social platforms that normalize playback.
- **Agents cannot hear.** An agent that checked levels and timing only says so at hand-off: "levels and cue timing checked; not listened to".

## 8. Build Stack and Runtime Contract

| Option | Use when | Cost |
|---|---|---|
| `scripts/video/` runtime + `render_video.mjs` (default) | HTML, CSS, and SVG beats; zero npm packages; parallel headless Chrome; ffmpeg encode | Node 22+, Chrome or Chromium, ffmpeg |
| HyperFrames (Apache-2.0) | team already writes HTML with GSAP timelines | npm install; GSAP under its own no-charge license |
| Remotion | React teams, Studio timeline, audio-heavy edits | npm install; free license covers individuals and small companies, larger companies need a company license |
| Manim | mathematical derivations and graphs | Python plus LaTeX |

All four render through a browser or a vector engine, so the pixels depend on the direction, not the tool. Choose by team skills and license. Paid generative-video APIs stay out of the default path.

The default runtime contract, which `render_video.mjs` relies on:

| Page export | Meaning |
|---|---|
| `window.DURATION` | total length in seconds |
| `window.seek(t)` | sets every animated property from `t` alone (stateless), so frames can render in any order and in parallel |
| `window.CUES` | sound cues `{t, type, gain}` for `sfx.py` |
| `window.textBoxes(t)` | glyph boxes of text that has landed and is not leaving, for the safe-zone check |
| `window.SAFE` (optional) | safe zone override `{x0, x1, y0, y1}` |

`runtime.js` provides `A(element, spec)` for one animated item (entry start, cut, start pose, ease, exit pose, sound cue, highlighter time), `lines()` for stacked headlines, `cue()` and `kick()` for sound and impact shake, and `mk()` for the highlighter signature. `template.html` shows a three-beat example built on it.

## 9. QA Gates

1. **Stills before the full render.** `node render_video.mjs page.html --stills 1.5,6,12` writes chosen frames; open each and fix layout before rendering every frame.
2. **Full render.** `node render_video.mjs page.html --out video.mp4` reports safe-zone violations of landed text; 0 is required.
3. **`audit_video.py video.mp4 --sheet sheet.png`** checks the file with ffmpeg alone: H.264 in `yuv420p` with TV range, standard size and frame rate, the longest run of identical frames (3 at most, end hold excluded), the end hold (0.6-1.4 s), the median shot length, and loudness and true peak when there is audio.
4. **Contact sheet.** Open `sheet.png` (one frame every 2 seconds) and look for template rhythm, empty frames, and text that is too small at phone size.
5. **Skeptic pass for video.** What lands in the first 3 seconds with the sound off, and does it match `GOAL`? Does every beat survive the mute test? Does the direction survive the topic swap? Does any slop tell from §4 appear?

## 10. Checklist

- [ ] Frame has FORMAT, SOUND, HOOK, BEATS; copy passed the gates before animation started
- [ ] Hook in the first 2 seconds, taken from the material
- [ ] One recurring object from the subject's world; one signature move; one motif
- [ ] Entries decelerate, exits accelerate, cuts land on motion, no fades between beats
- [ ] No page chrome, typed headlines, or one-icon-per-beat
- [ ] Text inside the safe zone, readable at 360 px width, sources on screen
- [ ] `audit_video.py` passes; safe-zone report shows 0
- [ ] Silent cut delivered first; sound checks disclosed honestly

## Sources

- Berger, J., & Milkman, K. L. (2012). What makes online content viral? *Journal of Marketing Research, 49*(2), 192-205. https://doi.org/10.1509/jmr.10.0353
- Ling, C., Blackburn, J., De Cristofaro, E., & Stringhini, G. (2022). Slapping cats, bopping heads, and Oreo shakes: Understanding indicators of virality in TikTok short videos. *WebSci '22*. https://doi.org/10.1145/3501247.3531551
- Mayer, R. E. (2021). *Multimedia learning* (3rd ed.). Cambridge University Press.
- EBU R 95. Safe areas for 16:9 television production. European Broadcasting Union.
- `motionmaxxing` (Apache-2.0): https://github.com/Tejashmakwana/motionmaxxing
