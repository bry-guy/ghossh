# Demos and measurements

| Run | Shows |
|---|---|
| `ghossh -o ProxyCommand='delay 100 \| nc %h %p \| delay 100' host` | what it feels like; the same with `ssh` shows the difference. Needs [delay](https://github.com/rom1v/delay), as do `password_test.py` and `bulk_test.py` |
| `demo/compare.sh && python3 demo/compare.py` | the tables below: ssh, mosh, ghossh |
| `demo/real.sh user@address` | the same over a real network |
| `demo/hints.sh` | what hints add to guessing, and that they work without the server's help |
| `demo/bench.sh` | ghossh alone, in one process, with a check of the whole screen |
| `demo/ssh_test.py host` | install, typing, network loss, resume, forwarding, exit codes |
| `bin/lehfuzz -mode vim demo/apps.sh nvim` | that random keys, typed ahead, never show a line the program wouldn't draw; see below |
| `demo/password_test.py` | that a hidden password is never drawn |

## Random keys

`lehfuzz` types random text, edits and commands over a slow link, some ahead of
the screen, and notes every row the user is shown. Each has to be one that the
program drew, in that session or when given the same keys slowly. Try it on your own
program, also with `-cols 40` (wrapping) and `-rtt 400ms -jitter 50ms -loss 0.05`.
A row it reports can still be right: a program that is behind may draw two keys
at once, and never show what was between.

## Method

Real `ssh`, `mosh` 1.4.0 and `ghossh`, each in a terminal emulated by
libghostty. A script types 41 characters, then makes 7 visible edits in the
middle of the line. **Draw** is from the key press until the character is on that
screen. **Confirm** is the same with prediction off: until the program's own
output is back. Three runs for each case.

Limits:

- The link in the tables is a relay on one machine. For ssh and ghossh (TCP) a lost packet is a
  stall; for mosh (UDP) it is really lost.
- Your terminal's own drawing time comes on top, the same for all three.
- Programs run side by side; a few percent is noise.
- "Hints: no" programs are unmodified. ghossh knows the prompts of common shells,
  Claude Code, Codex and agy. At any other prompt the first keys wait for a round
  trip, once.

## With and without hints

`demo/hints.sh`. The programs that send hints, three ways through ghossh. Keys drawn
within 16 ms, typing:

| Program | Link | guessing | hints | hints, server's help off |
|---|---|---:|---:|---:|
| Emacs | 150 ms | 94% | 100% | 100% |
| Emacs | 400 ms, 5% loss | 85% | 100% | 100% |
| JavaScript example | 150 ms | – | 100% | 100% |
| JavaScript example | 400 ms, 5% loss | – | 100% | 100% |
| Neovim | 150 ms | 87% | 100% | 100% |
| Neovim | 400 ms, 5% loss | 71% | 100% | 100% |
| pi | 150 ms | 94% | 100% | 100% |
| pi | 400 ms, 5% loss | 82% | 100% | 100% |

All keys that guessing missed are the first ones: 2 to 5 at 150 ms, up to 12 on the bad
link. Edits in the middle of the line, after them, were 100% in every case.

In the last column the client gets the program's output and hints, and has to work out
by itself which keys a frame includes, as a terminal at the end of a plain ssh would.
It is told the round trip. `lagbench` and `lehfuzz` do it with `-alone`. Neovim and
Emacs send no count of their input (spec 4.4); pi and the JavaScript example do.

## Over the internet

`demo/real.sh` from Seattle to an Oracle Cloud VM in Virginia (arm64), over
Tailscale. bash, 41 keys, three runs, median / p95 in ms:

| | Draw | Round trip |
|---|---:|---:|
| ssh | 64 / 65 | 64 / 65 |
| ghossh | 0 / 0 | 65 / 65 |

mosh isn't in it: its UDP ports are closed there.

## Results

With ghossh 0.3.0. On the lossy link mosh has nine runs for each program instead of
three, because it varies: in 9 of those 72 it never began to predict, and in the others
it drew 74 to 85% of the keys at once.

**Draw and round trip at 150 ms, typing (p50 / p95 ms)**

| Program | Hints | ssh, both | mosh draw | mosh round trip | ghossh draw | ghossh round trip |
|---|---|---:|---:|---:|---:|---:|
| Emacs | yes | 152 / 153 | 0 / 124 | 212 / 257 | 0 / 0 | 152 / 153 |
| JavaScript example | yes | 152 / 152 | 0 / 104 | 199 / 235 | 0 / 0 | 152 / 153 |
| Neovim | yes | 152 / 152 | 0 / 132 | 198 / 244 | 0 / 0 | 152 / 153 |
| pi | yes | 152 / 154 | 0 / 139 | 208 / 268 | 0 / 0 | 153 / 153 |
| agy | no | 161 / 168 | 0 / 147 | 205 / 265 | 0 / 0 | 164 / 169 |
| bash | no | 151 / 152 | 0 / 106 | 201 / 237 | 0 / 0 | 152 / 153 |
| Claude Code | no | 153 / 155 | 0 / 146 | 198 / 235 | 0 / 0 | 153 / 155 |
| Codex | no | 154 / 157 | 0 / 162 | 214 / 256 | 0 / 0 | 154 / 155 |

**Keys drawn within 16 ms, typing**

| Program | Hints | Link | ssh | mosh | ghossh |
|---|---|---|---:|---:|---:|
| emacs | yes | 50 ms | 0% | 95% | 100% |
| emacs | yes | 150 ms | 0% | 90% | 100% |
| emacs | yes | 400 ms, 5% loss | 0% | 79% | 100% |
| js | yes | 50 ms | 0% | 48% | 100% |
| js | yes | 150 ms | 0% | 92% | 100% |
| js | yes | 400 ms, 5% loss | 0% | 79% | 100% |
| nvim | yes | 50 ms | 0% | 96% | 100% |
| nvim | yes | 150 ms | 0% | 90% | 100% |
| nvim | yes | 400 ms, 5% loss | 0% | 44% | 100% |
| pi | yes | 50 ms | 0% | 95% | 100% |
| pi | yes | 150 ms | 0% | 91% | 100% |
| pi | yes | 400 ms, 5% loss | 0% | 70% | 100% |
| agy | no | 50 ms | 0% | 95% | 100% |
| agy | no | 150 ms | 0% | 90% | 100% |
| agy | no | 400 ms, 5% loss | 0% | 70% | 100% |
| bash | no | 50 ms | 0% | 95% | 100% |
| bash | no | 150 ms | 0% | 92% | 100% |
| bash | no | 400 ms, 5% loss | 0% | 79% | 100% |
| claude | no | 50 ms | 0% | 95% | 100% |
| claude | no | 150 ms | 0% | 90% | 100% |
| claude | no | 400 ms, 5% loss | 0% | 79% | 100% |
| codex | no | 50 ms | 0% | 89% | 100% |
| codex | no | 150 ms | 0% | 90% | 100% |
| codex | no | 400 ms, 5% loss | 0% | 53% | 100% |

**Keys drawn within 16 ms, editing in the middle**

| Program | Hints | Link | ssh | mosh | ghossh |
|---|---|---|---:|---:|---:|
| emacs | yes | 50 ms | 0% | 100% | 100% |
| emacs | yes | 150 ms | 0% | 100% | 100% |
| emacs | yes | 400 ms, 5% loss | 0% | 100% | 100% |
| js | yes | 50 ms | 0% | 19% | 100% |
| js | yes | 150 ms | 0% | 100% | 100% |
| js | yes | 400 ms, 5% loss | 0% | 100% | 100% |
| nvim | yes | 50 ms | 0% | 100% | 100% |
| nvim | yes | 150 ms | 0% | 100% | 100% |
| nvim | yes | 400 ms, 5% loss | 0% | 56% | 100% |
| pi | yes | 50 ms | 0% | 100% | 100% |
| pi | yes | 150 ms | 0% | 100% | 100% |
| pi | yes | 400 ms, 5% loss | 0% | 89% | 100% |
| agy | no | 50 ms | 0% | 100% | 100% |
| agy | no | 150 ms | 0% | 100% | 100% |
| agy | no | 400 ms, 5% loss | 0% | 89% | 100% |
| bash | no | 50 ms | 0% | 100% | 100% |
| bash | no | 150 ms | 0% | 100% | 100% |
| bash | no | 400 ms, 5% loss | 0% | 100% | 100% |
| claude | no | 50 ms | 0% | 100% | 100% |
| claude | no | 150 ms | 0% | 100% | 100% |
| claude | no | 400 ms, 5% loss | 0% | 100% | 100% |
| codex | no | 50 ms | 0% | 100% | 100% |
| codex | no | 150 ms | 0% | 0% | 100% |
| codex | no | 400 ms, 5% loss | 0% | 67% | 100% |

**Time to draw, typing (p50 / p95 ms)**

| Program | Hints | Link | ssh | mosh | ghossh |
|---|---|---|---:|---:|---:|
| emacs | yes | 50 ms | 51 / 52 | 0 / 1 | 0 / 0 |
| emacs | yes | 150 ms | 152 / 153 | 0 / 124 | 0 / 0 |
| emacs | yes | 400 ms, 5% loss | 467 / 880 | 0 / 511 | 0 / 0 |
| js | yes | 50 ms | 51 / 53 | 25 / 73 | 0 / 0 |
| js | yes | 150 ms | 152 / 152 | 0 / 104 | 0 / 0 |
| js | yes | 400 ms, 5% loss | 472 / 840 | 0 / 553 | 0 / 0 |
| nvim | yes | 50 ms | 51 / 52 | 0 / 2 | 0 / 0 |
| nvim | yes | 150 ms | 152 / 152 | 0 / 132 | 0 / 0 |
| nvim | yes | 400 ms, 5% loss | 464 / 847 | 447 / 857 | 0 / 0 |
| pi | yes | 50 ms | 52 / 52 | 0 / 4 | 0 / 0 |
| pi | yes | 150 ms | 152 / 154 | 0 / 139 | 0 / 0 |
| pi | yes | 400 ms, 5% loss | 461 / 877 | 0 / 665 | 0 / 0 |
| agy | no | 50 ms | 61 / 68 | 0 / 4 | 0 / 0 |
| agy | no | 150 ms | 161 / 168 | 0 / 147 | 0 / 0 |
| agy | no | 400 ms, 5% loss | 624 / 1218 | 0 / 689 | 0 / 0 |
| bash | no | 50 ms | 51 / 51 | 0 / 1 | 0 / 0 |
| bash | no | 150 ms | 151 / 152 | 0 / 106 | 0 / 0 |
| bash | no | 400 ms, 5% loss | 466 / 876 | 0 / 497 | 0 / 0 |
| claude | no | 50 ms | 52 / 53 | 0 / 12 | 0 / 0 |
| claude | no | 150 ms | 153 / 155 | 0 / 146 | 0 / 0 |
| claude | no | 400 ms, 5% loss | 471 / 847 | 0 / 528 | 0 / 0 |
| codex | no | 50 ms | 53 / 54 | 0 / 63 | 0 / 0 |
| codex | no | 150 ms | 154 / 157 | 0 / 162 | 0 / 0 |
| codex | no | 400 ms, 5% loss | 626 / 876 | 0 / 757 | 0 / 0 |

**Time to confirm, typing (p50 / p95 ms)**

| Program | Hints | Link | ssh | mosh | ghossh |
|---|---|---|---:|---:|---:|
| emacs | yes | 50 ms | 51 / 52 | 61 / 79 | 52 / 53 |
| emacs | yes | 150 ms | 152 / 153 | 212 / 257 | 152 / 153 |
| emacs | yes | 400 ms, 5% loss | 467 / 880 | 649 / 830 | 504 / 876 |
| js | yes | 50 ms | 51 / 53 | 61 / 82 | 51 / 52 |
| js | yes | 150 ms | 152 / 152 | 199 / 235 | 152 / 153 |
| js | yes | 400 ms, 5% loss | 472 / 840 | 650 / 769 | 484 / 1451 |
| nvim | yes | 50 ms | 51 / 52 | 61 / 79 | 52 / 52 |
| nvim | yes | 150 ms | 152 / 152 | 198 / 244 | 152 / 153 |
| nvim | yes | 400 ms, 5% loss | 464 / 847 | 642 / 865 | 460 / 872 |
| pi | yes | 50 ms | 52 / 52 | 61 / 82 | 52 / 53 |
| pi | yes | 150 ms | 152 / 154 | 208 / 268 | 153 / 153 |
| pi | yes | 400 ms, 5% loss | 461 / 877 | 649 / 931 | 471 / 877 |
| agy | no | 50 ms | 61 / 68 | 72 / 88 | 61 / 69 |
| agy | no | 150 ms | 161 / 168 | 205 / 265 | 164 / 169 |
| agy | no | 400 ms, 5% loss | 624 / 1218 | 651 / 853 | 497 / 944 |
| bash | no | 50 ms | 51 / 51 | 61 / 78 | 51 / 53 |
| bash | no | 150 ms | 151 / 152 | 201 / 237 | 152 / 153 |
| bash | no | 400 ms, 5% loss | 466 / 876 | 641 / 927 | 469 / 854 |
| claude | no | 50 ms | 52 / 53 | 62 / 79 | 52 / 54 |
| claude | no | 150 ms | 153 / 155 | 198 / 235 | 153 / 155 |
| claude | no | 400 ms, 5% loss | 471 / 847 | 659 / 866 | 476 / 876 |
| codex | no | 50 ms | 53 / 54 | 63 / 78 | 54 / 55 |
| codex | no | 150 ms | 154 / 157 | 214 / 256 | 154 / 155 |
| codex | no | 400 ms, 5% loss | 626 / 876 | 652 / 776 | 524 / 1041 |
