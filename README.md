# Codex Skin Customizer Skill

A Codex skill for safely customizing the ChatGPT desktop Codex UI skin.

It supports preset and custom visual styles, requires a preview before any resource modification, and preserves a rollback path when patching the desktop app resource package.

## What It Does

- Offers preset styles such as matcha notebook, sakura paper, ocean glass, graphite pro, and midnight terminal.
- Accepts custom theme specs through JSON.
- Generates an SVG preview that must be confirmed before patching.
- Backs up `app.asar` before modifying resources.
- Creates a restore script for rollback.
- Rebuilds the package while preserving native `.node` module unpacking.
- Warns about the expected macOS code-signing seal failure after editing app resources.

## Install

Copy this folder into your Codex skills directory:

```bash
mkdir -p ~/.codex/skills
cp -R codex-skin-customizer-skill ~/.codex/skills/codex-skin-customizer
```

Then invoke it in Codex:

```text
Use $codex-skin-customizer to customize Codex with a preview-confirmed theme.
```

## Files

- `SKILL.md` - Main workflow instructions.
- `references/presets.md` - Built-in theme presets and custom spec format.
- `scripts/render_preview.py` - Generates SVG preview images.
- `scripts/customize_asar.py` - Applies confirmed CSS to `app.asar` with backup and validation.
- `agents/openai.yaml` - UI metadata for Codex.

## Safety Note

Editing `/Applications/ChatGPT.app/Contents/Resources/app.asar` modifies a sealed app resource. On macOS, `codesign --verify --deep --strict /Applications/ChatGPT.app` is expected to report a sealed-resource error after customization.

Always preview first, confirm explicitly, and keep the generated restore script.

## License

MIT
