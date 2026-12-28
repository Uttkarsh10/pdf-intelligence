from pathlib import Path
import pymupdf

pages = []

for path in Path("data").glob("*.pdf"):
    print(path.name)
    doc = pymupdf.open(path)        # open the PDF
    # print(len(doc))                 # number of pages

    for number, page in enumerate(doc, start=1):
        text = page.get_text()      # all the text on this page
        # print(f"--- Page {number} ---")
        # print(text)           # first 100 characters

        # NEW: save this page (same indentation as the print above)
        pages.append({"file": path.name, "page": number, "text": text})
    

print(len(pages), "pages saved")                # NEW: no indentation
print(pages[0])                                 # NEW