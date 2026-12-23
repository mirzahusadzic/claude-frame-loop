# Shared frame cases

These cases fix what every client of the frame file must make of one. Each is a file in and an answer out. A client that gives every answer here reads and writes frames as frame-loop does.

---

### A case

Each folder under `cases/` is one case, and a case holds one fault at most.

- **`frame.json`** holds the file's bytes, as a client may find them.
- **`expect.json`** holds `ok`, and `fault`, the words a refusal gives. A null `fault` with `ok` false means any refusal will do. `about` says what the case shows. `canon`, where it stands, is false: `canon` prints nothing and exits 1.
- **`canonical.json`** holds the text a frame taken is written back as. Where a case has none, `frame.json` is already that text.

---

### What a client answers

A client answers two commands on a file, and a case is run through both. Each prints to its output alone, with nothing on it but the answer.

- **`check <file>`** prints one line of JSON, `{"ok": true, "fault": null}` or `{"ok": false, "fault": "<words>"}`. It exits 0 where the file is taken, and 1 where not.
- **`canon <file>`** prints the canonical text, and exits 0. It exits 1, and prints nothing, where the file holds no JSON or is longer than the bound.

---

### The canonical text

A frame is written in one text, so two clients write it byte for byte alike. Its keys are sorted by code point, its indent is one space, and nothing UTF-8 holds is escaped. A newline ends it. A `split` that is null and an `open` that is an empty list, as older files hold them, are left out of it.

In Python, that is `json.dumps(frame, ensure_ascii=False, indent=1, sort_keys=True) + "\n"`.

---

### The bound

A frame file holds 131,072 bytes at most. The bound holds for the file's own bytes, which a client does not read past, and for its canonical text, which a client does not write past.

---

### Faults said word for word

Five faults are said in the same words by every client, as their cases give them.

- **«larger than 131072 bytes»** for a file or a canonical text past the bound.
- **««…» put with «…», no piece here»** for a row put with a step its plan does not hold.
- **«command «…» names «…», no piece here»** for a command naming a step its plan does not hold.
- **«the item id … names two things»** for one id given to two things of a plan.
- **««…» rests on …, nothing here»** for a rest on an id its plan does not hold.

Every other refusal is compared as a refusal alone, in words of each client's own.

---

### Changing the cases

A change to what clients must agree on starts here, as cases, before either client is changed.

- **`VERSION`** counts the cases from 1, and rises with every change to them.
- **`MANIFEST`** holds the SHA-256 of every file here but itself. `python3 tests/test_contract.py --write` writes it again, and a client that keeps a copy of the cases pins that copy by the digest of `MANIFEST`.
- **The frame's own `version`** stays 2 until the frame's form changes, and a client refuses a version it does not know.
