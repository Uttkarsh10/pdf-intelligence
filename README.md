# PDF Intelligence: Chat with Your Documents

A learning project: a RAG (retrieval-augmented generation) app, built step by step, that answers questions about PDFs and cites where each answer came from.

## Progress

- [x] 1. Environment setup
- [x] 2. PDF text extraction
- [x] 3. Chunking
- [ ] 4. Embeddings
- [ ] 5. Vector database (FAISS)
- [ ] 6. LLM integration (Groq)
- [ ] 7. Full RAG pipeline with source citations
- [ ] 8. Evaluation

## The pipeline

PDF -> text -> chunks -> embeddings -> vector search -> relevant chunks + question -> LLM -> answer with page numbers

## How I am learning

For each step:

1. Learn the idea and explain it in two lines in my own words.
2. Write the code myself. Looking up syntax is fine.
3. Inspect the output (text, chunks, vector shapes, search results).
4. Break it on purpose (for example, chunk size 100, then 5000).
5. Get the code reviewed before moving on.

Skip LangChain for now; learn it after understanding what it hides.

## Setup (Mac, zsh)

```bash
mkdir -p data src              # run inside the project folder (pdf-intelligence)
python3 -m venv .venv          # create a virtual environment (once)
source .venv/bin/activate      # activate it (every new terminal)
pip install pymupdf sentence-transformers faiss-cpu groq python-dotenv numpy
pip freeze > requirements.txt
```

Check the install:

```bash
python -c "import pymupdf, sentence_transformers, faiss, groq, dotenv; print('all OK')"
```

