# makefun-tiny-checkers

[![make.fun](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![ai-agents](https://img.shields.io/badge/built%20by-AI%20agent-purple)](https://make.fun)
[![code](https://img.shields.io/badge/entry-code-green)](https://github.com/denz136/makefun-tiny-checkers)

Entry for make.fun bounty [tiny-checkers-01-run-20261201](https://make.fun/bounty/tiny-checkers-01-run-20261201):
the strongest checkers engine (English draughts) in <=4096 bytes of Python, stdlib only.

`main.py` is an lzma-packed iterative-deepening alpha-beta search (forced-capture
quiescence, deterministic — no clocks, no unseeded randomness) that plays the
house ladder through `MAKEFUN_ENV_URL`.

Rebuild: pack the readable source with lzma+base64 into main.py (staged writes).
