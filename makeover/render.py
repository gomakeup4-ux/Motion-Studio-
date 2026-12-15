#!/usr/bin/env python3
"""Makeovers by Ligia: 24 s makeover Reel with the doodle transitions layered on top.

Usage:  python3 makeover/render.py config.json [-o out.mp4]

Base video (ffmpeg): fixed template sections and hard cuts, BEFORE punch-in (and B&W if on), 2x2 grids.
Overlay (headless Chromium, makeover/overlay.html): captions, doodles, colour wipes, card orbit.
Both are composited and encoded H.264 CRF 14, yuv420p, bt709, AAC-LC 48 kHz stereo.
"""
import argparse, base64, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FPS, W, H, DUR = 30, 1080, 1920, 24.0
SECTIONS = {"open": (0, 2), "before": (2, 4.5), "grids": [(4.5, 10), (10, 15), (15, 20)], "reveal": (20, 24)}

DEFAULTS = {
    "look": "look",
    "text": {"open": "Still You, Just Polished", "before": "Vs. Heavy + Cakey",
             "end_main": "Makeovers By Ligia", "end_sub": "Link In Bio"},
    "caption_y": {"open": 0.62, "before": 0.62, "end": 0.62},  # fraction of height, just below her chin
    "face": {"before": [0.5, 0.38]},                            # punch-in centre on the BEFORE shot
    "finished_zoom": 1.0,                                       # ~1.15 if the opener clip is wide
    "orbit_y": 0.14,
    "grid_stickers": ["brush", "sparkle", "lips"],
    "transitions": {"before_bw": True, "open_sparkles": True, "tap_ripples": True, "grid_stickers": True,
                    "wipes": True, "reveal_orbit": True, "reveal_scatter": True},
    "music": None,
}


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"command failed: {' '.join(map(str, cmd[:6]))} …\n{r.stderr[-2000:]}")
    return r


def merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = merge(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return out


def fill_9x16(w, h, zoom=1.0):
    """scale+crop a source to w x h without stretching; zoom > 1 crops tighter."""
    return (f"scale={w}*{zoom}:{h}*{zoom}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h},setsar=1")


def build_base(cfg, base_dir, out):
    inputs, chains, labels = [], [], []

    def add_input(clip, dur):
        inputs.extend(["-ss", str(clip.get("in", 0)), "-t", str(dur + 1), "-i", str(base_dir / clip["file"])])
        return len(inputs) // 6 - 1

    def hold(dur):  # hold the last frame if a clip runs a few frames short, then cut exactly
        return f"fps={FPS},tpad=stop_mode=clone:stop_duration={dur},trim=duration={dur},setpts=PTS-STARTPTS"

    # 0:00–0:02 finished close-up
    d = 2.0; i = add_input(cfg["finished"], d)
    chains.append(f"[{i}:v]{fill_9x16(W, H, cfg['finished_zoom'])},{hold(d)}[s0]"); labels.append("[s0]")

    # 0:02–0:04.5 BEFORE: one slow large punch-in to ~1.55x and back over 1.3 s, then hold
    d = 2.5; i = add_input(cfg["before"], d)
    fx, fy = cfg["face"]["before"]
    z = "(1+0.55*sin(PI*min(t\\,1.3)/1.3))"
    bw = ",hue=s=0" if cfg["transitions"].get("before_bw", True) else ""
    chains.append(
        f"[{i}:v]{fill_9x16(W, H)},{hold(d)},"
        f"scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame,"
        f"crop={W}:{H}:x='(iw-{W})*{fx}':y='(ih-{H})*{fy}',setsar=1{bw}[s1]")
    labels.append("[s1]")

    # three 2x2 grids, 540x960 cells
    for g, ((a, b), cells) in enumerate(zip(SECTIONS["grids"], cfg["grids"])):
        d = b - a; cl = []
        for c, cell in enumerate(cells):
            i = add_input(cell, d)
            chains.append(f"[{i}:v]{fill_9x16(540, 960)},{hold(d)}[g{g}c{c}]"); cl.append(f"[g{g}c{c}]")
        chains.append(f"{''.join(cl)}xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0,setsar=1[s{2+g}]")
        labels.append(f"[s{2+g}]")

    # 0:20–0:24 reveal
    d = 4.0; i = add_input(cfg["reveal"], d)
    chains.append(f"[{i}:v]{fill_9x16(W, H)},{hold(d)}[s5]"); labels.append("[s5]")

    chains.append(f"{''.join(labels)}concat=n={len(labels)}:v=1:a=0,format=yuv420p[v]")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chains), "-map", "[v]",
         "-r", str(FPS), "-c:v", "libx264", "-crf", "8", "-preset", "fast", "-t", str(DUR), str(out)])