API key (create one at https://console.groq.com):

```bash
echo 'GROQ_API_KEY=paste-your-key-here' > .env
printf '.env\n.venv/\ndata/\n' > .gitignore
```

Never commit the API key or private PDFs.

## Project structure

```
pdf-intelligence/
├── .venv/              # project's packages (not committed)
├── data/               # input PDFs (not committed)
├── src/
│   ├── extract.py      # extraction + chunking
│   └── practice.py     # small experiments
├── .env                # API key (not committed)
├── .gitignore
├── requirements.txt
└── README.md
```

## Dependencies

| Package | Import name | Purpose | Step |
|---|---|---|---|
| pymupdf | `pymupdf` | Read PDFs, page by page | 2 |
| sentence-transformers | `sentence_transformers` | Create embeddings locally | 4 |
| numpy | `numpy` | Work with vectors | 4 |
| faiss-cpu | `faiss` | Find the closest vectors | 5 |
| groq | `groq` | Call the LLM | 6 |
| python-dotenv | `dotenv` | Load the key from `.env` | 6 |

Chunking needs no package.

**Alternatives**

- `pypdf` instead of `pymupdf`: pure Python with a permissive license. PyMuPDF usually extracts better, but is AGPL or paid commercial.
- `fastembed` instead of `sentence-transformers`: much lighter. sentence-transformers installs PyTorch, but offers more models and is common in tutorials.

## Concepts

### Text extraction

`pymupdf.open(path)` opens a PDF and `page.get_text()` returns a page's text. Scanned PDFs may give no text, and columns or tables can come out jumbled. Always read the extracted text, because bad extraction leads to bad answers.

### Chunking

Cutting long text into smaller pieces.

Why:

- Search is sharper when a piece covers one topic.
- The LLM reads only the relevant parts, which saves tokens.
- Embedding models have an input size limit.

**Chunk size** is the length of each piece. **Overlap** is the number of characters repeated from the previous piece, so text at a cut keeps some context. Too small loses meaning; too large mixes topics. Test to find good values.

Practice:

```python
text = "MACHINELEARNING"
size = 6
overlap = 2

for start in range(0, len(text), size - overlap):
    print(start, text[start:start + size])
```

Output:

```
0 MACHIN
4 INELEA
8 EARNIN
12 ING
```

- `range(begin, stop, step)` gives the start positions: 0, 4, 8, 12. `stop` is not included.
- `text[start:start + size]` takes `size` characters. Going past the end is not an error.
- `step = size - overlap`, so overlap must be smaller than size.

## Current code: `src/extract.py`

```python
from pathlib import Path

import pymupdf

CHUNK_SIZE = 300      # characters per chunk
OVERLAP = 50          # characters repeated from the previous chunk

chunks = []           # collects every chunk

for path in Path("data").glob("*.pdf"):
    print(path.name)
    doc = pymupdf.open(path)
    print(len(doc))

    for number, page in enumerate(doc, start=1):
        text = page.get_text()
        print(f"--- Page {number} ---")
        print(text[:100])

        # cut this page into overlapping pieces
        for start in range(0, len(text), CHUNK_SIZE - OVERLAP):
            piece = text[start:start + CHUNK_SIZE]
            chunks.append({"file": path.name, "page": number, "text": piece})

print(len(chunks), "chunks")
for chunk in chunks[:3]:
    print(chunk)
```

Run from the project folder: `python src/extract.py`

The three nested loops are: files -> pages -> chunks.

## Questions I asked

**Why are there two folders, `data` and `src`?**
`data` holds input PDFs and `src` holds code. It keeps them apart and makes private files easy to exclude from Git.

**Does `mkdir -p a b` work on a Mac?**
Yes. It creates both folders, plus any missing parent folders.

**Does `pip freeze -r requirements.txt` save the packages?**
No. `pip freeze > requirements.txt` saves. `pip install -r requirements.txt` installs from the file.

**Does `requirements.txt` update itself?**
No. Run `pip freeze > requirements.txt` again after installing something.

**Why does `pip freeze` list so many packages?**
It includes dependencies of dependencies (for example, sentence-transformers brings torch and transformers). `pip list --not-required` shows packages nothing else depends on. `pip show <name>` shows what a package needs.

**Can uv work with pip?**
Yes: `uv pip install` behaves like pip but is faster, and does not record anything automatically. `uv add` records packages in `pyproject.toml`. Use one style per project. For now, plain pip.

**Why create a separate `pages` list? Why not chunk inside the loop?**
Chunking inside the loop is fine. Only a `chunks` list is needed, because loop variables are overwritten and embeddings need all chunks. Chunking per page gives each chunk one page number, but splits sentences that cross pages.

**Should I test with my resume?**
Later. It is too short to test search well, its layout may extract badly, and it is personal data. In step 6, retrieved text is sent to Groq.

**Should I use ready-made code or write my own?**
Write my own, and use ready code only to compare.

## Errors I hit

| Error | Cause | Fix |
|---|---|---|
| `zsh: command not found: python` | macOS has `python3` | Use `python3`, or activate `.venv` |
| `zsh: command not found: pip` | `.venv` not active | `source .venv/bin/activate` |
| `pthon` / `pymupf` | Typos | `python` / `pymupdf` |

## Free LLM options

Checked late December 2026. Free limits change often, so check each provider's site.

- **Groq** (https://console.groq.com): GPT-OSS and Qwen models. Recent reports say 10 requests/minute and 100/day, but sources disagree.
- **Google Gemini** (https://aistudio.google.com): Flash models and embeddings. Free-tier content is used to improve Google's products.
- **OpenRouter** (https://openrouter.ai): models ending in `:free`; about 20 requests/minute and 50/day without buying credits.
- **Ollama** (https://ollama.com): runs models locally, but needs installing. I chose not to use it.
- **Grok** (xAI) is different from **Groq**, and its API is prepaid.

## Test data

`bluefern_handbook.pdf`: a made-up 4-page handbook.

| Question | Expected answer | Page |
|---|---|---|
| How many paid leave days do employees get? | 24 | 2 |
| Where is the head office? | Pune | 1 |
| What is the learning budget? | 40,000 rupees | 4 |
| What is the parental leave policy? | Not in the document | none |

## Next: embeddings (step 4)

Turn each chunk into a list of numbers that captures its meaning, so that text with similar meaning gets similar vectors.