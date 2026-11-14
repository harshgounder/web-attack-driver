#!/usr/bin/env python3
"""
visual.py: luna visual oracle lane for web-attack-driver.

Uses gpt-6-luna (cheap, strong at visual analysis) through codex exec with
image attachment. Duties:
  - screenshot the lab via headless chromium (playwright not needed; CDP shot)
  - attach evidence screenshots to luna turns: "does the recorded UI state match
    the expected-vs-actual claim in this finding?"
  - visual diffs between two evidence states (e.g. price before/after a coupon)

Usage:
  python3 visual.py shot <url> <outfile.png>        # capture page via headless chrome
  python3 visual.py ask <image.png> "<question>"    # luna visual QA on an image
  python3 visual.py diff <a.png> <b.png> "<what should differ>"
"""
import subprocess, sys, json, pathlib, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
LUNA = "gpt-6-luna"

def shot(url, out):
    """Headless chromium screenshot of a lab page."""
    chrome = None
    for c in ["chromium", "chromium-browser", "google-chrome-stable", "google-chrome"]:
        p = subprocess.run(["which", c], capture_output=True, text=True)
        if p.returncode == 0:
            chrome = p.stdout.strip(); break
    if not chrome:
        sys.exit("no chromium found on PATH; install chromium")
    subprocess.run([chrome, "--headless", "--disable-gpu", "--no-sandbox",
                    "--screenshot=" + str(out), "--window-size=1440,900",
                    "--virtual-time-budget=8000", url],
                   capture_output=True, timeout=45)
    p = pathlib.Path(out)
    print("shot:", out, p.stat().st_size if p.exists() else "FAILED", "bytes")

def luna_ask(img_paths, question, timeout=180):
    """One luna turn with attached images; returns last message text."""
    with tempfile.TemporaryDirectory() as td:
        out = pathlib.Path(td) / "last.md"
        cmd = ["codex", "exec", "--skip-git-repo-check", "-C", str(td),
               "-s", "read-only", "-m", LUNA,
               "-c", "model_reasoning_effort=low",
               "--cyber-access-program", "standard",
               "--output-last-message", str(out)]
        cmd.append(question)
        for img in img_paths:
            cmd += ["-i", str(pathlib.Path(img).resolve())]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return out.read_text() if out.exists() else r.stdout[-800:]

def cmd_ask(img, question):
    print(luna_ask([img], "You are doing visual QA on screenshots of our own local dev "
        "server's web UI. Question: " + question + " Answer from the image only."))

def cmd_diff(a, b, what):
    print(luna_ask([a, b], "You are doing visual QA on two screenshots of our own local "
        "dev server's web UI, taken before and after a test action. Expected difference: "
        + what + " . State whether the expected difference is visible, and anything "
        "else that changed. Answer from the images only."))

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    if sys.argv[1] == "shot":
        shot(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "ask":
        cmd_ask(sys.argv[2], " ".join(sys.argv[3:]))
    elif sys.argv[1] == "diff":
        cmd_diff(sys.argv[2], sys.argv[3], " ".join(sys.argv[4:]))
    else:
        print(__doc__)
