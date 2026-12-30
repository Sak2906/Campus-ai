import ast
import operator
import re
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(title="Campus AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=BASE_DIR), name="static")

@app.get("/app")
def serve_ui():
    return FileResponse(BASE_DIR / "index.html")

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def safe_eval(expr: str):
    node = ast.parse(expr, mode="eval").body

    def _eval(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](_eval(n.left), _eval(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS:
            return OPS[type(n.op)](_eval(n.operand))
        raise ValueError("Unsupported expression")

    return _eval(node)


def tokenize(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2}


class AskRequest(BaseModel):
    question: str
    context: str | None = None
    mode: str = "qa"


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)


@app.get("/")
def root():
    return {"status": "Campus AI backend running"}


@app.post("/api/ask")
def ask(req: AskRequest):
    q = req.question.strip()
    ctx = (req.context or "").strip()

    if req.mode == "math":
        try:
            result = safe_eval(q)
            return {"mode": "math", "answer": f"{q} = {result}"}
        except Exception:
            return {"mode": "math", "answer": "I don't know"}

    if req.mode == "notes":
        if not ctx:
            return {"mode": "notes", "answer": "I don't know"}
        sentences = [s.strip() for s in re.split(r"[.\n]+", ctx) if s.strip()]
        seen, unique = set(), []
        for s in sentences:
            key = s.lower()
            if key not in seen:
                seen.add(key)
                unique.append(s)
        return {"mode": "notes", "answer": "\n".join(f"- {s}." for s in unique[:5])}

    if not ctx or not q:
        return {"mode": "qa", "answer": "I don't know"}

    q_tokens = tokenize(q)
    sentences = [s.strip() for s in re.split(r"[.\n]+", ctx) if s.strip()]
    scored = sorted(
        ((len(q_tokens & tokenize(s)), s) for s in sentences),
        key=lambda item: item[0],
        reverse=True,
    )
    best_score, best_sentence = scored[0] if scored else (0, "")
    if best_score == 0:
        return {"mode": "qa", "answer": "I don't know"}
    return {"mode": "qa", "answer": best_sentence}
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

app.mount("/static", StaticFiles(directory=BASE_DIR), name="static")

@app.get("/app")
def serve_ui():
    return FileResponse(BASE_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}