import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    Boolean,
    ForeignKey,
    DateTime,
    JSON,
    create_engine,
    event,
    func,
)
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv(".env")
root = Path(os.getenv("DATA_DIR", "runtime"))
root.mkdir(exist_ok=True, parents=True)
engine = create_engine(
    f"sqlite:///{root}/campus.db", connect_args={"check_same_thread": False}
)


@event.listens_for(engine, "connect")
def configure(conn, _):
    conn.execute("PRAGMA foreign_keys=ON")


Session = sessionmaker(engine, expire_on_commit=False)
Base = declarative_base()


class Record(Base):
    __abstract__ = True
    id = Column(Integer, primary_key=True)
    created = Column(DateTime, server_default=func.now())
    updated = Column(DateTime, server_default=func.now(), onupdate=func.now())


def link(table):
    return Column(
        Integer,
        ForeignKey(table + ".id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )


class User(Record):
    __tablename__ = "users"
    token = Column(String, unique=True)


class Admin(Record):
    __tablename__ = "admins"
    username = Column(String, unique=True)
    password_hash = Column(String)
    token = Column(String)
    expires = Column(Float)


class Conversation(Record):
    __tablename__ = "conversations"
    user = link("users")
    title = Column(String)


class Message(Record):
    __tablename__ = "messages"
    conversation = link("conversations")
    question = Column(Text)
    answer = Column(Text)
    sources = Column(JSON)
    status = Column(String)
    ms = Column(Float)
    saved = Column(Boolean, default=False)
    tokens = Column(JSON)


class Prediction(Record):
    __tablename__ = "intent_predictions"
    message = link("messages")
    intent = Column(String)
    confidence = Column(Float)


class Feedback(Record):
    __tablename__ = "feedback"
    message = link("messages")
    score = Column(Integer)


class Document(Record):
    __tablename__ = "documents"
    __table_args__ = {"sqlite_autoincrement": True}
    title = Column(String)
    category = Column(String)
    pages = Column(JSON)
    status = Column(String)
    sample = Column(Boolean, default=False)


class Metadata(Record):
    __tablename__ = "document_metadata"
    document = link("documents")
    filename = Column(String)
    size = Column(Integer)
    chunks = Column(Integer)


class FAQ(Record):
    __tablename__ = "faqs"
    document = link("documents")
    question = Column(String)
    answer = Column(Text)


class Run(Record):
    __tablename__ = "model_training_runs"
    version = Column(String, unique=True)
    metrics = Column(JSON)


class Evaluation(Record):
    __tablename__ = "evaluation_results"
    run = link("model_training_runs")
    results = Column(JSON)


Base.metadata.create_all(engine)


def db():
    with Session() as s:
        yield s
