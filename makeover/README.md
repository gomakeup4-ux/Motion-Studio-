# Makeovers by Ligia: 24 s Reel with doodle transitions

This is the standard 24 s makeover Reel. The sections, timings, text, fonts and export settings are unchanged. The doodle transitions from the reference Reel are layered on top.

## Timeline

| Time | Shot (unchanged) | Text (unchanged: white Poppins, subtle shadow, below the chin) | Added transitions |
|---|---|---|---|
| 0:00–0:02 | FINISHED close-up | "Still You, Just Polished" (Bold), static from frame 0 | 3 small gold sparkles pop beside her face |
| 0:02–0:04.5 | Hard cut to BEFORE, 1.55x punch-in | "Vs. Heavy + Cakey", race style | BEFORE shown in **black & white** |
| 0:04.5 | Cut to grid 1 | none | Colour snaps back, with finger-tap ripples |
| 0:04.5–0:20 | Three 2x2 grids (brow, eyes, lash, blush, lip) | none | A doodle sticker pops where the cells meet at each grid start (brush, sparkle, lips) |
| 0:10, 0:15, 0:20 | Grid → grid → reveal cuts | none | Colour-panel **wipe** (blush, gold, rose), 0.3 s |
| 0:20–0:24 | Final reveal | "Makeovers By Ligia" (Bold) / "Link In Bio" (Medium), race style, gold underline | The 12 montage moments **orbit her head** and fly away. **Doodles scatter** down both side edges, away from her face and the text |

You can turn each added transition off in the config with `"transitions": {"before_bw": false, "wipes": false, …}`. Turning them all off gives you the original template look.

## Render

```
python3 makeover/render.py path/to/config.json
```

Put the clips and the music next to `config.json`. The output is `Makeovers_by_Ligia_reel_<look>_24s.mp4`: H.264 CRF 14, yuv420p, bt709, 30 fps, with AAC-LC 48 kHz stereo audio (default track) faded out over the last second and peaking at about −1 dB.

```json
{
  "look": "soft-glam",
  "music": "track.m4a",
  "finished": {"file": "final.mp4", "in": 3.2},
  "before":   {"file": "before.mp4", "in": 1.0},
  "grids": [
    [{"file":"brow.mp4","in":2}, {"file":"brow.mp4","in":9}, {"file":"eyes.mp4","in":1}, {"file":"eyes.mp4","in":8}],
    [{"file":"eyes.mp4","in":15}, {"file":"lash.mp4","in":0}, {"file":"lash.mp4","in":6}, {"file":"blush.mp4","in":2}],
    [{"file":"blush.mp4","in":7}, {"file":"lip.mp4","in":0}, {"file":"lip.mp4","in":5}, {"file":"lip.mp4","in":10}]
  ],
  "reveal": {"file": "final.mp4", "in": 12.0},
  "caption_y": {"open": 0.62, "before": 0.62, "end": 0.62},
  "face": {"before": [0.5, 0.38]},
  "finished_zoom": 1.0
}
```

- `in` is the clip time, in seconds, where each shot starts.
- `caption_y` places each caption just below her chin, as a fraction of the frame height.
- `face.before` is where the punch-in centres.
- `finished_zoom` defaults to 1.0. Set it to about 1.15 if the opener is a wide shot.
- `grid_stickers` and `scatter_doodles` change which doodles are used. Pick from the list in `../doodles.js`.
