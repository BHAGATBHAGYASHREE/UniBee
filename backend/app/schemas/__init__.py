from pydantic import BaseModel, Field, ConfigDict
from typing import Literal


class Input(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=800)
    conversation: int | None = None


class Login(BaseModel):
    username: str = Field(max_length=100)
    password: str = Field(max_length=200)


class Entry(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=180)
    category: str = Field(min_length=1, max_length=80)
    body: str = Field(min_length=1, max_length=150000)


class Reaction(BaseModel):
    score: Literal[-1, 1] | None = None
    saved: bool | None = None
