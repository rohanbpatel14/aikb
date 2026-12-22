# Changelog

## Unreleased

**Fixed**
- Claude Code replies were mostly missing from the index. Claude Code writes one reply as several transcript lines that share a message ID, and only the first line was stored, often the thinking and not the answer. Every line is now stored. Run `aikb index` once with `--reindex` on an existing index to add the lost text; saved topic packs keep working.

## 0.2.0

**Added**
- `aikb coverage <index>`: every conversation that no topic claims as a high- or medium-confidence match (directly or through one of its messages), counted by month, with suggested terms for the next topic. Suggestions must be at least twice as common in the leftovers as in claimed conversations, so everyday words are filtered out.
- CI on GitHub Actions: Python 3.10, 3.12 and 3.13 on Ubuntu, plus 3.13 on macOS. (Ubuntu runners no longer ship 3.9; it still works and was tested locally on macOS's system Python 3.9.)
- Tests for coverage, timeline, and the matching rules topic packs depend on (whole-word short terms, fuzzy long terms, confidence buckets, term suggestions).

**Fixed**
- Indexing a folder that lives under a directory the noise filter ignores (for example `/tmp/...` on Linux, or `~/build/exports`) silently indexed nothing. Noise rules now apply only below the folder being indexed. The new CI caught this on its first Linux run.

**Changed**
- `aikb timeline` now shows the whole history by default; it used to stop silently at 300 entries. `--limit N` still caps it.
- Term suggestions strip sentence punctuation ("expected." becomes "expected") and keep dotted names like `node.js`.

## 0.1.0

First release: scan, index, search, topic packs (create, review, terms, export) and timeline across Claude, Claude Code, Codex, Cursor, Gemini and generic files.
