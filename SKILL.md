---
name: codex-skin-customizer
description: Use when customizing Codex or ChatGPT desktop Codex skins, themes, colors, UI resources, app.asar packages, or visual styles, including preset themes and user-defined styles.
---

# Codex Skin Customizer

Customize the Codex desktop UI resource package safely. The core rule is: preview first, user confirmation second, resource modification last.

## Required Flow

1. Resolve the style request.
   - If the user gives no concrete direction, offer presets from `references/presets.md`.
   - If the user gives a custom direction, convert it into a theme spec: background, sidebar, surface, text, muted text, accent, border, and optional texture.

2. Generate a preview image before touching Codex resources.
   - Use `scripts/render_preview.py`.
   - Save the preview in the current task `outputs/` directory when available.
   - Show the preview to the user with an absolute Markdown image path.
   - Ask for explicit confirmation or requested changes.

3. Stop until the user confirms.
   - Do not back up, unpack, patch, repack, or replace `app.asar` before confirmation.
   - If the user asks for changes, regenerate the preview and ask again.

4. After confirmation, prepare the resource edit.
   - Default installed package: `/Applications/ChatGPT.app/Contents/Resources/app.asar`.
   - Confirm the file exists and is readable.
   - Locate the main CSS file, usually `webview/assets/app-CnsXMFE2.css`; if the hash changes, list CSS files under `webview/assets/` and choose the app-wide CSS with theme variables.

5. Back up before changing anything.
   - Create a timestamped sibling backup like `app.asar.backup-before-skin-YYYYMMDD-HHMMSS`.
   - Verify the backup hash matches the original hash.
   - Create a restore script in the task `outputs/` directory that copies the backup over `app.asar`.

6. Patch by appending CSS overrides.
   - Prefer variable overrides for `.electron-light` and `.electron-dark`.
   - Add only small targeted selectors for surfaces such as `.main-surface`, `.app-shell-left-panel`, and `.composer-surface-chrome`.
   - Keep the theme marker comment unique, for example `Codex local theme: <theme-name>`.

7. Repack while preserving unpacked native-module paths.
   - Use `scripts/customize_asar.py` when possible.
   - Preserve native-module unpack semantics. Native `.node` binaries for `node-pty`, `better-sqlite3`, `objc-js`, `node-hid`, and `serialport` must remain unpacked.

8. Verify before reporting success.
   - New `app.asar` is listable.
   - The patched CSS contains the theme marker.
   - Native `.node` files that were effectively unpacked in the original package are still effectively unpacked in the rebuilt package.
   - The backup package does not contain the theme marker.
   - Run `codesign --verify --deep --strict /Applications/ChatGPT.app` and report the expected sealed-resource failure if present.

9. Tell the user how to load or revert.
   - They must fully quit and restart ChatGPT/Codex to load the new skin.
   - Resource edits invalidate macOS code-signing seal checks; this is expected for this kind of modification.
   - Link only the restore script from `outputs/` in the final response.

## Script Usage

Generate preset preview:

```bash
python3 scripts/render_preview.py --preset matcha-notebook --out /absolute/path/outputs/codex-matcha-preview.svg
```

Generate custom preview:

```bash
python3 scripts/render_preview.py --spec /absolute/path/work/theme-spec.json --out /absolute/path/outputs/codex-custom-preview.svg
```

Apply confirmed CSS:

```bash
python3 scripts/customize_asar.py \
  --css /absolute/path/work/confirmed-theme.css \
  --theme-name matcha-notebook \
  --outputs-dir /absolute/path/outputs \
  --confirmed-preview
```

Run with `--dry-run` first when inspecting a new Codex version.

## Common Mistakes

- Modifying `app.asar` before preview confirmation.
- Forgetting the timestamped backup or restore script.
- Repacking without native-module unpack rules.
- Treating `codesign` failure as unexpected after editing a sealed app bundle.
- Using broad CSS selectors that make terminal/code text unreadable.
