from uc_discovery.normalise import clean_text, content_hash, stable_id

def test_clean_text():
    assert clean_text("  hi\\n there ") == "hi there"

def test_hash_stable():
    assert content_hash("reddit","Hello") == content_hash("reddit"," hello ")

def test_id_stable():
    assert stable_id("x","https://example.com/a/","body") == stable_id("x","https://example.com/a","body")
