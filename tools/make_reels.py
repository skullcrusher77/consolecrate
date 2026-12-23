"""Build ConsoleCrate reels from stock clips + a music track.

Usage: python3 tools/make_reels.py spec.json
spec.json = {"clips_dir": "/path/to/clips", "music_dir": "/path/to/music", "out_dir": "r",
  "reels": [{"n": 48, "song": "file.mp3",
             "shots": [["clip.mp4", start_sec, dur_sec, "BIG TEXT", "small text or null", "#ffffff", "#ff2e9a"], ...]}]}
Rules: on-screen text in plain ASCII + ₹ only (emoji render as boxes). 5-7 shots, 9-12 s total.
Last shot = price/CTA ("FROM ₹899", 'DM "PS5"'). No years/version numbers; "GTA VI" is fine.
Every output is checked: it must have audio louder than -40 dB mean, else the script fails.
"""
import subprocess, sys, json, os, numpy as np

def fc(name): return subprocess.run(['fc-match', '-f', '%{file}', name], capture_output=True, text=True).stdout
ANTON, BLK = fc('Anton'), fc('Inter Display:style=Black')
def esc(t): return t.replace('\\', '\\\\').replace(':', '\\:').replace("'", "\u2019").replace('%', '\\%')

def seg(out, path, ss, dur, big, small=None, col='white', scol='#ff2e9a'):
    a = "if(lt(t,0.12),t/0.12,1)"
    vf = (f"scale=-2:2112,crop=1188:2112:(iw-1188)/2+40*t:0,fps=30,scale='1080+80*t/{dur}':-2:eval=frame,crop=1080:1920,"
          "eq=contrast=1.12:saturation=1.3,vignette=PI/5,"
          f"drawtext=fontfile={ANTON}:text='{esc(big)}':fontsize=132:fontcolor={col}:alpha='{a}':x=(w-text_w)/2:y=h*0.40:"
          "borderw=6:bordercolor=black@0.55:shadowx=0:shadowy=8:shadowcolor=black@0.5")
    if small:
        vf += (f",drawtext=fontfile={BLK}:text='{esc(small)}':fontsize=54:fontcolor={scol}:alpha='{a}':x=(w-text_w)/2:"
               "y=h*0.40+170:box=1:boxcolor=black@0.55:boxborderw=18")
    vf += f",drawtext=fontfile={BLK}:text='@consolecrate.in':fontsize=38:fontcolor=white@0.85:x=(w-text_w)/2:y=h-170"
    vf += ",fade=t=in:st=0:d=0.08:color=white,setsar=1"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(dur + 0.2), '-i', path, '-vf', vf, '-t', str(dur),
                    '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], check=True)

def best_start(f, win):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '8000', '-f', 's16le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32)
    sec = (a[:len(a) // 8000 * 8000].reshape(-1, 8000) ** 2).mean(1)
    n = int(np.ceil(win))
    rng = range(3, max(4, len(sec) - n - 2))
    return max(rng, key=lambda s: sec[s:s + n].mean())

def mean_db(f):
    r = subprocess.run(['ffmpeg', '-i', f, '-af', 'volumedetect', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
    for line in r.splitlines():
        if 'mean_volume' in line: return float(line.split(':')[1].split()[0])
    return -999

def build(spec, r, tmp='/tmp/mkreel'):
    os.makedirs(tmp, exist_ok=True)
    parts = []
    for k, s in enumerate(r['shots']):
        clip, ss, dur, big = s[0], s[1], s[2], s[3]
        small = s[4] if len(s) > 4 else None
        col = s[5] if len(s) > 5 else 'white'
        scol = s[6] if len(s) > 6 else '#ff2e9a'
        p = f"{tmp}/{r['n']}_{k}.mp4"; seg(p, os.path.join(spec['clips_dir'], clip), ss, dur, big, small, col, scol); parts.append(p)
    lst = f"{tmp}/{r['n']}.txt"; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    silent = f"{tmp}/{r['n']}_v.mp4"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', silent], check=True)
    d = sum(s[2] for s in r['shots']); song = os.path.join(spec['music_dir'], r['song']); st = best_start(song, d)
    out = os.path.join(spec['out_dir'], f"reel{r['n']}.mp4")
    # single clean re-encode (Instagram rejected stream-copied concat files)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-ss', str(st), '-i', song, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30', '-g', '60',
                    '-af', f'afade=t=in:d=0.2,afade=t=out:st={d - 0.8}:d=0.8,loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-t', str(d), '-movflags', '+faststart', out], check=True)
    db = mean_db(out)
    if db < -40: raise SystemExit(f"reel{r['n']} audio too quiet ({db} dB)")
    print(f"reel{r['n']} ok {d}s audio {db} dB song@{st}s")

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    for r in spec['reels']: build(spec, r)
