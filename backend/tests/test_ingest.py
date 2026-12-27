from app.ingest import chunk_pages, extract_pages

def test_text_extract():
    assert "Vector" in extract_pages("notes.txt",b"Vector search works")[0]["text"]

def test_chunk_metadata_and_overlap():
    chunks=chunk_pages([{"page":4,"text":"engineering "*200}],chunk_size=100,overlap=20)
    assert len(chunks)>1 and all(c["page"]==4 for c in chunks)
