"""Record every Oracle Ball answer as a short MP3 with the Windows voices.

Reads the answer styles from ../index.html and writes ../voice/p<style>_<answer>.mp3
(numbered in the order they appear), plus voice/silence.mp3, which the app plays on the
first tap to unlock sound. Run it again whenever you change the answers.

Needs Windows (System.Speech) and ffmpeg on PATH.
Usage: python tools/make_voice.py
"""
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
OUT = SITE / "voice"

# Voice and speed (-10..10) per style; styles not listed use the default.
STYLE_VOICE = {
    "Oracle": ("Microsoft David Desktop", -2),
    "Sassy": ("Microsoft Zira Desktop", 1),
    "Pirate": ("Microsoft David Desktop", -1),
    "Decide": ("Microsoft Zira Desktop", 0),
    "Trump-isms": ("Microsoft David Desktop", 0),
    "Gen Z": ("Microsoft Zira Desktop", 2),
    "Valley Girl": ("Microsoft Zira Desktop", 1),
    "Surfer Dude": ("Microsoft David Desktop", -1),
    "Redneck": ("Microsoft David Desktop", -1),
    "Shakespeare": ("Microsoft David Desktop", -2),
    "Robot": ("Microsoft David Desktop", -4),
    "Sportscaster": ("Microsoft David Desktop", 3),
    "Grandma": ("Microsoft Zira Desktop", -2),
}
DEFAULT_VOICE = ("Microsoft Zira Desktop", 0)

# How to say answers that the voices would read badly (the screen still shows the original).
SAY_AS = {
    "Lol, no": "L O L, no",
    "Fr fr yes": "For real, for real, yes",
    "ERROR 404: ANSWER": "Error four oh four. Answer not found",
    "PROBABILITY: 99%": "Probability, ninety nine percent",
    "Ask again, bigly": "Ask again, big league",
    "Sure as shootin'": "Sure as shootin",
    "Is the sky blue? Yes": "Is the sky blue? Yes.",
}


def read_packs():
    src = (SITE / "index.html").read_text(encoding="utf-8")
    start = src.index("const packs = [")
    block = src[start:src.index("];", start)]
    packs = []
    for m in re.finditer(r"name: '((?:[^'\\]|\\.)*)', answers: \[(.*?)\] \}", block, re.S):
        answers = [a.replace("\\'", "'") for a in re.findall(r"'((?:[^'\\]|\\.)*)'", m.group(2))]
        packs.append((m.group(1).replace("\\'", "'"), answers))
    return packs


PS_SCRIPT = r"""
param([string]$JobsFile)
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
foreach ($j in (Get-Content -Raw -Encoding UTF8 $JobsFile | ConvertFrom-Json)) {
    try { $s.SelectVoice($j.voice) } catch { }
    $s.Rate = [int]$j.rate
    $s.SetOutputToWaveFile($j.wav)
    $s.Speak($j.text)
}
$s.SetOutputToNull()
"""


def main():
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg not found on PATH")
    packs = read_packs()
    print(f"{len(packs)} styles, {sum(len(a) for _, a in packs)} answers")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        jobs = []
        for p, (name, answers) in enumerate(packs):
            voice, rate = STYLE_VOICE.get(name, DEFAULT_VOICE)
            for i, text in enumerate(answers):
                spoken = SAY_AS.get(text, text)
                if spoken.isupper():
                    spoken = spoken.lower()  # all-caps words can get spelled out
                jobs.append({"text": spoken, "voice": voice, "rate": rate,
                             "wav": str(tmp / f"p{p}_{i}.wav"), "mp3": str(OUT / f"p{p}_{i}.mp3")})
        (tmp / "jobs.json").write_text(json.dumps(jobs), encoding="utf-8")
        (tmp / "speak.ps1").write_text(PS_SCRIPT, encoding="utf-8")
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                        str(tmp / "speak.ps1"), str(tmp / "jobs.json")], check=True)
        for j in jobs:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", j["wav"],
                            "-af", "silenceremove=start_periods=1:start_threshold=-50dB,"
                                   "areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse",
                            "-ac", "1", "-ar", "22050", "-b:a", "48k", j["mp3"]], check=True)

    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono",
                    "-t", "0.2", "-b:a", "32k", str(OUT / "silence.mp3")], check=True)
    total = sum(f.stat().st_size for f in OUT.iterdir())
    print(f"wrote {len(jobs) + 1} files to {OUT} ({total // 1024} KB)")


if __name__ == "__main__":
    main()
