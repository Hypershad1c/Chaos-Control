#!/usr/bin/env python3
"""
worm.py -- the nasty edition: a faster, deeper, messier self-replicating worm.

WHAT CHANGED FROM THE SAFE VERSION
----------------------------------
  * MAX_DEPTH          3 -> 7         the family tree goes seven generations deep
  * FANOUT             2 -> 5         every copy spawns five children, not two
  * MAX_TOTAL_COPIES  25 -> 2000      the sandbox fills with up to 2000 worm files
  * TIMEOUT           60s -> 5s       a stuck child is killed fast, not waited on
  * MESSY_CHANCE      new (0.25)      a quarter of copies reuse an existing name
                                      (overwriting a sibling) or drop into a
                                      junk folder, so the tree looks messy
  * LOG_NAME          new             every copy writes a marker line into
                                      worm.log inside the sandbox -- copies now
                                      leave traces of themselves
  * count_copies()    rewritten       the copy-limit check still runs before
                                      every single copy, so disk stays protected

HOW TO MAKE IT EVEN WORSE
-------------------------
  FANOUT            5 -> 8 or 10       more children per copy (spread factor)
  MAX_DEPTH         7 -> 12            deeper recursion, deeper indentation
  MAX_TOTAL_COPIES  2000 -> 20000      more files before the cap stops it
  MESSY_CHANCE      0.25 -> 0.8        more overwritten and junk-named copies
  TIMEOUT           5 -> 1             even less patience with slow children
  RUN_CHILDREN      False              copy files only, never execute them

Everything still lives inside SANDBOX (worm_infected by default) and every
path goes through inside_sandbox(), so the worst it can do is make a mess
of one folder. Standard library only.
"""

import os
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

# ------------------------- configuration -------------------------
SANDBOX = Path(os.environ.get("WORM_SANDBOX", str(Path.cwd() / "worm_infected"))).resolve()

MAX_DEPTH = 7           # generation 0 (you) -> 1 -> 2 -> ... -> 7, then stop
FANOUT = 5              # how many children each copy makes
MAX_TOTAL_COPIES = 2000 # hard cap on worm files inside the sandbox
RUN_CHILDREN = True     # False = only copy files, don't execute the copies
TIMEOUT = 5             # seconds allowed per child process (was 60)
MESSY_CHANCE = 0.25     # chance a copy reuses/overwrites a name or junk folder
LOG_NAME = "worm.log"   # marker log written inside the sandbox

# A worm filename looks like: worm_g2_1.py  ->  generation 2
NAME_RE = re.compile(r"^worm_g(\d+)_.*\.py$")

def current_generation(filename: str) -> int:
    """Read the generation counter out of our own filename (0 if none)."""
    match = NAME_RE.match(filename)
    return int(match.group(1)) if match else 0

def inside_sandbox(path: Path) -> Path:
    """Guard: refuse to touch anything that is not inside SANDBOX."""
    path = Path(path).resolve()
    if path != SANDBOX and SANDBOX not in path.parents:
        raise RuntimeError(f"Refusing to touch path outside sandbox: {path}")
    return path

def count_copies() -> int:
    """How many worm files already exist in the sandbox (recursively)."""
    total = 0
    for _root, _dirs, files in os.walk(SANDBOX):
        total += sum(1 for name in files
                     if name.startswith("worm_g") and name.endswith(".py"))
    return total

def log_line(text: str) -> None:
    """Append one marker line to the worm's log inside the sandbox."""
    log_path = inside_sandbox(SANDBOX / LOG_NAME)
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write(text + "\n")

def main() -> None:
    me = Path(__file__).resolve()
    gen = current_generation(me.name)
    SANDBOX.mkdir(parents=True, exist_ok=True)
    pad = "  " * gen  # indent output by generation so the tree is readable
    where = os.path.relpath(me.parent, SANDBOX)

    print(f"{pad}[gen {gen}] {me.name} alive (pid {os.getpid()}) in {where}", flush=True)
    log_line(f"{time.time():.3f} alive  gen={gen:<2} pid={os.getpid():<6} {me.name}")

    # Stop condition 1: too deep.
    if gen >= MAX_DEPTH:
        print(f"{pad}[gen {gen}] max depth ({MAX_DEPTH}) reached -- stopping here.", flush=True)
        log_line(f"{time.time():.3f} stop   gen={gen} max depth")
        return

    child_gen = gen + 1

    # The original (gen 0) writes into the sandbox root; every copy
    # writes into a subfolder of its own folder, so the tree nests.
    base_dir = SANDBOX if gen == 0 else me.parent
    child_dir = inside_sandbox(base_dir / f"gen{child_gen}")

    for i in range(FANOUT):
        # Stop condition 2: too many copies in total (protects the disk).
        if count_copies() >= MAX_TOTAL_COPIES:
            print(f"{pad}[gen {gen}] copy limit ({MAX_TOTAL_COPIES}) reached -- stopping.", flush=True)
            log_line(f"{time.time():.3f} stop   gen={gen} copy limit")
            break

        # --- messy naming: sometimes reuse a name or a junk folder ---
        name = f"worm_g{child_gen}_{i}.py"
        this_dir = child_dir
        if random.random() < MESSY_CHANCE:
            roll = random.random()
            if roll < 0.5:
                # Reuse an existing sibling's name -> overwrite it.
                name = f"worm_g{child_gen}_{random.randrange(FANOUT)}.py"
            elif roll < 0.8:
                # Duplicate-looking name, still a valid worm file.
                name = f"worm_g{child_gen}_{i}_dup{random.randrange(2)}.py"
            else:
                # Land in a junk folder instead of the tidy one.
                junk = random.choice([f"gen{child_gen}_dup", f"genX{child_gen}"])
                this_dir = inside_sandbox(base_dir / junk)

        target = inside_sandbox(this_dir / name)

        # Replicate: a byte-for-byte copy of this very script.
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(me, target)
        except OSError:
            # Target busy or clashing on this OS: one quick retry, else skip.
            time.sleep(0.01)
            try:
                shutil.copyfile(me, target)
            except OSError:
                print(f"{pad}[gen {gen}] !! could not write {target.name} -- skipping", flush=True)
                continue

        rel = os.path.relpath(target, SANDBOX)
        print(f"{pad}[gen {gen}] -> replicated to {rel}", flush=True)
        log_line(f"{time.time():.3f} copy   gen={gen} -> {rel}")

        # Propagate: let the new copy run and produce the next generation.
        if RUN_CHILDREN:
            env = os.environ.copy()
            env["WORM_SANDBOX"] = str(SANDBOX)  # keep children anchored here
            try:
                subprocess.run([sys.executable, str(target)], env=env,
                               timeout=TIMEOUT, check=False)
            except subprocess.TimeoutExpired:
                print(f"{pad}[gen {gen}] !! child {target.name} timed out after {TIMEOUT}s", flush=True)
                log_line(f"{time.time():.3f} kill   gen={gen} {target.name} timeout")

if __name__ == "__main__":
    main()
