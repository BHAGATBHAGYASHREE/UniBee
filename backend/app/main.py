from contextlib import asynccontextmanager
from collections import Counter, defaultdict
import time, json, secrets, hmac, os, csv
from pathlib import Path
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy import func
from .services import campus
from .security.guards import demo_source
from .services.search import examples
from .routes.documents import router, add
from .services.assistant import predict, respond, metrics, network
from .models.db import (
    Session,
    db,
    root,
    Run,
    Evaluation,
    Conversation,
    Message,
    Prediction,
    Feedback,
    Document,
    Admin,
    FAQ,
)
from .schemas import Login, Input, Reaction
from .security.guards import guest, admin, setup, digest, hashed

report = Path("artifacts/evaluation_results/results.json")


def read(path):
    return json.loads(path.read_text()) if path.exists() else {}


@asynccontextmanager
async def lifespan(app):
    with Session() as s:
        setup(s)
        if campus.itm and s.query(Document).filter_by(sample=True).first():
            raise RuntimeError(
                "Use a fresh DATA_DIR for ITM to keep fictional and published sources separate."
            )
        if campus.entries and not (root / "seeded").exists():
            for r in campus.entries:
                if (
                    not s.query(Document)
                    .filter_by(title=r["title"], sample=campus.sample)
                    .first()
                ):
                    add(s, r["title"], r["category"], [r["body"]], campus.sample)
            (root / "seeded").touch()
        if network is not None:
            m = read(metrics)
            run = s.query(Run).filter_by(version=m["version"]).first() or Run(
                version=m["version"], metrics=m
            )
            s.add(run)
            s.flush()
            results = read(report)
            if (
                results
                and results.get("version") == run.version
                and not s.query(Evaluation)
                .filter_by(run=run.id, results=results)
                .first()
            ):
                s.add(Evaluation(run=run.id, results=results))
            s.commit()
    yield


app = FastAPI(title="UniBee", lifespan=lifespan)
app.include_router(router, prefix="/api")


@app.middleware("http")
async def limit(request: Request, call_next):
    if int(request.headers.get("content-length", "0")) > 5100000:
        return JSONResponse({"detail": "Upload too large"}, 413)
    return await call_next(request)


@app.get("/api/health")
def health():
    return dict(
        mode="Gemini" if os.getenv("GEMINI_API_KEY") else "Retrieval only",
        trained=network is not None,
        synthetic=campus.synthetic,
        campus="ITM School of FutureTech" if campus.itm else None,
    )


@app.get("/api/model")
def model():
    return read(metrics) if network is not None else {}


@app.get("/api/evaluation")
def evaluation(a=Depends(admin)):
    baseline = read(report)
    for summary in sorted(
        (report.parent / "live").glob("*/comparison.csv"), reverse=True
    ):
        with summary.open() as stream:
            rows = list(csv.DictReader(stream))
        if len(rows) == 3:
            return {**baseline, "comparison": rows, "run": summary.parent.name}
    return baseline


@app.post("/api/predict")
def classify(data: Input):
    return predict(data.question)


attempts = defaultdict(list)


@app.post("/api/login")
def login(data: Login, request: Request, s=Depends(db)):
    key = request.client.host
    now = time.time()
    attempts[key] = [x for x in attempts[key] if x > now - 60]
    if len(attempts[key]) >= 6:
        raise HTTPException(429, "Try again in one minute.")
    attempts[key].append(now)
    a = s.query(Admin).filter_by(username=data.username).first()
    if (
        len(os.getenv("ADMIN_PASSWORD", "")) < 12
        or data.username != os.getenv("ADMIN_USERNAME", "admin")
        or not a
        or not hmac.compare_digest(
            a.password_hash, hashed(data.password, a.password_hash.split(":")[0])
        )
    ):
        raise HTTPException(401, "Invalid login or admin password not configured.")
    token = secrets.token_urlsafe(32)
    a.token = digest(token)
    a.expires = now + 14400
    s.commit()
    return {"token": token}


@app.post("/api/logout")
def logout(a=Depends(admin), s=Depends(db)):
    a.token = None
    s.commit()
    return {"ok": True}


@app.get("/api/explore")
def explore(q: str = "", s=Depends(db), demo=Depends(demo_source)):
    if demo:
        return [r for r in examples() if q.lower() in str(r).lower()]
    return [
        dict(d.__dict__, **campus.source(d.title, " ".join(d.pages)))
        for d in s.query(Document).filter_by(status="Ready")
        if q.lower() in str((d.title, d.category, d.pages)).lower()
    ]


