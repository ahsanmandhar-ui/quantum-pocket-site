# FastAPI backend for Quantum+AI Demo
import os, json, re
from collections import Counter
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
from bs4 import BeautifulSoup
import nltk
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

app = FastAPI(title="QuantumInYourPocket API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

MAX_QUBITS = int(os.environ.get("MAX_QUBITS", "5"))
DEFAULT_SHOTS = int(os.environ.get("DEFAULT_SHOTS", "512"))

# Extractive summarizer
def extractive_summarize(text: str, num_sentences: int = 3):
    sentences = nltk.tokenize.sent_tokenize(text)
    if len(sentences) <= num_sentences: return text
    words = [t for s in sentences for t in nltk.tokenize.word_tokenize(re.sub(r'\W+', ' ', s.lower())) if len(t)>2 and not t.isdigit()]
    freq = Counter(words)
    sent_scores = {s: sum(freq.get(t,0) for t in nltk.tokenize.word_tokenize(re.sub(r'\W+', ' ', s.lower()))) for s in sentences}
    top = sorted(sent_scores.items(), key=lambda x: x[1], reverse=True)[:num_sentences]
    top_set = set([s for s,_ in top])
    return ' '.join([s for s in sentences if s in top_set])

def fetch_url_text(url: str):
    try:
        r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(r.text, "html.parser")
        paragraphs = [p.get_text() for p in soup.find_all("p")]
        return "\n".join(paragraphs) if paragraphs else None
    except: return None

class SummarizeRequest(BaseModel):
    url: str | None = None
    text: str | None = None
    sentences: int = 3

@app.post("/api/summarize")
def summarize(req: SummarizeRequest):
    if not req.url and not req.text: raise HTTPException(status_code=400, detail="Provide url or text")
    text = req.text or fetch_url_text(req.url)
    if text is None: raise HTTPException(status_code=400, detail="Could not fetch URL or no paragraphs found")
    return {"summary": extractive_summarize(text, req.sentences), "preview": text[:400]}

class QuantumRequest(BaseModel):
    circuit_type: str = "hadamard"
    num_qubits: int = 2
    shots: int = DEFAULT_SHOTS

@app.post("/api/quantum/run")
def run_quantum(req: QuantumRequest):
    if req.num_qubits<1 or req.num_qubits>MAX_QUBITS: raise HTTPException(status_code=400, detail=f"num_qubits out of allowed range 1-{MAX_QUBITS}")
    if req.shots<1 or req.shots>10000: raise HTTPException(status_code=400, detail="shots out of allowed range")
    qc = QuantumCircuit(req.num_qubits, req.num_qubits)
    if req.circuit_type.lower().startswith("hadamard"): qc.h(range(req.num_qubits))
    elif req.circuit_type.lower().startswith("ghz"):
        qc.h(0)
        for i in range(1, req.num_qubits): qc.cx(i-1,i)
    elif req.circuit_type.lower().startswith("bell"):
        qc.h(0)
        if req.num_qubits>=2: qc.cx(0,1)
    else:
        for i in range(req.num_qubits): qc.h(i); qc.rx(0.7,i); qc.ry(1.2,i)
    qc.measure(range(req.num_qubits), range(req.num_qubits))
    simulator = AerSimulator()
    compiled = transpile(qc, simulator)
    job = simulator.run(compiled, shots=req.shots)
    counts = job.result().get_counts()
    return {"counts": sorted(counts.items(), key=lambda x:x[1], reverse=True), "metadata":{"circuit_type":req.circuit_type,"num_qubits":req.num_qubits,"shots":req.shots}}

@app.get("/api/health")
def health(): return {"status":"ok","max_qubits":MAX_QUBITS}
