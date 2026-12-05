import json

# preferences: the settings the carousel buttons change. kept in flash so they
# survive resets. only .py files are uploaded, so uploads leave this alone
PREFS_FILE = "prefs.json"

DEFAULT_PREFS = {
  "brightness": 0.5,
  # seconds each screen stays after sliding in
  "pause": 12,
  "flipped": False,
}

def _load() -> dict:
  loaded = dict(DEFAULT_PREFS)
  try:
    with open(PREFS_FILE) as f:
      saved = json.load(f)
    for key in DEFAULT_PREFS:
      if key in saved:
        loaded[key] = saved[key]
  except Exception as e:
    # missing on first boot, or corrupt if a reset landed mid-write
    print(f"using default prefs: {e}")
  return loaded

prefs = _load()

def save_prefs() -> None:
  try:
    with open(PREFS_FILE, "w") as f:
      json.dump(prefs, f)
  except Exception as e:
    print(f"couldn't save prefs: {e}")
