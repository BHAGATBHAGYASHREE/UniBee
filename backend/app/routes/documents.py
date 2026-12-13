from fastapi import APIRouter, Depends, UploadFile, Form
from ..models.db import db, FAQ
from ..security.guards import admin
from ..services.search import (
    Document,
    Metadata,
    process,
    index,
    lock,
    extract,
    validate,
    HTTPException,
    Path,
)
from ..schemas import Entry

router = APIRouter(dependencies=[Depends(admin)])


def lookup(s, i):
    d = s.get(Document, i)
    if not d:
        raise HTTPException(404, "Document not found")
    return d


def add(s, title, category, pages, sample=False, filename="Manual FAQ", size=None):
    validate(title + " " + category, pages)
    d = Document(title=title, category=category, pages=pages, sample=sample)
    s.add(d)
    s.flush()
    s.add(
        Metadata(
            document=d.id, filename=filename, size=size or len(" ".join(pages).encode())
        )
    )
    if filename == "Manual FAQ":
        s.add(FAQ(document=d.id, question=title, answer=pages[0]))
    process(s, d)
    return d


@router.post("/upload")
def upload(
    file: UploadFile,
    category: str = Form(..., min_length=1, max_length=80),
    s=Depends(db),
):
    name = Path(file.filename or "").name
    data = file.file.read(5000001)
    return add(s, name, category, extract(name, data), filename=name, size=len(data))


@router.post("/faqs")
def faq(entry: Entry, s=Depends(db)):
    return add(s, entry.title, entry.category, [entry.body])


@router.get("/documents")
def docs(q: str = "", s=Depends(db)):
    return [
        dict(document=d, metadata=m)
        for d, m in s.query(Document, Metadata).join(Metadata).all()
        if q.lower() in str((d.title, d.pages, d.category)).lower()
    ]


@router.put("/documents/{i}")
@router.put("/faqs/{i}")
def edit(i: int, e: Entry, s=Depends(db)):
    d = lookup(s, i)
    pages = e.body.split("\f")
    validate(e.title + " " + e.category, pages)
    d.title, d.category, d.pages = e.title, e.category, pages
    s.query(FAQ).filter_by(document=i).update({"question": e.title, "answer": e.body})
    process(s, d)
    return d


@router.post("/documents/{i}/index")
def rebuild(i: int, s=Depends(db)):
    d = lookup(s, i)
    process(s, d)
    return d


@router.delete("/documents/{i}")
@router.delete("/faqs/{i}")
def delete(i: int, s=Depends(db)):
    with lock:
        d = lookup(s, i)
        index.delete(where={"document": i})
        s.delete(d)
        s.commit()
    return {"deleted": i}
