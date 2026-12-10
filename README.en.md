[简体中文](README.md) | **English** | [日本語](README.ja.md)

# EyeTrace — Tracing-Layer Plugin for ZBrush

Lets you work in ZBrush the way you would in Photoshop: "put the old draft underneath, lower its opacity, and trace on a new layer". Designed for drawing figure eye waterslide decals:

- The old draft is shown directly on the model surface and **rotates with the model**, so you can trace from any angle;
- The draft's strength can be changed at any time without affecting the lines you've traced;
- When you're done, clear the draft in one click and keep only the new lines;
- Works with separate eye meshes and with eyes that are part of the face (limit the area with a mask).

Tested on **ZBrush 2022.0.5** and **ZBrush 2025.0.1** (Windows).

The English UI build is [`dist/en/EyeTrace.txt`](dist/en/EyeTrace.txt) (menu: ZPlugin > EyeTrace); the Japanese UI build (added in v1.2.0) is [`dist/ja/EyeTrace.txt`](dist/ja/EyeTrace.txt) (menu: Zプラグイン > 目のトレース). It uses the same code as the Chinese build. Starting a trace was checked in ZBrush 2022.0.5; starting a trace, changing draft visibility and finishing with the new strokes preserved were tested in ZBrush 2025.0.1.

> If you find it useful, please give it a ⭐ Star!

## Installation

1. Download `EyeTrace_v1.2.0.zip` from [Releases](../../releases/latest) and unzip it (or download [`dist/en/EyeTrace.txt`](dist/en/EyeTrace.txt) directly; the Chinese UI build is [`dist/EyeTrace.txt`](dist/EyeTrace.txt), the Japanese one [`dist/ja/EyeTrace.txt`](dist/ja/EyeTrace.txt) — install only one of them).
2. Choose the `English`, `Chinese` or `Japanese` folder and merge its `ZStartup` into the ZBrush installation folder. For a manual install the target path is:
   ```
   <ZBrush install folder>\ZStartup\Macros\EyeTrace\EyeTrace.txt
   ```
3. Restart ZBrush. The English menu is **ZPlugin → EyeTrace** (ZBrush compiles it automatically at start-up; nothing else to do).

Uninstall: delete the `ZStartup\Macros\EyeTrace` folder.

## Usage

| Button | What it does |
|---|---|
| Draft Visibility (slider) | How much of the old draft stays, in percent: 0 = invisible, 100 = unchanged |
| Ink Strength (slider) | The Rgb Intensity you want to trace with, default 100 |
| Reset Brush | Restores the tracing state in one click: colour mode, Rgb Intensity = Ink Strength, black, `ETInk` keeps recording |
| Start Tracing | Uses the current main colour as the clean base, fades the old draft, and creates the tracing layer `ETInk` |
| Apply Visibility | Re-sets the draft strength from the slider (traced lines are not affected) |
| Restore Draft | Puts the old draft back on the model exactly as it was (the tracing layer is kept) |
| Finish Tracing | Fills the draft area back with the clean base colour, leaving only the traced lines; optionally deletes the backup |
| Help | Shows a short guide |

### Full workflow

1. **Prepare**: select the SubTool with the old draft and press **T** for Edit mode.
   If the eyes are part of the face, first mask everything except the eyes (the plugin only processes **unmasked** areas); a separate eye mesh needs no mask.
2. **Set the clean base colour**: top menu **Color** → set **R, G, B** all to **255** (pure white). If the eye base is skin colour, set skin colour instead.
3. **Start tracing**: open **ZPlugin → EyeTrace**, keep "Draft Visibility" at 30 (or adjust as you like), and click **Start Tracing**.
   - The confirm box shows the base colour it read. **Make sure it is 255, 255, 255, then click "Continue"** (if it is 0, 0, 0, click "Cancel" and go back to step 2).
   - If the brush's Rgb Intensity does not match "Ink Strength", a box asks whether to "Set to 100" or "Keep".
   - Afterwards the draft is faded and the brush switches automatically to black colour mode.
