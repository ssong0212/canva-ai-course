"""Join the 21 Fish Audio lines into one narration track and save sentence/word timings."""
import json, subprocess, numpy as np
from narration import LINES
SR = 44100
# Pause after each line, in seconds (longer at story beat changes)
GAP = {"02": .45, "05": .3, "08": .25, "12": .8, "15": .7, "17": .45, "19": .6, "20": .35}
def load(p):
    raw = subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    env = np.abs(a) > 0.01
    idx = np.where(env)[0]
    s, e = max(0, idx[0]-int(.03*SR)), min(len(a), idx[-1]+int(.08*SR))
    return a[s:e]
out, timeline, t = [np.zeros(int(.35*SR), np.float32)], [], .35
for lid, direction, spoken, cap in LINES:
    a = load(f"audio/{lid}.mp3"); d = len(a)/SR
    caption = cap or spoken
    words = caption.split()
    # spread words by syllable (character) count, skipping punctuation
    w = [max(1, sum(ch.isalnum() for ch in x)) for x in words]; tot = sum(w); acc = t
    wt = []
    for x, n in zip(words, w):
        dur = d*n/tot; wt.append({"w": x, "s": round(acc,3), "e": round(acc+dur,3)}); acc += dur
    timeline.append({"id": lid, "start": round(t,3), "end": round(t+d,3), "caption": caption, "words": wt})
    out.append(a); t += d
    g = GAP.get(lid, .18); out.append(np.zeros(int(g*SR), np.float32)); t += g
out.append(np.zeros(int(1.2*SR), np.float32)); t += 1.2
y = np.concatenate(out); y = y/np.max(np.abs(y))*0.89
subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-c:a","pcm_s16le","audio/narration.wav"],input=y.tobytes())
subprocess.run(["ffmpeg","-y","-v","error","-i","audio/narration.wav","-b:a","192k","audio/narration.mp3"])
json.dump({"duration": round(t,3), "lines": timeline}, open("timing.json","w"), ensure_ascii=False, indent=1)
print(f"total {t:.2f}s")
for l in timeline: print(l["id"], l["start"], l["end"], l["caption"])