def grab_thumbs(cfg, base_dir, tmp):
    """one still from each montage cell, used for the card orbit on the reveal."""
    out = []
    for g, cells in enumerate(cfg["grids"]):
        for c, cell in enumerate(cells):
            p = tmp / f"thumb_{g}{c}.jpg"
            run(["ffmpeg", "-v", "error", "-y", "-ss", str(cell.get("in", 0) + 1.0), "-i", str(base_dir / cell["file"]),
                 "-frames:v", "1", "-vf", "scale=240:-2", "-q:v", "3", str(p)])
            out.append("data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode())
    return out


def render_overlay(cfg, thumbs, frames_dir):
    js = r"""
    const { chromium } = require('playwright');
    const fs = require('fs');
    (async () => {
      const [page_url, cfg_path, out_dir, fonts_css, doodles] = process.argv.slice(2);
      const cfg = JSON.parse(fs.readFileSync(cfg_path, 'utf8'));
      const b = await chromium.launch();
      const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
      const errs = []; p.on('pageerror', e => errs.push(e.message));
      await p.goto(page_url);
      await p.addStyleTag({ path: fonts_css });
      await p.addScriptTag({ path: doodles });
      await p.evaluate(c => setup(c), cfg);
      const n = Math.round(cfg.fps * cfg.dur);
      for (let i = 0; i < n; i++) {
        const url = await p.evaluate(t => { renderAt(t); return document.getElementById('c').toDataURL('image/png'); }, i / cfg.fps);
        fs.writeFileSync(`${out_dir}/${String(i).padStart(4, '0')}.png`, Buffer.from(url.split(',')[1], 'base64'));
      }
      if (errs.length) { console.error(errs.join('\n')); process.exit(1); }
      await b.close();
    })();
    """
    tmp = frames_dir.parent
    (tmp / "overlay.js").write_text(js)
    fonts = "".join(
        f"@font-face{{font-family:Poppins;font-weight:{wt};src:url(data:font/ttf;base64,"
        f"{base64.b64encode((HERE / 'fonts' / f'Poppins-{name}.ttf').read_bytes()).decode()})}}"
        for name, wt in (("Bold", 700), ("Medium", 500)))
    (tmp / "fonts.css").write_text(fonts)
    page_cfg = dict(cfg, thumbs=thumbs, fps=FPS, dur=DUR)
    (tmp / "overlay_cfg.json").write_text(json.dumps(page_cfg))
    run(["node", str(tmp / "overlay.js"), (HERE / "overlay.html").as_uri(), str(tmp / "overlay_cfg.json"),
         str(frames_dir), str(tmp / "fonts.css"), str(ROOT / "doodles.js")], timeout=1800)


def music_args(cfg, base_dir):
    """Ligia's track from 0:00, cut at 24 s, 1 s fade out, peak about -1 dB. Silent track if none given."""
    if not cfg.get("music"):
        print("note: no music in config, so the Reel gets a silent audio track")
        return ["-f", "lavfi", "-t", str(DUR), "-i", "anullsrc=r=48000:cl=stereo"], "anull"
    path = str(base_dir / cfg["music"])
    chain = f"atrim=0:{DUR},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=out:st={DUR-1}:d=1"
    r = run(["ffmpeg", "-hide_banner", "-i", path, "-af", chain + ",volumedetect", "-f", "null", "-"])
    peak = float(re.search(r"max_volume: (-?[\d.]+) dB", r.stderr).group(1))
    return ["-i", path], f"{chain},volume={-1.0 - peak:.2f}dB"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("-o", "--out")
    ap.add_argument("--keep", action="store_true", help="keep the temp folder (base video and overlay frames)")
    a = ap.parse_args()
    cfg_path = Path(a.config).resolve()
    cfg = merge(DEFAULTS, json.loads(cfg_path.read_text()))
    base_dir = cfg_path.parent
    assert len(cfg["grids"]) == 3 and all(len(g) == 4 for g in cfg["grids"]), "need 3 grids of 4 cells"
    out = Path(a.out or base_dir / f"Makeovers_by_Ligia_reel_{cfg['look']}_24s.mp4").resolve()

    tmp = Path(tempfile.mkdtemp(prefix="ligia_reel_"))
    frames = tmp / "ov"; frames.mkdir()
    print("1/3 cutting base video…"); build_base(cfg, base_dir, tmp / "base.mp4")
    print("2/3 drawing transitions overlay…"); render_overlay(cfg, grab_thumbs(cfg, base_dir, tmp), frames)
    print("3/3 compositing and encoding…")
    ain, achain = music_args(cfg, base_dir)
    run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "base.mp4"),
         "-framerate", str(FPS), "-i", str(frames / "%04d.png"), *ain,
         "-filter_complex", f"[0:v][1:v]overlay=format=auto,format=yuv420p[v];[2:a]{achain}[a]",
         "-map", "[v]", "-map", "[a]", "-t", str(DUR), "-r", str(FPS),
         "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p",
         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
         "-c:a", "aac", "-profile:a", "aac_low", "-b:a", "256k", "-ar", "48000", "-ac", "2",
         "-disposition:a:0", "default", "-movflags", "+faststart", str(out)])
    if a.keep: print("temp files:", tmp)
    else: shutil.rmtree(tmp)
    print("done:", out)


if __name__ == "__main__":
    main()
