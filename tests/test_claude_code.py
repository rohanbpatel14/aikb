"""Claude Code writes one reply as several transcript lines that share `message.id`.

Each line has its own `uuid` and carries one piece (thinking, text, or a tool
call). Every piece must reach the index.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aikb.db import Index, fts_and_query
from aikb.indexer import build_index

PREFIX = "claude-code:sess"


def _line(role, block, *, uuid=None, message_id=None):
    message = {"role": role, "content": [block]}
    if message_id:
        message["id"] = message_id
    obj = {"type": role, "timestamp": "2026-01-02T00:00:00Z", "message": message}
    if uuid:
        obj["uuid"] = uuid
    return obj


def _text(text):
    return {"type": "text", "text": text}


SPLIT_REPLY = [
    _line("user", _text("How do I price the quote?"), uuid="u1"),
    _line("assistant", {"type": "thinking", "thinking": "Consider the tax first."},
          uuid="a1", message_id="msg_1"),
    _line("assistant", _text("Use a state machine for the quotation."),
          uuid="a2", message_id="msg_1"),
    _line("assistant", {"type": "tool_use", "name": "Read", "input": {"file": "quote.py"}},
          uuid="a3", message_id="msg_1"),
]


def _write(home, lines):
    project = os.path.join(home, ".claude", "projects", "demo")
    os.makedirs(project, exist_ok=True)
    with open(os.path.join(project, "sess.jsonl"), "w", encoding="utf-8") as f:
        f.writelines(json.dumps(line) + "\n" for line in lines)
    return os.path.join(home, ".claude")


def _messages(index_dir):
    with Index(index_dir).open() as idx:
        return {r["record_id"]: r["text"] for r in idx.iter_records() if r["kind"] == "message"}


def test_every_piece_of_a_split_reply_is_searchable():
    with tempfile.TemporaryDirectory() as tmp:
        root, out = _write(tmp, SPLIT_REPLY), os.path.join(tmp, "idx")
        build_index(out, [root])
        with Index(out).open() as idx:
            hits = idx.search(fts_and_query(["state", "machine"]))
        assert len(hits) == 1, "the written answer was dropped from the index"
        assert len(_messages(out)) == 4


def test_the_first_piece_keeps_its_id_so_saved_reviews_still_match():
    # Topic packs store record ids. 0.2.0 stored the first piece under message.id.
    with tempfile.TemporaryDirectory() as tmp:
        root, out = _write(tmp, SPLIT_REPLY), os.path.join(tmp, "idx")
        build_index(out, [root])
        assert set(_messages(out)) == {
            f"{PREFIX}:u1", f"{PREFIX}:msg_1", f"{PREFIX}:a2", f"{PREFIX}:a3"}


def test_reindexing_an_old_index_adds_the_lost_pieces_without_duplicates():
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "idx")
        root = _write(tmp, SPLIT_REPLY[:2])   # what 0.2.0 kept: the prompt and first piece
        build_index(out, [root])
        _write(tmp, SPLIT_REPLY)
        for _ in range(2):
            build_index(out, [root], force=True)
        texts = list(_messages(out).values())
        assert len(texts) == len(set(texts)) == 4


def test_pieces_without_a_uuid_are_kept_too():
    lines = [_line("assistant", _text(t), message_id="msg_1") for t in ("alpha", "beta", "gamma")]
    with tempfile.TemporaryDirectory() as tmp:
        root, out = _write(tmp, lines), os.path.join(tmp, "idx")
        build_index(out, [root])
        assert sorted(_messages(out).values()) == ["alpha", "beta", "gamma"]
