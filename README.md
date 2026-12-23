# Hash Cracker + Salt Demo

Python CLI tool that shows why password **salting** matters.

This is the program from my secondary-school research paper
*"Dictionary Attack and Protection with Hash + Salt"* (Riga Secondary
School No. 13, 2025), graded 100%. Published here as-is.

## What it does
Runs and times three attacks against a target password hash:
- rainbow-table lookup (no salt) - instant
- dictionary attack (no salt) - milliseconds
- dictionary attack with an unknown salt - stopped after 15s, then extrapolated

It also benchmarks SHA-256 vs bcrypt and draws a 4-panel comparison chart.

## Result
Without salt the password falls in milliseconds. With an 8-char salt the
full search space (70^8 per word) makes a dictionary attack pointless, and
bcrypt is hundreds of thousands of times slower than SHA-256 - which is
exactly what protects stored passwords.

## Run
    pip install -r requirements.txt
    python make_dictionary.py   # creates dictionary.txt
    python 1.py

## Note
Educational project. Works only on a self-generated test dictionary -
no real user data, no real systems.
