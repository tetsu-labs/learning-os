import sqlite3
from contextlib import closing
import pytest
from core.storage.store import LearningStore
from core.storage.transfer import import_cards, snapshot
from core.models.learning_event import LearningEvent
from backend.app.db import SCHEMA

def setup_store(path):
    with closing(sqlite3.connect(path)) as c, c:
        c.executescript(SCHEMA)
    store=LearningStore(path)
    store.initialize()
    return store

def test_import_duplicates_and_atomicity(tmp_path):
    store=setup_store(tmp_path/"live.db")
    assert import_cards(store,"name,definition\nOSPF,Original\n", "ccna")=={"inserted":1,"skipped":0}
    assert import_cards(store,"Front\tBack\nospf\tChanged\nBGP\tRouting\n","ccna","\t")=={"inserted":1,"skipped":1}
    with pytest.raises(ValueError):
        import_cards(store,"name,definition\nNew,Valid\nBroken,\n")
    assert {c.name:c.definition for c in store.concepts()}=={"OSPF":"Original","BGP":"Routing"}

def test_snapshot_and_restore(tmp_path):
    live=tmp_path/"live.db"
    store=setup_store(live)
    import_cards(store,"Front,Back\nOSPF,Routing\n","ccna")
    cid=store.concepts()[0].concept_id
    store.record(LearningEvent(cid,"manual","recall_failure"))
    backup=tmp_path/"backup.db"
    restored=tmp_path/"restored.db"
    snapshot(live,backup)
    import_cards(store,"Front,Back\nBGP,Routing\n","ccna")
    snapshot(backup,restored)
    cards=LearningStore(restored).concepts()
    assert len(cards)==1 and cards[0].recall_failure==1
    with pytest.raises(FileExistsError):
        snapshot(live,backup)
    assert len(LearningStore(backup).concepts())==1

def test_invalid_snapshot(tmp_path):
    bad=tmp_path/"bad.db"
    bad.write_bytes(b"not a database")
    target=tmp_path/"target.db"
    with pytest.raises(sqlite3.DatabaseError):
        snapshot(bad,target)
    assert not target.exists()
