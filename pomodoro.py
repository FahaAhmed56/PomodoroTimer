#!/usr/bin/env python3
"""
pomodoro — a command-line Pomodoro timer.

Runs work / break cycles with a live countdown, a terminal bell, and (where
available) a native desktop notification at each transition. After every few
work sessions it inserts a longer break. Standard library only.

Usage examples:
    python pomodoro.py                       # 25/5, long break every 4
    python pomodoro.py -w 50 -b 10           # 50 min work, 10 min break
    python pomodoro.py -r 4                    # stop after 4 work sessions
    python pomodoro.py --long 20 --every 3     # 20-min long break every 3
"""

import argparse
import subprocess
import sys
import time


def notify(title, message):
    """Fire a desktop notification if the OS supports one. Best-effort."""
    try:
        if sys.platform == "darwin":
            subprocess.run(
                ["osascript", "-e",
                 f'display notification "{message}" with title "{title}"'],
                check=False,
            )
        elif sys.platform.startswith("linux"):
            subprocess.run(["notify-send", title, message], check=False)
        elif sys.platform == "win32":
            # PowerShell balloon-free toast via message box would block, so we
            # keep it simple: the terminal bell below is the Windows signal.
            pass
    except FileNotFoundError:
        pass  # notify-send / osascript not installed — bell still rings.


def bell():
    """Ring the terminal bell."""
    sys.stdout.write("\a")
    sys.stdout.flush()


def format_mmss(seconds):
    """Turn a number of seconds into MM:SS."""
    minutes, secs = divmod(int(seconds), 60)
    return f"{minutes:02d}:{secs:02d}"


def countdown(label, minutes):
    """
    Count down `minutes` minutes, redrawing MM:SS in place each second.
    Uses a monotonic clock so it stays accurate even if a tick runs long.
    """
    total = round(minutes * 60)
    is_tty = sys.stdout.isatty()
    start = time.monotonic()
    end = start + total

    remaining = total
    while remaining > 0:
        if is_tty:
            sys.stdout.write(f"\r  {label}: {format_mmss(remaining)} remaining ")
            sys.stdout.flush()
        # Sleep until the next whole second boundary.
        time.sleep(min(1.0, max(0.0, end - time.monotonic() - (remaining - 1))))
        remaining = round(end - time.monotonic())

    if is_tty:
        sys.stdout.write(f"\r  {label}: 00:00 remaining \n")
        sys.stdout.flush()


def session_label(kind):
    return {"work": "Work", "short": "Short break", "long": "Long break"}[kind]


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="pomodoro",
        description="A command-line Pomodoro timer.",
    )
    parser.add_argument("-w", "--work", type=float, default=25,
                        help="work session length in minutes (default: 25)")
    parser.add_argument("-b", "--break", type=float, default=5, dest="brk",
                        help="short break length in minutes (default: 5)")
    parser.add_argument("--long", type=float, default=15,
                        help="long break length in minutes (default: 15)")
    parser.add_argument("--every", type=int, default=4,
                        help="insert a long break every N work sessions (default: 4)")
    parser.add_argument("-r", "--rounds", type=int, default=0,
                        help="stop after this many work sessions (default: unlimited)")
    args = parser.parse_args(argv)

    if min(args.work, args.brk, args.long) <= 0:
        print("error: durations must be positive", file=sys.stderr)
        sys.exit(1)
    if args.every < 1:
        print("error: --every must be at least 1", file=sys.stderr)
        sys.exit(1)

    print("=" * 44)
    print(" Pomodoro Timer")
    print(f" {args.work:g} min work / {args.brk:g} min break"
          f" / {args.long:g} min long break every {args.every}")
    print(" Press Ctrl+C to stop.")
    print("=" * 44)

    completed = 0
    try:
        while True:
            completed += 1
            print(f"\nSession {completed} — focus!")
            countdown(session_label("work"), args.work)
            bell()
            notify("Pomodoro", f"Work session {completed} done — take a break!")

            if args.rounds and completed >= args.rounds:
                print(f"\nDone — {completed} work session(s) completed. Nice work!")
                break

            if completed % args.every == 0:
                print("Time for a long break.")
                countdown(session_label("long"), args.long)
            else:
                print("Time for a short break.")
                countdown(session_label("short"), args.brk)
            bell()
            notify("Pomodoro", "Break over — back to work!")
    except KeyboardInterrupt:
        print(f"\n\nStopped. You completed {completed - 1} full "
              f"work session(s) this run. See you next time!")
        sys.exit(0)


if __name__ == "__main__":
    main()
