"""Run one encrypted voice job inside .github/workflows/aiwa-voice-relay.yml. Standard library only.

  python3 tools/voice_relay.py [--check] IN_DIR OUT_DIR

IN_DIR holds job.json plus the files it names (script chunks as text, or audio for the gate).
job.json picks the engine: {"engine": "gemini" | "ming" | "kie_elevenlabs" | "gate", ...}; each
engine is one file in tools/voice_engines/ with run(job, in_dir, out_dir) -> exit code.
Everything printed here goes to the encrypted run.log; only lines "status <words>" are copied to
the public log, so engines print status lines with fixed words only (never text, names, numbers
that describe the content). --check validates the bundle and stops (dry run).
"""
import importlib, json, os, sys, traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

args = sys.argv[1:]
check = args and args[0] == "--check"
if check:
    args = args[1:]
in_dir, out_dir = args
os.makedirs(out_dir, exist_ok=True)
try:
    job = json.load(open(os.path.join(in_dir, "job.json"), encoding="utf-8"))
except Exception as e:
    print("job.json unreadable:", e)
    print("status bad-job")
    sys.exit(1)
engine = str(job.get("engine", ""))
if not engine.replace("_", "").isalnum():
    print("status bad-engine")
    sys.exit(1)
try:
    mod = importlib.import_module("voice_engines." + engine)
except ImportError as e:
    print("no engine", engine, e)
    print("status unknown-engine")
    sys.exit(1)
missing = [f for f in mod.needed_files(job) if not os.path.isfile(os.path.join(in_dir, f))]
if missing:
    print("missing files:", missing)
    print("status bundle-incomplete")
    sys.exit(1)
if check:
    print("bundle files:", sorted(os.listdir(in_dir)))
    print("status check-ok")
    sys.exit(0)
print("status engine-start")
try:
    rc = mod.run(job, in_dir, out_dir)
except SystemExit as e:
    rc = e.code if isinstance(e.code, int) else 1
except Exception:
    traceback.print_exc()
    rc = 1
json.dump({"engine": engine, "exit": rc}, open(os.path.join(out_dir, "relay.json"), "w"))
print("status engine-done" if rc == 0 else ("status quota-stop" if rc == 75 else "status engine-failed"))
sys.exit(rc)
