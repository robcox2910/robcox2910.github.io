---
title: "Build It Yourself"
description: "Build-along tutorials for every project in the series: write a tiny working version of each one in plain Python, one small step at a time."
---

# Build It Yourself

Every project in the series has a **build-along tutorial**. Instead of just
reading about how something works, you build a tiny working version of it
yourself, in one Python file. Each step adds one new idea, explained as you
go, and at the end you have the whole program, ready to run.

All you need is Python 3.10 or newer and a text editor. There's nothing to
install: the tutorials only use what comes with Python. (The full projects,
which you can install and explore afterwards, need Python 3.14.)

You can start with any tutorial you like, because each one stands on its
own. They're listed below in learning order, the same order as the series,
so if you're not sure where to begin, start at the top. "Builds on" says
which earlier projects the full version uses, if you'd like to try those
first. If a word is new, look it up in the [Glossary](glossary.md).

## Start Here

### [PyOS](https://robcox2910.github.io/py-os/tutorial/)

You'll build a tiny operating system that gives programs turns on the CPU and lets them print, sleep and wait.

5 steps.

### [Pebble](https://robcox2910.github.io/pebble-lang/tutorial/)

You'll build Tiny Pebble, a small language with sums, variables and print, plus the lexer, parser and evaluator that run it.

5 steps.

## Storage

### [PyDB](https://robcox2910.github.io/pydb/tutorial/)

You'll build a table of trading cards you can add to, search with WHERE, and speed up with an index.

4 steps.

### [PyKV](https://robcox2910.github.io/pykv/tutorial/)

You'll build a key-value store that writes every change to a log, so it remembers everything after a restart.

5 steps.

### [PyDocDB](https://robcox2910.github.io/pydoc-db/tutorial/)

You'll build a folder of trading-card documents you can search MongoDB-style, update and save to a file.

5 steps.

### [PyGraphDB](https://robcox2910.github.io/pygraphdb/tutorial/)

You'll build a whiteboard of friends that finds the fewest handshakes between two people and suggests who to meet next.

5 steps.

### [PyTSDB](https://robcox2910.github.io/pytsdb/tutorial/)

You'll build a weather logbook that finds readings between two times, boils each hour down to a summary and forgets old ones.

5 steps.

### [PyVecDB](https://robcox2910.github.io/pyvecdb/tutorial/)

You'll build a song database that describes each song with numbers, then finds the songs most like the one you pick.

5 steps.

### [PyColDB](https://robcox2910.github.io/pycoldb/tutorial/)

You'll build a gradebook where each student's card has its own subjects, with newest-wins grades, tombstones, expiring notes and compaction.

5 steps.

## Systems

### [PyCrypt](https://robcox2910.github.io/pycrypt/tutorial/)

You'll build a Caesar cipher and its cracker, a one-time pad, and toy RSA keys that lock, unlock and sign.

5 steps.

### [PyNet](https://robcox2910.github.io/pynet/tutorial/)

You'll build registered mail for computers: numbered packets with checksums and receipts, resent until they all get across a wobbly wire.

5 steps.

### [PyWeb](https://robcox2910.github.io/pyweb/tutorial/)

You'll build a tiny web server that reads your browser's requests and sends back the right page, or a 404.

4 steps. Builds on: [PyNet](https://robcox2910.github.io/pynet/tutorial/), [PyCrypt](https://robcox2910.github.io/pycrypt/tutorial/).

### [PyGit](https://robcox2910.github.io/pygit/tutorial/)

You'll build a tiny Git that fingerprints your files, makes commits, shows the history and brings back old versions.

5 steps.

### [PySearch](https://robcox2910.github.io/pysearch/tutorial/)

You'll build a search engine that cuts pages into words, files them in an index and puts the best match first.

4 steps.

### [PyMQ](https://robcox2910.github.io/pymq/tutorial/)

You'll build a bakery-counter message queue where messages wait in line, come back if dropped, and go out as newsletters.

5 steps. Builds on: [PyNet](https://robcox2910.github.io/pynet/tutorial/).

### [PyLLM](https://robcox2910.github.io/pyllm/tutorial/)

You'll build a tiny language model that counts letters in Pokémon names, then rolls dice to invent new ones.

5 steps. Builds on: [Pebble](https://robcox2910.github.io/pebble-lang/tutorial/).

### [PyScheduler](https://robcox2910.github.io/pyscheduler/tutorial/)

You'll build a job scheduler that starts jobs on a pretend clock, waits for the jobs they need and retries failures.

5 steps. Builds on: [PyDB](https://robcox2910.github.io/pydb/tutorial/), [PyNet](https://robcox2910.github.io/pynet/tutorial/), [PyWeb](https://robcox2910.github.io/pyweb/tutorial/), [PyMQ](https://robcox2910.github.io/pymq/tutorial/).

## Putting It Together

### [PyCPU](https://robcox2910.github.io/pycpu/tutorial/)

You'll build a tiny 16-bit CPU that runs instructions stored as numbers, and an assembler that turns words into them.

5 steps. Builds on: [Pebble](https://robcox2910.github.io/pebble-lang/tutorial/), [PyNet](https://robcox2910.github.io/pynet/tutorial/), [PyWeb](https://robcox2910.github.io/pyweb/tutorial/).

### [PyStack](https://robcox2910.github.io/pystack/tutorial/)

You'll build a tiny stack where plugins add functions to a little language and each saves its data in its own folder.

5 steps. Builds on: [PyOS](https://robcox2910.github.io/py-os/tutorial/), [Pebble](https://robcox2910.github.io/pebble-lang/tutorial/), [PyDB](https://robcox2910.github.io/pydb/tutorial/), [PyKV](https://robcox2910.github.io/pykv/tutorial/), [PyDocDB](https://robcox2910.github.io/pydoc-db/tutorial/), [PyGraphDB](https://robcox2910.github.io/pygraphdb/tutorial/), [PyTSDB](https://robcox2910.github.io/pytsdb/tutorial/), [PyVecDB](https://robcox2910.github.io/pyvecdb/tutorial/), [PyColDB](https://robcox2910.github.io/pycoldb/tutorial/), [PyCrypt](https://robcox2910.github.io/pycrypt/tutorial/), [PyNet](https://robcox2910.github.io/pynet/tutorial/), [PyWeb](https://robcox2910.github.io/pyweb/tutorial/), [PyGit](https://robcox2910.github.io/pygit/tutorial/), [PySearch](https://robcox2910.github.io/pysearch/tutorial/), [PyMQ](https://robcox2910.github.io/pymq/tutorial/), [PyLLM](https://robcox2910.github.io/pyllm/tutorial/), [PyScheduler](https://robcox2910.github.io/pyscheduler/tutorial/), [PyCPU](https://robcox2910.github.io/pycpu/tutorial/).
