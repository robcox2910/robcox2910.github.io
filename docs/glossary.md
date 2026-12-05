---
title: "Glossary"
description: "Plain-English meanings of the words that turn up across the series, from atomic to XOR, each with links to the pages that explain it properly."
---

# Glossary

Some words turn up again and again across the series: a *queue* in the
operating system and in the message queue, a *hash* in the cryptography
toolkit and in Git, a *token* in the compiler, the search engine and the
language model. This page gives each of those words one plain sentence and an
everyday comparison, then links to the pages that explain it properly.

You don't need to learn these before you start. Dip in whenever a word is new,
then jump back to whatever you were building: a
[build-along tutorial](tutorials.md), say, or one of the
[property tests](property-testing.md).

[A](#a) · [B](#b) · [C](#c) · [D](#d) · [E](#e) · [G](#g) · [H](#h) · [I](#i) · [J](#j) · [K](#k) · [L](#l) · [P](#p) · [Q](#q) · [R](#r) · [S](#s) · [T](#t) · [V](#v) · [W](#w) · [X](#x)

## A {#a}

### Acknowledgement {#acknowledgement}

A short "got it" reply, so the sender knows something arrived safely and doesn't need to send it again.

*Like signing for a parcel so the courier knows it was delivered.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/tcp/), [PyNet](https://robcox2910.github.io/pynet/concepts/tcp/), [PyMQ](https://robcox2910.github.io/pymq/concepts/leases-and-acks/).

### Aggregation {#aggregation}

Boiling lots of rows, documents or readings down to a summary, such as a count, a total, an average, the smallest or the largest.

*Like working out the class average from everyone's test marks.*

Learn more: [PyDB](https://robcox2910.github.io/pydb/concepts/aggregations/), [PyDocDB](https://robcox2910.github.io/pydoc-db/concepts/aggregation/), [PyTSDB](https://robcox2910.github.io/pytsdb/concepts/aggregation/).

### Async and await {#async-and-await}

A way to write a function that can pause with `await` while it waits for something, so the event loop can run other work in the meantime.

*Like putting a bookmark in a recipe while the oven heats up, and cooking something else.*

Learn more: [Pebble](https://robcox2910.github.io/pebble-lang/concepts/async/), [PyNet](https://robcox2910.github.io/pynet/concepts/tasks-and-await/), [PyWeb](https://robcox2910.github.io/pyweb/concepts/async-server/).

### Atomic {#atomic}

Done all at once or not at all, so nobody ever sees it half finished, even when threads collide or the power goes off.

*Like a swap of trading cards that either fully happens or doesn't happen at all.*

Learn more: [PyKV](https://robcox2910.github.io/pykv/concepts/counters/), [PyDB](https://robcox2910.github.io/pydb/concepts/transactions/), [PyTSDB](https://robcox2910.github.io/pytsdb/concepts/saving-safely/).

## B {#b}

### Backoff {#backoff}

Waiting a little longer after each failed try before trying again, often doubling the wait, so something broken isn't swamped with attempts.

*Like knocking on a door again, but waiting a bit longer each time.*

Learn more: [PyNet](https://robcox2910.github.io/pynet/concepts/reconnecting/), [PyMQ](https://robcox2910.github.io/pymq/concepts/retries-and-delays/), [PyScheduler](https://robcox2910.github.io/pyscheduler/concepts/retries-and-backoff/).

### Base64 {#base64}

A way of writing any bytes, even a picture, using only 64 safe text characters, so it can travel through places that only accept text.

*Like describing a picture in words so it fits in a letter.*

Learn more: [PyNet](https://robcox2910.github.io/pynet/concepts/base64/), [PyOS](https://robcox2910.github.io/py-os/concepts/filesystem/).

### Bit {#bit}

The smallest piece of computer data, a single 0 or 1. Eight bits make a byte, enough to store one English letter.

*Like a light switch that is either off or on.*

Learn more: [PyCPU](https://robcox2910.github.io/pycpu/concepts/bits-and-binary/), [PyCrypt](https://robcox2910.github.io/pycrypt/concepts/xor/).

### Bytecode {#bytecode}

A list of simple numbered instructions that a compiler makes from a program, ready for a virtual machine to follow one at a time.

*Like a recipe rewritten as short numbered steps.*

Learn more: [Pebble](https://robcox2910.github.io/pebble-lang/concepts/compiler/), [PyCPU](https://robcox2910.github.io/pycpu/concepts/from-pebble-to-machine-code/).

## C {#c}

### Checksum {#checksum}

A number worked out from some data and kept alongside it, so you can work it out again later and spot if the data was damaged.

*Like counting the sweets in a bag before and after it goes through the post.*

Learn more: [PyNet](https://robcox2910.github.io/pynet/tutorial/), [PyDB](https://robcox2910.github.io/pydb/concepts/torn-writes/).

### Client and server {#client-and-server}

A server is a program that waits for others to connect and answers them; a client is the program that connects and asks.

*Like a customer phoning a pizza shop to order.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/devices-and-networking/), [PyNet](https://robcox2910.github.io/pynet/concepts/streams/), [PyWeb](https://robcox2910.github.io/pyweb/concepts/server/).

### Compaction {#compaction}

Tidying saved data by rewriting it without the old, deleted or expired bits, so it takes less space and loads faster without changing any answer.

*Like copying a messy notebook into a fresh one, leaving out everything crossed out.*

Learn more: [PyKV](https://robcox2910.github.io/pykv/tutorial/), [PyColDB](https://robcox2910.github.io/pycoldb/concepts/compaction/).

### Compiler {#compiler}

A program that translates code people write into simpler instructions a machine can follow, such as Pebble into bytecode or into PyCPU's machine code.

*Like a translator turning a story into another language.*

Learn more: [Pebble](https://robcox2910.github.io/pebble-lang/concepts/compiler/), [PyCPU](https://robcox2910.github.io/pycpu/concepts/from-pebble-to-machine-code/).

### Cookie {#cookie}

A small note a website asks your browser to keep and send back on every visit, so the site can remember who you are between pages.

*Like a festival wristband you show at every gate.*

Learn more: [PyWeb](https://robcox2910.github.io/pyweb/concepts/cookies-and-sessions/), [PyScheduler](https://robcox2910.github.io/pyscheduler/concepts/http-api/).

### Crash recovery {#crash-recovery}

Getting a program back to a sensible state after it stopped suddenly, usually by reading back the notes it wrote down before the crash.

*Like reading the babysitter's notes when you get home to see what happened.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/filesystem/), [PyDB](https://robcox2910.github.io/pydb/concepts/crash-recovery/), [PyScheduler](https://robcox2910.github.io/pyscheduler/concepts/recovery-and-catch-up/).

## D {#d}

### Dead letter queue {#dead-letter-queue}

A separate place where messages or alerts that keep failing are put aside, so someone can look at them and try again instead of losing them.

*Like the post office's returned-mail shelf.*

Learn more: [PyMQ](https://robcox2910.github.io/pymq/concepts/dead-letter/), [PyScheduler](https://robcox2910.github.io/pyscheduler/concepts/routing-alerts/).

### DNS {#dns}

The Domain Name System, which turns a name like example.com into the numbered address computers use to find each other.

*Like a phone book that turns a name into a phone number.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/devices-and-networking/), [PyNet](https://robcox2910.github.io/pynet/concepts/dns/).

## E {#e}

### Embedding {#embedding}

A list of numbers standing for a token, word or picture, chosen so that things with similar meanings get similar numbers.

*Like giving every word its own spot on a map of meaning.*

Learn more: [PyVecDB](https://robcox2910.github.io/pyvecdb/), [PyLLM](https://robcox2910.github.io/pyllm/concepts/embeddings/).

### Encryption {#encryption}

Scrambling a message with a key so that only someone with the right key can unscramble it and read it.

*Like a secret decoder ring.*

Learn more: [PyCrypt](https://robcox2910.github.io/pycrypt/concepts/caesar/), [PyNet](https://robcox2910.github.io/pynet/concepts/tls/).

### Event loop {#event-loop}

One loop that keeps a list of waiting jobs and runs each a little whenever it is ready, so one program can look after many things at once.

*Like one waiter looking after lots of restaurant tables.*

Learn more: [Pebble](https://robcox2910.github.io/pebble-lang/concepts/async/), [PyNet](https://robcox2910.github.io/pynet/concepts/event-loop/), [PyWeb](https://robcox2910.github.io/pyweb/concepts/async-server/).

## G {#g}

### Graph {#graph}

A set of dots, called nodes, joined by lines, called edges, showing how things connect, such as friends who know each other or jobs that wait for others.

*Like a map of who knows whom at a party.*

Learn more: [PyGraphDB](https://robcox2910.github.io/pygraphdb/concepts/nodes/), [PyScheduler](https://robcox2910.github.io/pyscheduler/concepts/graph-layout/).

## H {#h}

### Hash {#hash}

A short fingerprint worked out from any data. The same data always gives the same hash, and the smallest change gives a completely different one.

*Like a fingerprint that identifies a person without showing what they look like.*

Learn more: [PyCrypt](https://robcox2910.github.io/pycrypt/concepts/hashing/), [PyWeb](https://robcox2910.github.io/pyweb/concepts/passwords/), [PyGit](https://robcox2910.github.io/pygit/concepts/hashing/).

### Heartbeat {#heartbeat}

A small "still here" message sent at regular times, so the other side can notice when a connection or helper has gone quiet.

*Like checking in on a walkie-talkie every few minutes.*

Learn more: [PyNet](https://robcox2910.github.io/pynet/concepts/heartbeats-and-reconnect/), [PyScheduler](https://robcox2910.github.io/pyscheduler/concepts/heartbeats/).

### HMAC {#hmac}

A hash mixed with a secret key and sent with a message, so the receiver can check the message wasn't changed and came from someone with the key.

*Like a wax seal only the sender's ring can make.*

Learn more: [PyCrypt](https://robcox2910.github.io/pycrypt/concepts/hmac/), [PyScheduler](https://robcox2910.github.io/pyscheduler/concepts/signed-messages/).

### HTTP {#http}

The rules browsers and web servers use to talk. The browser sends a request, like GET /about, and the server sends back a response.

*Like writing a letter in a set format and getting a reply.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/devices-and-networking/), [PyNet](https://robcox2910.github.io/pynet/concepts/http-client/), [PyWeb](https://robcox2910.github.io/pyweb/concepts/requests/).

## I {#i}

### Idempotent {#idempotent}

Safe to do more than once. Doing it twice leaves things exactly as doing it once, so a repeat after a hiccup does no harm.

*Like pressing a lift button that is already lit.*

Learn more: [Pebble](https://robcox2910.github.io/pebble-lang/concepts/formatter/), [PyDB](https://robcox2910.github.io/pydb/concepts/outbox/), [PyMQ](https://robcox2910.github.io/pymq/concepts/idempotency/).

### Index {#index}

An extra lookup list that says where things are kept, so a search can jump straight to them instead of checking every single item.

*Like the index at the back of a book.*

Learn more: [PyDB](https://robcox2910.github.io/pydb/concepts/indexes/), [PyDocDB](https://robcox2910.github.io/pydoc-db/concepts/indexing/), [PySearch](https://robcox2910.github.io/pysearch/concepts/inverted-index/).

## J {#j}

### Journal {#journal}

A diary file where a program writes down each change before making it, so after a crash it can read the diary back and finish or drop the work.

*Like writing your plan in a notebook before you start, in case you're interrupted.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/filesystem/), [PyDB](https://robcox2910.github.io/pydb/concepts/journal/).

### JSON {#json}

A plain-text way of writing data, with curly brackets for named values and square brackets for lists, that almost every programming language can read.

*Like a form that any computer knows how to fill in and read.*

Learn more: [PyDB](https://robcox2910.github.io/pydb/concepts/serializer/), [PyKV](https://robcox2910.github.io/pykv/concepts/persistence/), [PyNet](https://robcox2910.github.io/pynet/concepts/json-client/).

## K {#k}

### Key-value pair {#key-value-pair}

A name, called the key, joined to the information stored under it, called the value, so you can find the value by its name.

*Like a name in a phone book and the number next to it.*

Learn more: [Pebble](https://robcox2910.github.io/pebble-lang/concepts/dicts/), [PyKV](https://robcox2910.github.io/pykv/concepts/basics/).

## L {#l}

### Lock {#lock}

A key that only one thread can hold at a time, so only one of them changes shared data at once while the others wait their turn.

*Like the single key to a shared bathroom.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/synchronization/), [PyDB](https://robcox2910.github.io/pydb/concepts/locks-and-threads/), [PyNet](https://robcox2910.github.io/pynet/concepts/sync-primitives/).

## P {#p}

### Packet {#packet}

A small parcel of data sent across a network, with addresses and other labels on the outside so it can find its way and be checked.

*Like an envelope in the post.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/inter-machine-networking/), [PyNet](https://robcox2910.github.io/pynet/concepts/tcp/).

### Parser {#parser}

The part of a program that reads text, such as code, SQL or a search, and works out its structure, often building a tree from it.

*Like working out which words in a sentence are the nouns and the verbs.*

Learn more: [Pebble](https://robcox2910.github.io/pebble-lang/concepts/parser/), [PyDB](https://robcox2910.github.io/pydb/concepts/sql-parser/), [PySearch](https://robcox2910.github.io/pysearch/concepts/query-parser/).

### Persistence {#persistence}

Saving data to a file so it is still there after the program stops and starts again.

*Like saving your game before switching off the console.*

Learn more: [PyKV](https://robcox2910.github.io/pykv/concepts/persistence/), [PyDocDB](https://robcox2910.github.io/pydoc-db/concepts/persistence/), [PyGraphDB](https://robcox2910.github.io/pygraphdb/concepts/persistence/).

### Port {#port}

A numbered door on a computer that network connections are made to, so one computer can run several servers at once.

*Like a flat number in a big block of flats.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/devices-and-networking/), [PyNet](https://robcox2910.github.io/pynet/concepts/streams/), [PyWeb](https://robcox2910.github.io/pyweb/concepts/server/).

### Process {#process}

A program that is running, with its own memory, which the operating system gives turns on the CPU.

*Like a pupil waiting for a turn at the whiteboard.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/processes/), [PyNet](https://robcox2910.github.io/pynet/concepts/subprocesses/).

### Property-based testing {#property-based-testing}

Testing by stating a rule that must always be true, then letting a library called Hypothesis try lots of made-up inputs to find one that breaks it.

*Like a mischievous tester pressing every button on a vending machine all night.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/property-testing/), [Pebble](https://robcox2910.github.io/pebble-lang/property-testing/), [PyDB](https://robcox2910.github.io/pydb/property-testing/).

### Publish/subscribe {#publish-subscribe}

Sending messages to a topic rather than to a person, so every subscriber to that topic gets a copy without the sender knowing who they are.

*Like a newsletter that goes to everyone who signed up.*

Learn more: [PyWeb](https://robcox2910.github.io/pyweb/concepts/server-sent-events/), [PyMQ](https://robcox2910.github.io/pymq/concepts/pubsub/).

## Q {#q}

### Query {#query}

A question you ask a database, such as "which cards are rare?", written so the database can find exactly the matching data.

*Like asking a librarian for every book by one author.*

Learn more: [PyDB](https://robcox2910.github.io/pydb/concepts/query-engine/), [PyDocDB](https://robcox2910.github.io/pydoc-db/concepts/queries/), [PyGraphDB](https://robcox2910.github.io/pygraphdb/concepts/queries/), [PyTSDB](https://robcox2910.github.io/pytsdb/concepts/queries/).

### Queue {#queue}

A line where things wait their turn, first in, first out, so the first thing added is the first one taken off.

*Like a queue at the bakery counter.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/processes/), [PyNet](https://robcox2910.github.io/pynet/concepts/sync-primitives/), [PyMQ](https://robcox2910.github.io/pymq/concepts/queues/).

## R {#r}

### Race condition {#race-condition}

A bug where the answer depends on which of two threads gets there first, such as both reading a counter before either writes it back.

*Like two people grabbing the last biscuit at the same moment.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/synchronization/), [PyKV](https://robcox2910.github.io/pykv/concepts/counters/).

### REPL {#repl}

Short for Read-Eval-Print Loop, a prompt where you type one line, the program runs it, prints the answer and waits for the next line.

*Like chatting with the computer one line at a time.*

Learn more: [Pebble](https://robcox2910.github.io/pebble-lang/concepts/repl/), [PyDB](https://robcox2910.github.io/pydb/concepts/repl/).

### Retry {#retry}

Trying a failed job or message again, usually a set number of times and after a wait, in case the problem was only temporary.

*Like pressing snooze and getting up on the next ring.*

Learn more: [PyMQ](https://robcox2910.github.io/pymq/concepts/retries-and-delays/), [PyScheduler](https://robcox2910.github.io/pyscheduler/concepts/retries-and-backoff/).

## S {#s}

### Schema {#schema}

The fixed list of fields every record must have, with the type of each, such as a name that is text and an age that is a number.

*Like a blank card template every trading card must follow.*

Learn more: [PyDB](https://robcox2910.github.io/pydb/concepts/schema/), [PyDocDB](https://robcox2910.github.io/pydoc-db/).

### Serialisation {#serialisation}

Turning data in a program's memory into text or bytes, such as JSON, so it can be saved or sent, and turning it back again later.

*Like photographing a filing cabinet so you can rebuild it somewhere else.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/filesystem/), [PyDB](https://robcox2910.github.io/pydb/concepts/serializer/), [PyKV](https://robcox2910.github.io/pykv/concepts/types/).

### Socket {#socket}

One end of a network connection, which a program writes to and reads from to talk to another program, often on another computer.

*Like one of the two phones in a phone call.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/devices-and-networking/), [PyNet](https://robcox2910.github.io/pynet/concepts/streams/), [PyWeb](https://robcox2910.github.io/pyweb/concepts/server/).

### Stack {#stack}

A pile where you only ever add or take away the top item, last in, first out. Programs use one to keep track of values and function calls.

*Like a pile of plates.*

Learn more: [Pebble](https://robcox2910.github.io/pebble-lang/concepts/vm/), [PyCPU](https://robcox2910.github.io/pycpu/concepts/the-stack/).

## T {#t}

### TCP {#tcp}

The internet's rules for reliable delivery. Data is cut into numbered packets, each one is acknowledged, and lost ones are sent again, so everything arrives in order.

*Like registered post, where every parcel needs a signature.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/tcp/), [PyNet](https://robcox2910.github.io/pynet/concepts/tcp/).

### Template {#template}

A page or message with blanks in it, which a program fills in with real data each time it is used.

*Like a form letter with gaps for the name and date.*

Learn more: [PyWeb](https://robcox2910.github.io/pyweb/concepts/templates/), [PyScheduler](https://robcox2910.github.io/pyscheduler/concepts/templates/).

### Thread {#thread}

One line of work inside a program. A program can run several threads at once, and they all share the same memory.

*Like several cooks working in one kitchen.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/synchronization/), [PyNet](https://robcox2910.github.io/pynet/concepts/threads/), [PyWeb](https://robcox2910.github.io/pyweb/concepts/handlers-and-threads/).

### Timeout {#timeout}

A time limit. If something takes longer than this, the program stops waiting and gives up, cancels it or tries something else.

*Like a referee blowing the whistle when time runs out.*

Learn more: [PyNet](https://robcox2910.github.io/pynet/concepts/cancellation-and-timeouts/), [PyWeb](https://robcox2910.github.io/pyweb/concepts/limits-and-timeouts/), [PyScheduler](https://robcox2910.github.io/pyscheduler/concepts/retries-and-backoff/).

### Timestamp {#timestamp}

A note of exactly when something happened or was written, stored with a piece of data.

*Like the date stamp on a letter.*

Learn more: [PyDB](https://robcox2910.github.io/pydb/concepts/dates-and-times/), [PyTSDB](https://robcox2910.github.io/pytsdb/concepts/datapoints/), [PyColDB](https://robcox2910.github.io/pycoldb/concepts/columns/).

### Token {#token}

One of the small pieces text is cut into before a program works on it, such as a word, a number, a symbol or a single letter.

*Like snapping a sentence into Lego bricks.*

Learn more: [Pebble](https://robcox2910.github.io/pebble-lang/concepts/tokens/), [PySearch](https://robcox2910.github.io/pysearch/concepts/tokenizer/), [PyLLM](https://robcox2910.github.io/pyllm/concepts/tokens/).

### Tombstone {#tombstone}

A note saying "this was deleted", written instead of rubbing the data out at once, so the deletion is remembered and older copies can't bring it back.

*Like crossing something out instead of erasing it.*

Learn more: [PyKV](https://robcox2910.github.io/pykv/tutorial/), [PyColDB](https://robcox2910.github.io/pycoldb/concepts/tombstones/).

### Transaction {#transaction}

A group of changes that all happen together or not at all, finished with a commit or cancelled with a rollback.

*Like a card trade that is either completed or called off.*

Learn more: [PyOS](https://robcox2910.github.io/py-os/concepts/filesystem/), [PyDB](https://robcox2910.github.io/pydb/concepts/transactions/).

### TTL (time to live) {#ttl-time-to-live}

How long a piece of data is kept before it expires and is treated as gone.

*Like the use-by date on a pint of milk.*

Learn more: [PyKV](https://robcox2910.github.io/pykv/concepts/ttl/), [PyColDB](https://robcox2910.github.io/pycoldb/concepts/ttl/), [PyMQ](https://robcox2910.github.io/pymq/concepts/retries-and-delays/).

## V {#v}

### Vector {#vector}

A list of numbers, like coordinates on a map, describing where something sits so a computer can measure how close two things are.

*Like the grid reference of a spot on a treasure map.*

Learn more: [PyVecDB](https://robcox2910.github.io/pyvecdb/concepts/vectors/), [PyLLM](https://robcox2910.github.io/pyllm/concepts/embeddings/).

### Virtual machine {#virtual-machine}

A program that pretends to be a simple computer, reading bytecode instructions one at a time and doing what each one says.

*Like a cook following a recipe card line by line.*

Learn more: [Pebble](https://robcox2910.github.io/pebble-lang/concepts/vm/), [PyCPU](https://robcox2910.github.io/pycpu/concepts/from-pebble-to-machine-code/).

## W {#w}

### WebSocket {#websocket}

A connection that starts as an ordinary web request and then stays open, so the browser and the server can both send messages whenever they like.

*Like a phone call instead of swapping letters.*

Learn more: [PyNet](https://robcox2910.github.io/pynet/concepts/websocket/), [PyWeb](https://robcox2910.github.io/pyweb/concepts/websockets-in-pyweb/).

## X {#x}

### XOR {#xor}

Short for "exclusive or", a rule that gives 1 when two bits differ and 0 when they match. Doing it twice with the same key undoes it.

*Like flipping a light switch, then flipping it back.*

Learn more: [PyCrypt](https://robcox2910.github.io/pycrypt/concepts/xor/), [PyCPU](https://robcox2910.github.io/pycpu/concepts/gates/).