@app.get("/api/faqs")
def faqs(q: str = "", s=Depends(db)):
    return [
        dict(
            id=f.document,
            question=f.question,
            answer=f.answer,
            category=d.category,
            sample=d.sample,
        )
        for f, d in s.query(FAQ, Document)
        .join(Document)
        .filter(Document.status == "Ready")
        if q.lower() in (f.question + " " + f.answer).lower()
    ]


def owned(s, user, i):
    c = s.query(Conversation).filter_by(id=i, user=user).first()
    if not c:
        raise HTTPException(404, "Conversation not found")
    return c


@app.get("/api/conversations")
def history(user=Depends(guest), s=Depends(db)):
    return (
        s.query(Conversation)
        .filter_by(user=user)
        .order_by(Conversation.updated.desc(), Conversation.id.desc())
        .all()
    )


@app.delete("/api/conversations/{i}")
def remove(i: int, user=Depends(guest), s=Depends(db)):
    s.delete(owned(s, user, i))
    s.commit()
    return {"deleted": i}


def messages(s, user):
    return (
        s.query(Message, Prediction, Feedback)
        .join(Conversation, Message.conversation == Conversation.id)
        .join(Prediction, Prediction.message == Message.id)
        .outerjoin(Feedback, Feedback.message == Message.id)
        .filter(Conversation.user == user)
        .order_by(Message.id)
    )


def serialize(rows):
    return [
        dict(
            **{k: v for k, v in vars(m).items() if not k.startswith("_")},
            prediction=p,
            score=f.score if f else None,
        )
        for m, p, f in rows
    ]


@app.get("/api/saved")
def saved(user=Depends(guest), s=Depends(db)):
    return serialize(messages(s, user).filter(Message.saved.is_(True)))


@app.get("/api/conversations/{i}")
def thread(i: int, user=Depends(guest), s=Depends(db)):
    owned(s, user, i)
    return serialize(messages(s, user).filter(Message.conversation == i))


@app.post("/api/chat")
def chat(data: Input, user=Depends(guest), s=Depends(db), demo=Depends(demo_source)):
    c = owned(s, user, data.conversation) if data.conversation else None
    previous = (
        [
            m.question
            for m in s.query(Message)
            .filter_by(conversation=c.id)
            .order_by(Message.id.desc())
            .limit(3)
        ][::-1]
        if c
        else []
    )
    r = respond(data.question, previous, demo=True) if demo else respond(data.question, previous)
    pred = r.pop("prediction")
    q = "[Protected request]" if r["status"] == "Protected" else data.question
    if not c:
        c = Conversation(title=q[:65], user=user)
        s.add(c)
        s.flush()
    c.updated = func.now()
    m = Message(conversation=c.id, question=q, **r)
    s.add(m)
    s.flush()
    s.add(
        Prediction(message=m.id, intent=pred["intent"], confidence=pred["confidence"])
    )
    s.commit()
    return dict(id=m.id, question=q, conversation=c.id, prediction=pred, **r)


@app.patch("/api/messages/{i}")
def react(i: int, r: Reaction, user=Depends(guest), s=Depends(db)):
    row = messages(s, user).filter(Message.id == i).first()
    if not row:
        raise HTTPException(404, "Answer not found")
    m, _, f = row
    if r.saved is not None:
        m.saved = r.saved
    if r.score:
        f = f or Feedback(message=i)
        f.score = r.score
        s.add(f)
    s.commit()
    return {"ok": True}


@app.get("/api/analytics")
def analytics(a=Depends(admin), s=Depends(db)):
    rows = s.query(Message).order_by(Message.id.desc()).all()
    votes = s.query(Feedback).all()
    return dict(
        conversations=s.query(Conversation).count(),
        questions=len(rows),
        documents=s.query(Document).count(),
        unanswered=[m.question for m in rows if m.status == "Unanswered"],
        satisfaction=round(100 * sum(f.score > 0 for f in votes) / len(votes))
        if votes
        else None,
        votes=len(votes),
        latency=round(sum(m.ms for m in rows) / len(rows)) if rows else None,
        frequent=Counter(m.question for m in rows).most_common(8),
        intents=Counter(
            p.intent or "Unknown" for p in s.query(Prediction) if p.confidence
        ),
        recent=[
            dict(question=m.question, status=m.status, date=m.created) for m in rows[:8]
        ],
        failures=sum("failure" in m.status or "limited" in m.status for m in rows),
    )
