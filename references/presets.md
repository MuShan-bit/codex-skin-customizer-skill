# Preset Themes

Use these as starting points. The user may choose one, combine them, or describe a custom style.

| Preset | Feel | Palette |
| --- | --- | --- |
| `matcha-notebook` | Fresh paper, matcha green sidebar, faint ruled-note texture | paper `#fbfff6`, sidebar `#eef8e8`, ink `#243323`, accent `#58783f` |
| `sakura-paper` | Soft pink paper, warm reading surface, gentle cherry accent | paper `#fff8f8`, sidebar `#fdecef`, ink `#392c30`, accent `#c66b7d` |
| `ocean-glass` | Clear blue-green panels, airy glassy surfaces | paper `#f4fbfb`, sidebar `#e5f5f3`, ink `#203438`, accent `#3d8f92` |
| `graphite-pro` | Calm monochrome professional workspace | paper `#f7f7f4`, sidebar `#ecece7`, ink `#252722`, accent `#636a57` |
| `midnight-terminal` | Dark moss terminal, low-glare technical workspace | paper `#111a12`, sidebar `#0d150e`, ink `#e8f4df`, accent `#8fb661` |

Theme spec JSON accepted by `render_preview.py`:

```json
{
  "name": "custom",
  "label": "Custom Theme",
  "paper": "#fbfff6",
  "paper_soft": "#f4faee",
  "sidebar": "#eef8e8",
  "surface": "#fffffb",
  "ink": "#243323",
  "muted": "#65745c",
  "accent": "#58783f",
  "border": "#7da064",
  "texture": "ruled"
}
```

Supported `texture` values: `none`, `ruled`, `grid`, `dots`.
