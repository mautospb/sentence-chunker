# sentence-chunker

Splits long notes or transcripts into overlapping chunks without cutting sentences in half.
Built for feeding local models that have a hard context limit.

## What it does

- Reads UTF-8 text from a file or stdin (`-`).
- Splits on `.`, `!`, and `?` followed by whitespace.
- Packs sentences until `--size` characters would be exceeded.
- Repeats the trailing sentences that fit inside `--overlap`.
- Prints chunks with a small header, or JSON with `--json`.

## Usage

```sh
python -m chunker notes.txt --size 1200 --overlap 150
```

```sh
python -m chunker notes.txt --size 800 --overlap 100 --json
```

`--size` must be positive. `--overlap` must be zero or larger and smaller than `--size`.
With `--overlap 0` chunks meet at sentence boundaries and do not repeat text.

## Edge cases

- Empty or whitespace-only input prints nothing.
- A single sentence longer than `--size` stays in one oversized chunk.
- Overlap is approximate: it repeats whole trailing sentences, not raw characters.
- Abbreviations like `e.g.` are treated as sentence breaks by the heuristic.
- Input is read as UTF-8; invalid bytes fail with a normal file error.

## Tests

```sh
python -m unittest discover -s tests -t . -v
```

The chunker is stdlib-only and runs on Python 3.10+.
