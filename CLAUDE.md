# unicorn

MicroPython app for a Pimoroni Galactic Unicorn (RP2040). It fetches weather and train info and scrolls it on the LED matrix. Everything except `tools.py` runs on the board. `tools.py` runs on the Mac in `.venv`.

## tools.py

Run it as `.venv/bin/python tools.py {upload,run,dump} [--port PORT]`. It's a wrapper around mpremote and finds the board by the Raspberry Pi USB vendor id.

- `upload` copies every project `.py` file to the board, except `tools.py`. That includes `proj_secrets.py`, which is gitignored; copy it from `proj_secrets.py.example`.
- `run` does three things over one connection: upload, delete `crash.txt`, then `run main.py` and stream its output.
  - If the board resets mid-run, mpremote dies with `OSError: [Errno 6] Device not configured`. `run` catches that, waits for the port to come back, then listens on the serial port directly (pyserial) without interrupting the program.
  - Ctrl-C stops the program on the board, both while mpremote is attached and while `run` is only listening.
- `dump` prints `crash.txt` from the board. It stops `main.py`, because mpremote has to send ctrl-C to get into the raw REPL. That can't be avoided. The user doesn't want `dump` to reset the board afterwards, so don't add that back.
- Uploading or running resets the board, so ask the user before running `upload`, `run` or `dump`.
- `sim` is the Simulator (code in `sim/`). It never touches the board, so run it freely, but only in its `--png` form: `.venv/bin/python tools.py sim --screen trains --png <scratchpad>/trains.png --t 3`, then Read the PNG. Use this to check any change to a screen. The window form is for the user.
  - `--date MM-DD` sets the day the screens see, for anything that depends on the date.
  - `screens.py`, `display.py` and `icons.py` run unchanged against fakes in `sim/fakes/`, ported from pimoroni-pico. Using a `graphics` or `gu` method the fakes lack means adding it there too, ported from the C.
  - It draws one screen at rest, with no slide, Screen timer or status indicators. Its copy of the Info URL in `sim/fixtures.py` must match `main.py`.
  - Info fixtures live in `sim/fixtures/` (gitignored). `--live` fetches a fresh one.

Related behaviour on the board:

- When `WATCHDOG_ENABLED = False`, the watchdog is off and so is the hourly `RESET_INTERVAL` reset (dev mode).
- The volume down and brightness down buttons are broken on this board, so don't give them anything to do. Brightness up works but is deliberately unused, because A and B handle brightness.
- The watchdog and the hourly reset are both off in the copy the board normally runs. They were a fallback for heap fragmentation, but the board runs for days without fragmentation building up. The code stays in case they're needed again.
- Unexpected exceptions get appended to `crash.txt` (`CRASH_LOG` in `lifecycle.py`). A scheduled reset isn't a crash, so it doesn't write anything there. A recovery reset (after `MAX_FETCH_FAILURES` failed fetches in a row) isn't a crash either, but it is logged, with a `recovery reset:` line and the wifi state above the last traceback.
- Preferences (brightness, screen pause, flipped mode) live in `prefs.json` on the board (`prefs.py`). `upload` only copies `.py` files, so they survive uploads.

## Type annotations

Annotate every function's parameters and return type, and any variable whose type the checker can't work out, such as `x: T | None = None`. Lambdas and obvious constants don't need annotations.

- MicroPython parses annotations and then throws them away, so they cost nothing at runtime. `X | None` and `list[str]` are fine in device code.
- The board has no `typing` module. Never import it at the top level of device code. Import names that only the type checker needs (`Callable`, `Any`, `PicoGraphics`) like this:

  ```python
  # typing isn't on the board; this block is only seen by type checkers
  TYPE_CHECKING = False
  if TYPE_CHECKING:
    from typing import Callable
  ```

- PicoGraphics pens are `int`s. The JSON `info` from the API is a `dict`.
- `tools.py` is normal CPython, so use `typing` there as usual.

## Pylance

Pylance has no MicroPython stubs. These errors are expected and can be ignored:

- `Import "machine" / "galactic" / "picographics" / "network" / "uasyncio" / "rp2" / "micropython" could not be resolved`
- the warning `Import "requests" could not be resolved from source`. Pyright's bundled CPython `requests` stubs still type-check the calls, and the subset the board uses (`get`, `timeout`, `status_code`, `json()`, `close()`) has the same signatures.
- `"ticks_ms" / "ticks_diff" / "ticks_add" / "sleep_ms" is not a known attribute of module "time"`, plus `gc.mem_free`, `gc.mem_alloc` and `sys.print_exception`
- tuple-size mismatches on `time.localtime()` (MicroPython returns 8 fields, CPython returns 9)

`pyrightconfig.json` points Pylance and pyright at `.venv` (Python 3.15). If "Alternative syntax for unions requires Python 3.10 or newer" shows up, Pylance has lost that setting. Fix the config or reload the editor; don't change the annotations.

To type-check every file, run `.venv/bin/pyright` (it's in `requirements.txt`). Pylance only checks files that are open. Every error should be one of the expected ones above. Treat anything else as a real problem.

## Layout

Domain terms (Screen, Carousel, Info, Connection status, Heap status) are defined in `GLOSSARY.md`.

- `main.py`: watchdog toggle, fetching Info, the main loop and the top-level crash handler
- `display.py`: `graphics`, `gu`, pens and easing. Everything else imports these from here
- `lifecycle.py`: the watchdog, crash log and resets
- `prefs.py`: loads and saves the preferences
- `screens.py`: one `draw_*` function per screen, and the `SCREENS` list
- `carousel.py`: cycles through the screens and handles the buttons
- `status.py`: connection status and heap status
- `sim/`: the Simulator. Runs on the Mac only, and `upload` skips it because it only copies top-level `.py` files

## Style

Everything uses 2-space indentation except `network_manager.py` and `ntp_time.py`, which use 4 (they came from sample code). Match the file you're editing.
