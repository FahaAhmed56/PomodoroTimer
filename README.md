# pomodoro-timer

A command-line Pomodoro timer written in Python. Runs work / break cycles with
a live countdown, rings the terminal bell at each transition, and fires a
native desktop notification where the OS supports one. After every few work
sessions it inserts a longer break. No dependencies, standard library only.

## What is the Pomodoro Technique?

Work in focused sprints (traditionally 25 minutes) separated by short breaks,
with a longer break after every four sprints. The idea is that a fixed,
visible timer makes it easier to start and to protect your focus.

## Features

- Live `MM:SS` countdown that redraws in place
- Configurable work, short-break, and long-break lengths
- Long break automatically inserted every N work sessions
- Terminal bell + desktop notification at every transition
- Optional cap on the number of work sessions
- Accurate timing (uses a monotonic clock, not naive `sleep` drift)
- Clean Ctrl+C exit with a summary of completed sessions

## Requirements

- Python 3.6+

No installation needed. Desktop notifications use `notify-send` on Linux and
`osascript` on macOS; on Windows (and anywhere those aren't available) the
terminal bell is the signal.

## Usage

```bash
python pomodoro.py                  # classic 25 / 5, long break every 4
python pomodoro.py -w 50 -b 10      # 50 min work, 10 min break
python pomodoro.py -r 4             # stop after 4 work sessions
python pomodoro.py --long 20 --every 3
```

Example:

```
============================================
 Pomodoro Timer
 25 min work / 5 min break / 15 min long break every 4
 Press Ctrl+C to stop.
============================================

Session 1 — focus!
  Work: 24:37 remaining
```

## Options

| Flag              | Description                                        | Default |
|-------------------|----------------------------------------------------|---------|
| `-w`, `--work`    | Work session length (minutes)                      | 25      |
| `-b`, `--break`   | Short break length (minutes)                       | 5       |
| `--long`          | Long break length (minutes)                        | 15      |
| `--every`         | Insert a long break every N work sessions          | 4       |
| `-r`, `--rounds`  | Stop after this many work sessions (0 = unlimited) | 0       |

## Tip

Durations accept decimals, so `python pomodoro.py -w 0.1 -b 0.1` gives you a
fast demo run to see the cycle without waiting 25 minutes.

## License

MIT