4. **Trace**: draw directly on the model; rotate freely and trace from any angle. Lines go on the `ETInk` layer; don't click other layers. If the brush looks faint or doesn't paint, click **Reset Brush**.
5. **Adjust strength (optional)**: drag "Draft Visibility" and click **Apply Visibility**. Traced lines are not affected, which helps you check for missed spots.
6. **Finish**: click **Finish Tracing**. The draft is cleared to the base colour and only your lines remain. In the box choose **Delete Backup** (you no longer need the draft) or **Keep Backup** (you can still click **Restore Draft** later).
7. **Before next use**: after finishing, the main colour is still black — remember to set the base colour back to white as in step 2.

## Rgb Intensity notes

- When you click "Start Tracing" or "Apply Visibility" and the brush's Rgb Intensity differs from the "Ink Strength" slider, a reminder appears with **[Set to 100] / [Keep 50]** buttons. You decide; the plugin never forces the change.
- With Rgb Intensity below 100, lines look faint and the colour mixes with the draft underneath.
- If you deliberately want low-intensity lines, click "Keep" and set the "Ink Strength" slider to the same value; it won't ask again.
- Zadd changes the model's shape when on, so the plugin always turns it off.
- If the brush looks faint, the colour is wrong or nothing gets painted, click **Reset Brush**.

## Notes

- While tracing, the `ETInk` layer must be selected and recording (REC); the plugin restores this after each action. If you clicked another layer by hand, click `ETInk` again.
- After starting tracing, don't change the mesh topology (DynaMesh / ZRemesher / adding or deleting faces), or the layer and backup become invalid.
- "Start Tracing" makes a hidden backup copy of the SubTool (name ending in `ETDraft`) for adjusting strength and restoring the draft; high-poly models may take seconds to tens of seconds to copy and project.
- Colour is stored on vertices, so the denser the eye area, the crisper the lines.
- The `ETInk` layer remains after finishing; you can merge it with Tool › Layers › Bake All.
- After editing the plugin file you must **restart ZBrush** ("Reload All Macros" does not refresh the ZPlugin palette).

## How it works

- The old draft stays in the base colour; "Start / Apply Visibility" runs "Fill Object" with the clean colour at `(100 - visibility)%` intensity to fade it.
- Lines are drawn on a separate layer. Paint colour in a ZBrush layer is absolute, so however the draft underneath changes, the traced lines' colour is unaffected (tested: with the draft turned off, crossing points are still (5,5,5) black).
- When adjusting visibility, the draft is first projected back from the hidden backup with ProjectAll (other SubTools temporarily hidden, PA Blur temporarily 0), then faded again.
- "Fill Object / ProjectAll" do not write to the base while a layer is recording, so the plugin temporarily stops `ETInk` recording and hides it before touching the base, then restores it. Both respect the mask.

## Building from source

The source [`EyeTrace.src.txt`](EyeTrace.src.txt) is UTF-8, with Chinese strings in `CN("...")`. ZBrush's ZScript compiler drops non-ASCII characters, so [`build.py`](build.py) converts the Chinese into runtime `StrFromAsc` byte concatenation and produces a pure-ASCII `dist/EyeTrace.txt`:

```
python build.py                                    # release build (Chinese UI)
python build.py --lang en                          # English UI build -> dist/en/EyeTrace.txt, strings in strings_en.py
python build.py --lang ja                          # Japanese UI build -> dist/ja/EyeTrace.txt, strings in strings_ja.py
python build.py <log path> <routine bound to button>  # debug build: writes a log, the macro button calls the given routine directly
```

ZScript pitfalls hit during development (ZBrush 2025.0.1):

- Nesting "function result plus further arithmetic" inside an argument (e.g. `[StrExtract,s,a,[StrLength,s]-1]`) silently aborts; store it in a variable first.
- Avoid underscores in numeric variable names.
- Layer item `IModGet`: 1 = recording, 2 = shown but not recording, 0 = hidden; `IClick` at `(W-24, H/2)` toggles REC, at `(W-5, H/2)` toggles visibility.

## License

[AGPL-3.0](LICENSE)
