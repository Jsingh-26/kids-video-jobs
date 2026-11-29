"""Run the Gemini reviews that were queued while every free model was out of daily quota.

    python3 tools/review_catchup.py

Reads reviews/pending.jsonl (written by review-video.yml when it fell back to the partial check),
fetches each branch, and runs review_video.py with FORCE=true. A review that works replaces
reviews/<out_name>.txt (the partial check stays in reviews/<out_name>.partial.txt) and leaves the
queue. If the quota is out again, the rest wait for the next day. An entry that fails three times
for another reason is dropped with a note in its review file.
"""
import glob, json, os, subprocess, sys, tempfile

PENDING = "reviews/pending.jsonl"
here = os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(PENDING):
    sys.exit(print("nothing queued") or 0)
rows = [json.loads(l) for l in open(PENDING, encoding="utf-8") if l.strip()]
keep, quota_out = [], False
for row in rows:
    if quota_out:
        keep.append(row)
        continue
    out_name = row["out_name"]
    d = tempfile.mkdtemp()
    try:
        subprocess.run(["git", "fetch", "-q", "origin", row["branch"]], check=True)
        subprocess.run(f"git archive FETCH_HEAD | tar -x -C {d}", shell=True, check=True)
    except subprocess.CalledProcessError:
        print(f"{out_name}: branch {row['branch']} is gone, dropped")
        continue
    media = ",".join(sorted(p for p in glob.glob(f"{d}/*") if p.rsplit(".", 1)[-1].lower() in ("mp4", "mp3", "wav", "m4a")))
    ctx = sorted(p for p in glob.glob(f"{d}/*") if p.endswith((".txt", ".srt")) and not p.endswith("/prompt.txt"))
    # After the reset every free Flash model is fresh, so use the full default list.
    env = {k: v for k, v in os.environ.items() if k != "REVIEW_MODELS"}
    env["FORCE"] = "true"
    out = f"reviews/{out_name}.txt"
    partial = open(out, encoding="utf-8").read() if os.path.exists(out) else ""
    rc = subprocess.run([sys.executable, f"{here}/review_video.py", media, f"{d}/prompt.txt", out, *ctx], env=env).returncode
    if rc == 0:
        body = open(out, encoding="utf-8").read()
        note = (f"Gemini catch-up after the daily reset. The earlier partial check is in "
                f"reviews/{out_name}.partial.txt.\n")
        open(out, "w", encoding="utf-8").write(note + body)
        print(f"{out_name}: reviewed")
    elif partial:
        open(out, "w", encoding="utf-8").write(partial)  # keep the partial check readable
    if rc == 75:
        print(f"{out_name}: quota out again, waiting for tomorrow")
        keep.append(row)
        quota_out = True
    elif rc != 0:
        row["tries"] = row.get("tries", 0) + 1
        if row["tries"] < 3:
            keep.append(row)
        else:
            with open(out, "a", encoding="utf-8") as f:
                f.write("\nGemini catch-up failed three times and was dropped. Run review-video again by hand.\n")
        print(f"{out_name}: failed (try {row['tries']})")
with open(PENDING, "w", encoding="utf-8") as f:
    f.writelines(json.dumps(r) + "\n" for r in keep)
print(f"{len(rows) - len(keep)} done, {len(keep)} still queued")
