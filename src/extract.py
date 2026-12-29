from pathlib import Path
import pymupdf

# pages = []

#chunking parameters
CHUNK_SIZE = 300      # NEW: characters per chunk
OVERLAP = 50          # NEW: characters repeated from the previous chunk

chunks = []           # NEW: collects every chunk

for path in Path("data").glob("*.pdf"):
    print(path.name)
    doc = pymupdf.open(path)        # open the PDF
    # print(len(doc))                 # number of pages

    for number, page in enumerate(doc, start=1):
        text = page.get_text()      # all the text on this page
        # print(f"--- Page {number} ---")
        # print(text)           # first 100 characters

        # ave this page (same indentation as the print above)
        # pages.append({"file": path.name, "page": number, "text": text})

        #Chunking the text
        for i in range(0,len(text), CHUNK_SIZE - OVERLAP):
            chunk = text[i:i + CHUNK_SIZE]
            chunks.append({"file": path.name, "page": number, "chunk": chunk})

print(len(chunks), "chunks saved")                # NEW: no indentation
print(chunks)                                 # NEW