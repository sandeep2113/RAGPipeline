from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, Request
from pydantic import BaseModel, Field

from src.search import RAGSearch


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.rag_search = RAGSearch()
    yield
    del app.state.rag_search


app = FastAPI(title="RAGPipeline", lifespan=lifespan)


class QueryRequest(BaseModel):
    query: Annotated[str, Field(min_length=1, max_length=4000)]
    top_k: Annotated[int, Field(ge=1, le=20)] = 5


class QueryResponse(BaseModel):
    query: str
    answer: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/query", response_model=QueryResponse)
def query(body: QueryRequest, request: Request) -> QueryResponse:
    rag_search: RAGSearch = request.app.state.rag_search
    answer = rag_search.search_and_summarize(body.query, top_k=body.top_k)
    return QueryResponse(query=body.query, answer=answer)
