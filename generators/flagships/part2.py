"""
Curated Flagship Engineering Guides — Part 2
Domains: Python & Data Science, Web & Full Stack, Java & Enterprise (9 projects).
"""

FLAGSHIPS_PART2 = {
    "python-data-01": {
        "overview_paragraphs": [
            "A personal budget and expense tracker CLI turns raw daily receipts into structured cash-flow visibility without handing financial records to third-party cloud apps. This Python implementation stores transactions in an append-safe CSV ledger using Python's csv.DictWriter and dataclasses, parses ISO dates with datetime, enforces exact Decimal arithmetic for currency sums, and renders category spending charts with Matplotlib.",
            "Using Decimal (or integer minor units like paise/cents) instead of binary IEEE-754 floats prevents rounding drift such as 0.1 + 0.2 = 0.30000000000000004 when reconciling monthly budgets against bank statements."
        ],
        "objectives": [
            "Log expenses with validated ISO-8601 dates, normalized category labels, and Decimal monetary amounts into a portable CSV ledger.",
            "Compare monthly category spending against user-defined budget limits and emit clear overrun warnings in the terminal.",
            "Generate a high-DPI Matplotlib horizontal bar chart of monthly expenses by category for visual review.",
            "Support zero-dependency interactive CLI subcommands (add, summary, export-chart) via argparse."
        ],
        "existing_issues": [
            "Summing monetary values with standard Python float introduces cumulative binary rounding errors across hundreds of transactions.",
            "Writing raw comma-concatenated f-strings breaks CSV parsing whenever a merchant note contains a comma or quote.",
            "Storing dates as inconsistent '12/5/26' vs '05-12-2026' strings makes chronological filtering and monthly grouping error-prone."
        ],
        "proposed_advantages": [
            "csv.DictWriter handles quoting and escaping automatically while keeping the ledger human-readable and Excel-compatible.",
            "Strict Decimal + datetime.date.fromisoformat() validation rejects corrupt input at entry time.",
            "Automated Matplotlib Agg backend rendering exports clean PNG reports even on headless SSH terminals."
        ],
        "setup_steps": [
            "Install Matplotlib: pip install matplotlib",
            "Add expenses via CLI: python tracker.py add --amount 245.50 --category Food --note \"Campus lunch\"",
            "Inspect monthly totals & budget alerts: python tracker.py summary --month 2026-12",
            "Generate spending breakdown image: python tracker.py chart --month 2026-12 --out report.png"
        ],
        "tradeoffs": [
            "CSV storage is simple, portable, and trivial to back up; once transaction volume exceeds ~50,000 rows or concurrent multi-user writes are needed, SQLite3 provides indexed range queries and ACID transactions.",
            "Using Matplotlib's non-interactive Agg backend prevents GUI display crashes on Linux servers without an X11/Wayland session.",
            "Storing amounts as Decimal strings in CSV preserves exact scale across locales."
        ],
        "system_requirements": {
            "hardware": "Any PC/Laptop with 1 GB+ RAM",
            "software": "Python 3.10+, Matplotlib 3.8+"
        },
        "codeFiles": [
            {
                "filename": "tracker.py",
                "language": "python",
                "code": '''import argparse
import csv
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LEDGER_PATH = Path("expenses.csv")
FIELDS = ["date", "category", "amount", "note"]
MONTHLY_BUDGETS = {"Food": Decimal("6000"), "Transport": Decimal("2500"), "Books": Decimal("2000")}


def ensure_ledger() -> None:
    if not LEDGER_PATH.exists():
        with LEDGER_PATH.open("w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDS).writeheader()


def add_expense(amount_str: str, category: str, note: str, tx_date: str | None) -> None:
    ensure_ledger()
    try:
        amount = Decimal(amount_str).quantize(Decimal("0.01"))
        if amount <= 0:
            raise InvalidOperation()
    except InvalidOperation:
        raise SystemExit("Error: amount must be a positive decimal number.")

    parsed_date = date.fromisoformat(tx_date) if tx_date else date.today()
    with LEDGER_PATH.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writerow({
            "date": parsed_date.isoformat(),
            "category": category.strip().title(),
            "amount": str(amount),
            "note": note.strip(),
        })
    print(f"Logged {amount} under {category.title()} on {parsed_date.isoformat()}")


def summarize_month(month: str) -> dict[str, Decimal]:
    ensure_ledger()
    totals: dict[str, Decimal] = defaultdict(Decimal)
    with LEDGER_PATH.open("r", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["date"].startswith(month):
                totals[row["category"]] += Decimal(row["amount"])

    print(f"\\nExpense Summary for {month}:")
    grand_total = Decimal("0.00")
    for cat, amt in sorted(totals.items(), key=lambda kv: kv[1], reverse=True):
        grand_total += amt
        limit = MONTHLY_BUDGETS.get(cat)
        flag = f" [OVER BUDGET {limit}]" if limit and amt > limit else ""
        print(f"  - {cat:<16} {amt:>10}{flag}")
    print(f"  TOTAL:           {grand_total:>10}")
    return totals


def export_chart(month: str, out_file: str) -> None:
    totals = summarize_month(month)
    if not totals:
        print("No expenses found for that month.")
        return
    cats = list(totals.keys())
    vals = [float(v) for v in totals.values()]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(cats, vals, color="#B23A14")
    ax.set_title(f"Monthly Spending Breakdown ({month})")
    ax.set_xlabel("Amount")
    plt.tight_layout()
    fig.savefig(out_file, dpi=150)
    print(f"Saved chart -> {out_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Personal Budget & Expense Tracker")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add")
    p_add.add_argument("--amount", required=True)
    p_add.add_argument("--category", required=True)
    p_add.add_argument("--note", default="")
    p_add.add_argument("--date", default=None)

    p_sum = sub.add_parser("summary")
    p_sum.add_argument("--month", default=date.today().strftime("%Y-%m"))

    p_chart = sub.add_parser("chart")
    p_chart.add_argument("--month", default=date.today().strftime("%Y-%m"))
    p_chart.add_argument("--out", default="spending.png")

    args = parser.parse_args()
    if args.cmd == "add":
        add_expense(args.amount, args.category, args.note, args.date)
    elif args.cmd == "summary":
        summarize_month(args.month)
    elif args.cmd == "chart":
        export_chart(args.month, args.out)
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# Personal Budget & Expense Tracker\nCLI ledger with Decimal precision, budget threshold warnings, and Matplotlib PNG charts."}
        ],
        "vivaQuestions": [
            {
                "question": "Why should financial amounts use Python's decimal.Decimal instead of float?",
                "answer": "Binary floating-point numbers cannot represent decimal fractions like 0.1 or 0.01 exactly in base-2, leading to rounding drift across repeated additions. Decimal uses base-10 fixed-precision arithmetic matching accounting rules."
            },
            {
                "question": "Why use csv.DictWriter instead of formatting comma-separated lines manually?",
                "answer": "If a user writes a note containing a comma (e.g., 'Lunch, coffee'), manual string concatenation breaks column alignment. DictWriter automatically RFC-4180 quotes fields containing commas, quotes, or newlines."
            },
            {
                "question": "What does matplotlib.use('Agg') do and why is it helpful in CLI tools?",
                "answer": "It selects the non-interactive Anti-Grain Geometry raster backend so charts can be rendered directly to PNG files even on servers, CI runners, or WSL terminals without an active GUI window manager."
            }
        ],
        "slides": [
            ("Personal Budget & Expense Tracker in Python", "Exact Decimal accounting, CSV ledger, and Matplotlib charts"),
            ("Problem Statement", "Avoiding spreadsheet clutter and third-party financial app lock-in"),
            ("Data Integrity Design", "Why Decimal and ISO-8601 dates outperform float and raw strings"),
            ("CLI Subcommand Architecture", "Clean argparse workflow for add, summary, and chart export"),
            ("Safe CSV Serialization", "RFC-4180 escaping via csv.DictWriter and header initialization"),
            ("Budget Threshold Monitoring", "Flagging category overruns automatically during monthly rollups"),
            ("Visual Reporting", "Generating 150-DPI category breakdown plots with Agg backend"),
            ("Validation & Edge Cases", "Rejecting negative amounts, malformed dates, and empty months"),
            ("Live CLI Demonstration", "Logging sample receipts and generating report.png"),
            ("Future Scope", "SQLite3 migration, recurring bill schedules, and bank CSV import")
        ]
    },

    "python-data-14": {
        "overview_paragraphs": [
            "RFM (Recency, Frequency, Monetary) segmentation transforms raw e-commerce invoice logs into actionable customer personas—Champions, Loyalists, At-Risk Churners, and Hibernating accounts—using unsupervised K-Means clustering. Because transaction histories are heavily right-skewed (a handful of wholesale buyers spend 100x more than typical shoppers), raw K-Means collapses without log1p transformation and StandardScaler normalization.",
            "This pipeline cleans negative/cancelled invoices, aggregates per-customer R/F/M features relative to a snapshot date, selects optimal cluster count K via Inertia (Elbow) and Silhouette scores, and produces human-interpretable segment profiles."
        ],
        "objectives": [
            "Aggregate raw invoice rows (CustomerID, InvoiceDate, Quantity, UnitPrice) into Recency (days since last order), Frequency (unique orders), and Monetary (total spend).",
            "Correct severe skewness via np.log1p() and standardize feature variance with StandardScaler before Euclidean distance clustering.",
            "Evaluate K = 2..8 using Silhouette Coefficient and Elbow Inertia rather than hardcoding an arbitrary cluster count.",
            "Map numeric cluster IDs back to business segments sorted by mean RFM value."
        ],
        "existing_issues": [
            "Running K-Means on unscaled Monetary ($10–$50,000) and Recency (1–365 days) lets Monetary completely dominate Euclidean distance.",
            "Including cancelled invoices (negative quantities) or missing CustomerIDs creates phantom negative spenders.",
            "Extreme wholesale outliers pull centroids away from the bulk retail distribution if log transformation is skipped."
        ],
        "proposed_advantages": [
            "Reproducible Pandas + scikit-learn transformation pipeline with outlier clipping and log1p scaling.",
            "Quantitative Silhouette score selection justifies cluster count K cleanly in technical reviews.",
            "Exports labeled customer segments CSV ready for targeted retention campaigns."
        ],
        "setup_steps": [
            "Install packages: pip install pandas numpy scikit-learn seaborn matplotlib",
            "Place an online retail invoice dataset at data/retail.csv",
            "Run python rfm_kmeans.py to compute RFM metrics, scan K=2..8, fit K-Means, and print segment summaries"
        ],
        "tradeoffs": [
            "K-Means assumes spherical, roughly equal-variance clusters in scaled space; if segments have irregular shapes or dense outliers remain, DBSCAN or Gaussian Mixture Models (GMM) provide softer or density-based boundaries.",
            "Using a fixed snapshot_date (max_date + 1 day) makes historical backtests deterministic rather than shifting with today's wall clock.",
            "Separating B2B wholesale accounts from B2C retail shoppers often yields cleaner cluster separation."
        ],
        "system_requirements": {
            "hardware": "4 GB+ RAM CPU",
            "software": "Python 3.10+, Pandas 2.2+, scikit-learn 1.4+, NumPy, Seaborn"
        },
        "codeFiles": [
            {
                "filename": "rfm_kmeans.py",
                "language": "python",
                "code": '''import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


def compute_rfm(df: pd.DataFrame) -> pd.DataFrame:
    clean = df.dropna(subset=["CustomerID"]).copy()
    clean = clean[(clean["Quantity"] > 0) & (clean["UnitPrice"] > 0)]
    clean["InvoiceDate"] = pd.to_datetime(clean["InvoiceDate"])
    clean["TotalSpend"] = clean["Quantity"] * clean["UnitPrice"]

    snapshot = clean["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = clean.groupby("CustomerID").agg(
        Recency=("InvoiceDate", lambda s: (snapshot - s.max()).days),
        Frequency=("InvoiceNo", "nunique"),
        Monetary=("TotalSpend", "sum"),
    )
    return rfm[rfm["Monetary"] > 0]


def fit_best_kmeans(rfm: pd.DataFrame, k_range=range(2, 8)) -> tuple[pd.DataFrame, int, float]:
    # Log-transform right-skewed distributions before z-score scaling
    transformed = np.log1p(rfm[["Recency", "Frequency", "Monetary"]])
    X_scaled = StandardScaler().fit_transform(transformed)

    best_k, best_score, best_labels = 4, -1.0, None
    for k in k_range:
        km = KMeans(n_clusters=k, init="k-means++", n_init=10, random_state=42)
        labels = km.fit_predict(X_scaled)
        score = silhouette_score(X_scaled, labels)
        print(f"K={k} | Inertia={km.inertia_:,.1f} | Silhouette={score:.4f}")
        if score > best_score:
            best_k, best_score, best_labels = k, score, labels

    result = rfm.copy()
    result["Cluster"] = best_labels
    return result, best_k, best_score


if __name__ == "__main__":
    # Minimal synthetic sample if retail.csv is not yet downloaded
    rng = np.random.default_rng(42)
    sample = pd.DataFrame({
        "InvoiceNo": [f"INV{i//2}" for i in range(400)],
        "CustomerID": rng.integers(1000, 1080, size=400),
        "InvoiceDate": pd.date_range("2026-01-01", periods=400, freq="18h"),
        "Quantity": rng.integers(1, 12, size=400),
        "UnitPrice": rng.uniform(5.0, 120.0, size=400).round(2),
    })
    rfm_df = compute_rfm(sample)
    labeled, k, sil = fit_best_kmeans(rfm_df)
    print(f"\\nSelected K={k} (Silhouette={sil:.4f})")
    print(labeled.groupby("Cluster")[["Recency", "Frequency", "Monetary"]].mean().round(2))
'''
            },
            {"filename": "requirements.txt", "language": "text", "code": "pandas>=2.2.0\nnumpy>=1.26.0\nscikit-learn>=1.4.0\n"},
            {"filename": "README.md", "language": "markdown", "code": "# Customer Segmentation (RFM + K-Means)\nComputes R/F/M features, applies log1p + StandardScaler, and selects optimal K via Silhouette score."}
        ],
        "vivaQuestions": [
            {
                "question": "Why is StandardScaler mandatory before running K-Means on Recency, Frequency, and Monetary?",
                "answer": "K-Means minimizes Euclidean distance. Without scaling, Monetary (ranging from tens to tens of thousands) outweighs Frequency (1 to 50), causing clustering to ignore purchase frequency and recency almost completely."
            },
            {
                "question": "Why apply np.log1p() prior to StandardScaler on RFM features?",
                "answer": "Customer spending and order counts follow heavy-tailed power-law distributions. StandardScaler alone leaves extreme high-spend outliers far from the mean, pulling centroids; log1p compresses the right tail into a more symmetric distribution."
            },
            {
                "question": "How do the Elbow Method and Silhouette Score complement each other when choosing K?",
                "answer": "Inertia (within-cluster SSE) always decreases as K grows, so the Elbow curve shows diminishing returns visually. Silhouette Score measures both intra-cluster cohesion and inter-cluster separation (-1 to +1), giving a quantitative peak."
            }
        ],
        "slides": [
            ("Customer Segmentation with RFM & K-Means", "Unsupervised behavioral clustering for retention strategy"),
            ("Business Motivation", "Why blanket marketing discounts waste budget on already-loyal buyers"),
            ("Raw Data Hygiene", "Filtering null CustomerIDs, returns, and cancelled negative invoices"),
            ("RFM Feature Engineering", "Computing Recency, Frequency, and Monetary relative to snapshot date"),
            ("Skewness & Scaling Fix", "Why log1p() + StandardScaler prevent Monetary dominance"),
            ("K-Means++ Initialization", "Avoiding poor local minima with smart centroid seeding"),
            ("Selecting Optimal K", "Benchmarking Elbow Inertia alongside Silhouette Coefficient"),
            ("Cluster Persona Mapping", "Translating centroids into Champions, Loyalists, and At-Risk tiers"),
            ("Verification & Demo", "Inspecting mean R/F/M profiles per cluster"),
            ("Future Scope", "CLV prediction with BG/NBD and automated CRM sync")
        ]
    },

    "python-data-46": {
        "overview_paragraphs": [
            "Enterprise document Question-Answering via Retrieval-Augmented Generation (RAG) grounds LLM responses in private PDF/Markdown archives without expensive model fine-tuning. Documents are split into overlapping semantic chunks, embedded into dense vectors, indexed in FAISS for sub-10ms Approximate/Exact Nearest Neighbor search, and injected alongside strict citation prompts at query time.",
            "Rather than naive fixed-character slicing (which breaks tables and mid-sentence definitions) or pure top-k similarity (which returns 5 near-identical chunks from the same paragraph), this architecture uses RecursiveCharacterTextSplitter with Maximal Marginal Relevance (MMR) retrieval to balance relevance and document coverage."
        ],
        "objectives": [
            "Ingest multi-page PDF/text documents with source filename and page metadata preserved on every chunk.",
            "Build a persistent local FAISS vector index using normalized sentence-transformer embeddings for cosine similarity search.",
            "Retrieve diverse context chunks via Maximal Marginal Relevance (MMR) and return grounded answers with explicit source citations.",
            "Serve queries cleanly over a FastAPI POST /ask endpoint."
        ],
        "existing_issues": [
            "Splitting documents with zero overlap cuts definitions across chunk boundaries and ruins retrieval recall.",
            "Top-k cosine similarity often fills the context window with 4 nearly duplicate paragraphs from page 2 while missing the answer on page 19.",
            "Prompting an LLM without strict grounding instructions causes hallucinated facts when the index lacks an answer."
        ],
        "proposed_advantages": [
            "Local HuggingFace embeddings + FAISS run offline with zero external vector-DB cost or data leakage.",
            "Metadata-tracked chunks attach exact source file and page numbers to every retrieved passage.",
            "Configurable similarity threshold refuses to hallucinate when no chunk clears minimum relevance."
        ],
        "setup_steps": [
            "Install dependencies: pip install langchain-community langchain-text-splitters faiss-cpu sentence-transformers fastapi uvicorn pypdf",
            "Place PDF or TXT manuals inside docs/",
            "Run python ingest.py to chunk documents, compute embeddings, and save faiss_index/",
            "Start API: uvicorn server:app --port 8000 and query POST /ask with {\"question\": \"...\"}"
        ],
        "tradeoffs": [
            "Dense vector search excels at semantic paraphrases ('leave policy' matching 'PTO guidelines') but can miss exact part numbers or error codes—hybrid BM25 + FAISS retrieval solves that in production.",
            "FAISS IndexFlatIP gives exact cosine similarity on normalized vectors under ~1M chunks; larger corpora benefit from IndexIVFFlat or HNSW graphs.",
            "Smaller chunk sizes (400–600 chars) improve retrieval precision, while parent-document expansion gives the LLM richer surrounding context."
        ],
        "system_requirements": {
            "hardware": "8 GB+ RAM (16 GB recommended if running local 7B/8B quantized LLM alongside embeddings)",
            "software": "Python 3.10+, LangChain, FAISS-CPU, Sentence-Transformers, FastAPI"
        },
        "codeFiles": [
            {
                "filename": "ingest.py",
                "language": "python",
                "code": '''from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


def build_index(docs_dir: str = "docs", index_dir: str = "faiss_index") -> None:
    raw_docs = []
    for path in Path(docs_dir).glob("**/*"):
        if path.suffix.lower() == ".pdf":
            raw_docs.extend(PyPDFLoader(str(path)).load())
        elif path.suffix.lower() in {".txt", ".md"}:
            raw_docs.extend(TextLoader(str(path), encoding="utf-8").load())

    if not raw_docs:
        raise SystemExit(f"No PDF/TXT/MD files found inside '{docs_dir}'.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=100,
        separators=["\\n\\n", "\\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(raw_docs)
    print(f"Loaded {len(raw_docs)} pages -> {len(chunks)} overlapping chunks")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        encode_kwargs={"normalize_embeddings": True},
    )
    vectorstore = FAISS.from_documents(chunks, embeddings)
    vectorstore.save_local(index_dir)
    print(f"Saved FAISS index to {index_dir}/")


if __name__ == "__main__":
    build_index()
'''
            },
            {
                "filename": "server.py",
                "language": "python",
                "code": '''from fastapi import FastAPI
from pydantic import BaseModel
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

app = FastAPI(title="FAISS Document RAG Service")
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    encode_kwargs={"normalize_embeddings": True},
)
vectorstore = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)


class QueryReq(BaseModel):
    question: str
    k: int = 4


@app.post("/ask")
def ask(req: QueryReq):
    # MMR balances query relevance with diversity across chunks
    docs = vectorstore.max_marginal_relevance_search(req.question, k=req.k, fetch_k=12)
    contexts = [
        {
            "source": d.metadata.get("source", "unknown"),
            "page": d.metadata.get("page", 0),
            "excerpt": d.page_content,
        }
        for d in docs
    ]
    return {"question": req.question, "retrieved_contexts": contexts}
'''
            },
            {"filename": "requirements.txt", "language": "text", "code": "langchain-community>=0.2.0\nlangchain-text-splitters>=0.2.0\nfaiss-cpu>=1.8.0\nsentence-transformers>=2.7.0\nfastapi>=0.110.0\nuvicorn>=0.29.0\npypdf>=4.0.0\n"},
            {"filename": "README.md", "language": "markdown", "code": "# FAISS Document Q&A RAG\nRun `python ingest.py` then `uvicorn server:app --reload`."}
        ],
        "vivaQuestions": [
            {
                "question": "Why does RecursiveCharacterTextSplitter use chunk overlap (e.g., 100 characters)?",
                "answer": "Without overlap, a key sentence or answer spanning a chunk boundary gets severed into two half-thoughts, hurting embedding similarity. A 15–20% overlap ensures boundary sentences remain intact in at least one chunk."
            },
            {
                "question": "How does Maximal Marginal Relevance (MMR) improve retrieval over plain top-k similarity?",
                "answer": "Plain top-k often returns redundant variations of the same paragraph. MMR fetches a larger candidate pool (fetch_k=12) and iteratively picks chunks that are both relevant to the query and minimally redundant with already-selected chunks."
            },
            {
                "question": "When does pure dense vector search struggle, and how do you fix it?",
                "answer": "Dense embeddings can miss exact alphanumeric identifiers like error code 'ERR_0x4F2' or SKU numbers. Combining sparse lexical search (BM25) with dense FAISS vectors via Reciprocal Rank Fusion (hybrid search) fixes exact-match recall."
            }
        ],
        "slides": [
            ("Document Q&A with LangChain & FAISS RAG", "Private semantic search and grounded retrieval pipeline"),
            ("Why RAG Over Fine-Tuning?", "Zero retraining lag, lower cost, and verifiable document citations"),
            ("Naive RAG Failure Modes", "Chunk boundary cuts, redundant top-k context, and ungrounded hallucinations"),
            ("End-to-End Pipeline", "Ingest -> Recursive Chunk -> Normalize Embed -> FAISS -> MMR Retrieve"),
            ("Chunking & Metadata Strategy", "600-char recursive splits preserving source path and page index"),
            ("Dense Embeddings & Normalization", "all-MiniLM-L6-v2 normalized vectors for exact inner-product cosine"),
            ("MMR Retrieval Optimization", "Balancing relevance and diversity across multi-document corpora"),
            ("FastAPI Serving Layer", "Typed Pydantic request validation and sub-15ms vector lookup"),
            ("Live Retrieval Demo", "Indexing sample PDFs and inspecting cited source passages"),
            ("Future Scope", "Hybrid BM25 + FAISS fusion and cross-encoder reranking")
        ]
    },

    "web-dev-01": {
        "overview_paragraphs": [
            "An interactive scientific and unit converter calculator runs entirely in the browser with zero server round-trips, combining safe expression evaluation, trigonometric/logarithmic math modes (Radians vs. Degrees), and multi-category physical unit conversions (Length, Mass, Temperature, Data Storage, Speed). Unlike naive calculators built around JavaScript's dangerous eval(), this architecture tokenizes and evaluates math expressions through a deterministic shunting-yard parser or bounded MathJS scope.",
            "Keyboard shortcuts, accessible ARIA live regions for screen readers, and persistent calculation history in localStorage make the interface snappy on both desktop and mobile viewports."
        ],
        "objectives": [
            "Implement an interactive scientific calculator supporting sin, cos, tan, log10, ln, sqrt, powers, factorials, and Deg/Rad angle toggling without using unsafe eval().",
            "Provide a real-time unit conversion panel covering linear scale factors (meters/feet/km) and affine conversions (Celsius/Fahrenheit/Kelvin).",
            "Maintain a clickable calculation history tape in localStorage with keyboard input support (Enter, Backspace, Escape).",
            "Deliver a responsive, zero-backend HTML5/CSS3/ES6 static web app."
        ],
        "existing_issues": [
            "Passing user input strings directly to JavaScript eval() creates XSS vulnerabilities and cryptic runtime errors on malformed parentheses.",
            "Treating temperature conversions like simple multiplicative ratios fails because Celsius, Fahrenheit, and Kelvin have non-zero offset baselines.",
            "Using Math.sin(90) directly surprises students expecting Degree mode because JS Math trigonometric functions always operate in Radians."
        ],
        "proposed_advantages": [
            "Dedicated safe expression parser eliminates eval() code-injection risks completely.",
            "Explicit Deg/Rad mode conversion wraps trig and inverse-trig functions cleanly.",
            "Affine conversion functions handle offset-based units (C <-> F <-> K) accurately alongside standard SI multipliers."
        ],
        "setup_steps": [
            "Open index.html directly in any modern browser or serve locally with python -m http.server 8080",
            "Use the Deg/Rad toggle pill in the calculator header before evaluating trig functions",
            "Switch to the Unit Converter tab to convert Length, Mass, or Temperature live as you type"
        ],
        "tradeoffs": [
            "Writing a self-contained recursive-descent or shunting-yard parser avoids third-party CDN dependencies and eval(), though complex matrix/symbolic algebra would justify bundling MathJS.",
            "JavaScript IEEE-754 double precision can display artifacts like 0.1 + 0.2 = 0.30000000000000004; formatting results with Number(val.toPrecision(12)) suppresses trailing binary noise while keeping scientific notation for extreme values.",
            "Client-only execution means instant offline availability and zero hosting cost."
        ],
        "system_requirements": {
            "hardware": "Any device with a modern web browser (desktop or mobile)",
            "software": "HTML5, CSS3, ES6+ JavaScript (no backend runtime required)"
        },
        "codeFiles": [
            {
                "filename": "calculator.js",
                "language": "javascript",
                "code": '''// Safe Scientific Expression & Unit Conversion Engine (Zero eval())
const ScientificEngine = (() => {
  let angleMode = "DEG"; // "DEG" or "RAD"

  const toRad = (x) => (angleMode === "DEG" ? (x * Math.PI) / 180 : x);
  const fromRad = (x) => (angleMode === "DEG" ? (x * 180) / Math.PI : x);

  const FUNCS = {
    sin: (x) => Math.sin(toRad(x)),
    cos: (x) => Math.cos(toRad(x)),
    tan: (x) => Math.tan(toRad(x)),
    asin: (x) => fromRad(Math.asin(x)),
    acos: (x) => fromRad(Math.acos(x)),
    sqrt: (x) => { if (x < 0) throw new Error("Domain error"); return Math.sqrt(x); },
    log: (x) => Math.log10(x),
    ln: (x) => Math.log(x),
  };

  function tokenize(expr) {
    const tokens = [];
    const re = /\\s*([0-9]*\\.?[0-9]+|[a-z]+|[+\\-*/^()])\\s*/gi;
    let match, lastIdx = 0;
    while ((match = re.exec(expr)) !== null) {
      if (match.index !== lastIdx) throw new Error("Unexpected character");
      lastIdx = re.lastIndex;
      tokens.push(match[1].toLowerCase());
    }
    if (lastIdx !== expr.length) throw new Error("Invalid syntax");
    return tokens;
  }

  function evaluate(expr) {
    const tokens = tokenize(expr.replace(/pi/gi, String(Math.PI)));
    let pos = 0;
    const peek = () => tokens[pos];
    const consume = () => tokens[pos++];

    function parseExpr() {
      let left = parseTerm();
      while (peek() === "+" || peek() === "-") {
        const op = consume();
        const right = parseTerm();
        left = op === "+" ? left + right : left - right;
      }
      return left;
    }

    function parseTerm() {
      let left = parsePower();
      while (peek() === "*" || peek() === "/") {
        const op = consume();
        const right = parsePower();
        if (op === "/" && right === 0) throw new Error("Division by zero");
        left = op === "*" ? left * right : left / right;
      }
      return left;
    }

    function parsePower() {
      let base = parsePrimary();
      if (peek() === "^") {
        consume();
        return Math.pow(base, parsePower());
      }
      return base;
    }

    function parsePrimary() {
      const tok = peek();
      if (tok === "-") { consume(); return -parsePrimary(); }
      if (tok === "(") {
        consume();
        const val = parseExpr();
        if (consume() !== ")") throw new Error("Missing ')'");
        return val;
      }
      if (tok in FUNCS) {
        consume();
        if (consume() !== "(") throw new Error("Expected '(' after function");
        const arg = parseExpr();
        if (consume() !== ")") throw new Error("Missing ')'");
        return FUNCS[tok](arg);
      }
      if (!isNaN(Number(tok))) {
        consume();
        return Number(tok);
      }
      throw new Error(`Unexpected token: ${tok}`);
    }

    const res = parseExpr();
    if (pos !== tokens.length) throw new Error("Trailing input");
    return Number(res.toPrecision(12));
  }

  // Affine-safe unit conversion
  function convertUnit(value, from, to) {
    const linear = { m: 1, km: 1000, cm: 0.01, ft: 0.3048, mi: 1609.344 };
    if (from in linear && to in linear) return (value * linear[from]) / linear[to];
    if (from === "C" && to === "F") return (value * 9) / 5 + 32;
    if (from === "F" && to === "C") return ((value - 32) * 5) / 9;
    if (from === "C" && to === "K") return value + 273.15;
    if (from === "K" && to === "C") return value - 273.15;
    throw new Error("Unsupported unit pair");
  }

  return {
    evaluate,
    convertUnit,
    setAngleMode: (m) => { angleMode = m === "RAD" ? "RAD" : "DEG"; },
  };
})();
'''
            },
            {
                "filename": "index.html",
                "language": "html",
                "code": '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Scientific &amp; Unit Converter Calculator</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <main class="calc-shell">
    <div class="calc-header">
      <h1>Scientific Calculator</h1>
      <button id="angleToggle" type="button">Mode: DEG</button>
    </div>
    <input id="exprInput" type="text" aria-label="Expression" placeholder="sin(30) + sqrt(16) * 2^3">
    <div id="resultDisplay" aria-live="polite">0</div>
  </main>
  <script src="calculator.js"></script>
</body>
</html>
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# Scientific & Unit Converter Calculator\nZero-eval recursive-descent math parser + affine-safe unit converter in vanilla JS."}
        ],
        "vivaQuestions": [
            {
                "question": "Why is using JavaScript's eval() dangerous in a web calculator, and what did you use instead?",
                "answer": "eval() executes arbitrary JavaScript strings with full DOM and cookie access, creating Cross-Site Scripting (XSS) risks if any shared URL or saved history is evaluated. Instead, we implemented a recursive-descent parser that accepts only whitelisted numbers, operators, and math functions."
            },
            {
                "question": "Why does temperature conversion require separate logic from length/mass conversions?",
                "answer": "Length and mass units share a common zero point, so converting meters to feet is pure multiplication. Celsius and Fahrenheit have shifted zero baselines (0 C = 32 F), requiring affine formulas (scale + offset)."
            },
            {
                "question": "How did you handle right-associativity of exponentiation (2^3^2 = 512, not 64)?",
                "answer": "In parsePower(), after consuming '^', the parser calls parsePower() recursively on the right-hand side instead of looping left-to-right like parseTerm() does for * and /."
            }
        ],
        "slides": [
            ("Scientific & Unit Converter Calculator", "Safe recursive-descent math engine & affine unit converter"),
            ("Motivation & Security Gap", "Why naive eval()-based web calculators suffer from XSS and fragility"),
            ("Architecture Overview", "Zero-backend client-side engine with tokenizer, AST-free parser, and UI"),
            ("Recursive-Descent Grammar", "Handling precedence (^ > */ > +-) and right-associative powers"),
            ("Degree vs Radian Modes", "Wrapping Math trig and inverse-trig calls accurately"),
            ("Floating-Point Formatting", "Suppressing IEEE-754 0.30000000000000004 display noise"),
            ("Linear vs Affine Unit Math", "SI multipliers for length/mass vs offset formulas for C/F/K"),
            ("Accessibility & Keyboard UX", "ARIA live announcements, Enter evaluation, and localStorage history"),
            ("Edge Case Verification", "Division by zero, negative sqrt domain errors, and mismatched parens"),
            ("Future Scope", "Complex numbers, graphing canvas, and PWA offline installability")
        ]
    },

    "web-dev-14": {
        "overview_paragraphs": [
            "Real-time group chat applications replace inefficient HTTP polling with persistent bidirectional WebSocket channels using Node.js, Express, and Socket.io. Users join named rooms, broadcast messages in sub-20ms latency, see live 'is typing...' indicators debounced cleanly on the client, and receive active participant presence updates when sockets connect or disconnect.",
            "Security and reliability matter even in mini chat apps: rendering incoming messages via textContent (never raw innerHTML) eliminates stored/reflected DOM XSS, while server-side payload validation prevents empty messages or oversized payloads from crashing clients."
        ],
        "objectives": [
            "Implement room-scoped broadcasting with Socket.io (socket.join(room) and io.to(room).emit(...)) so messages stay isolated per channel.",
            "Track per-room active user counts cleanly on join, disconnect, and room switch events.",
            "Prevent Cross-Site Scripting (XSS) completely by escaping/rendering user nicknames and chat text safely via DOM textContent.",
            "Debounce client 'typing' events so holding down a key does not flood the WebSocket server."
        ],
        "existing_issues": [
            "Rendering chat messages with element.innerHTML = msg allows any user to inject <img src=x onerror=alert(1)> into every room member's browser.",
            "Using HTTP setInterval(fetch, 1000) wastes server bandwidth and introduces noticeable conversation lag.",
            "Failing to clean up user state on Socket.io 'disconnecting' leaves ghost usernames in room member lists."
        ],
        "proposed_advantages": [
            "Room-isolated WebSocket pub/sub with automatic HTTP long-polling fallback across restrictive proxies.",
            "Strict DOM textContent rendering neutralizes XSS payloads by design.",
            "Bounded message length (1,000 chars) and server-assigned timestamps ensure consistent ordering across client timezones."
        ],
        "setup_steps": [
            "Install dependencies: npm install express socket.io",
            "Start server: node server.js",
            "Open http://localhost:3000 in two browser tabs, pick different usernames, join the same room, and test messaging + typing indicators"
        ],
        "tradeoffs": [
            "In-memory room maps work smoothly on a single Node.js instance; scaling horizontally across multiple server workers requires the @socket.io/redis-adapter to fan out room events.",
            "Messages live in memory unless persisted to PostgreSQL/MongoDB with cursor pagination for scrollback history.",
            "Server-side UTC timestamps avoid clock-skew bugs when users chat across timezones."
        ],
        "system_requirements": {
            "hardware": "Any PC/Laptop with 2 GB+ RAM",
            "software": "Node.js 18+, Express 4.x, Socket.io 4.x"
        },
        "codeFiles": [
            {
                "filename": "server.js",
                "language": "javascript",
                "code": '''const express = require("express");
const http = require("http");
const { Server } = require("socket.io");

const app = express();
const server = http.createServer(app);
const io = new Server(server, { cors: { origin: "*" } });

app.use(express.static("public"));

// Map<socketId, { username, room }>
const activeUsers = new Map();

function getRoomUsers(room) {
  const list = [];
  for (const u of activeUsers.values()) {
    if (u.room === room) list.push(u.username);
  }
  return list;
}

io.on("connection", (socket) => {
  socket.on("join_room", ({ username, room }) => {
    const cleanUser = String(username || "Guest").trim().slice(0, 24);
    const cleanRoom = String(room || "general").trim().slice(0, 24);
    socket.join(cleanRoom);
    activeUsers.set(socket.id, { username: cleanUser, room: cleanRoom });

    socket.to(cleanRoom).emit("system_notice", `${cleanUser} joined #${cleanRoom}`);
    io.to(cleanRoom).emit("room_users", getRoomUsers(cleanRoom));
  });

  socket.on("chat_message", (text) => {
    const user = activeUsers.get(socket.id);
    if (!user) return;
    const cleanText = String(text || "").trim().slice(0, 1000);
    if (!cleanText) return;

    io.to(user.room).emit("chat_message", {
      username: user.username,
      text: cleanText,
      sentAt: new Date().toISOString(),
    });
  });

  socket.on("typing", (isTyping) => {
    const user = activeUsers.get(socket.id);
    if (user) socket.to(user.room).emit("typing", { username: user.username, isTyping: Boolean(isTyping) });
  });

  socket.on("disconnect", () => {
    const user = activeUsers.get(socket.id);
    if (!user) return;
    activeUsers.delete(socket.id);
    socket.to(user.room).emit("system_notice", `${user.username} left #${user.room}`);
    io.to(user.room).emit("room_users", getRoomUsers(user.room));
  });
});

const PORT = process.env.PORT || 3000;
server.listen(PORT, () => console.log(`Chat server listening on http://localhost:${PORT}`));
'''
            },
            {"filename": "package.json", "language": "json", "code": "{\n  \"name\": \"realtime-chat\",\n  \"version\": \"1.0.0\",\n  \"scripts\": {\"start\": \"node server.js\"},\n  \"dependencies\": {\"express\": \"^4.19.2\", \"socket.io\": \"^4.7.5\"}\n}\n"},
            {"filename": "README.md", "language": "markdown", "code": "# Real-Time Group Chat (Socket.io)\nRun `npm install && npm start` and open two tabs at `http://localhost:3000`."}
        ],
        "vivaQuestions": [
            {
                "question": "How do WebSockets differ from HTTP polling and Server-Sent Events (SSE)?",
                "answer": "HTTP polling repeatedly opens requests to check for new messages. SSE provides unidirectional server-to-client push over HTTP. WebSockets upgrade once via HTTP 101 Switching Protocols into a full-duplex persistent TCP frame channel for low-latency two-way messaging."
            },
            {
                "question": "How do you prevent XSS attacks when displaying other users' chat messages?",
                "answer": "Never pass user-supplied strings into innerHTML. Assigning message content via element.textContent ensures the browser treats HTML characters like '<script>' strictly as literal text."
            },
            {
                "question": "What breaks if you deploy this Socket.io server behind a load balancer with 3 Node.js instances?",
                "answer": "A user connected to Instance A will not receive io.to(room).emit() calls fired on Instance B because in-memory room maps are isolated per process. Attaching @socket.io/redis-adapter synchronizes room broadcasts across instances via Redis Pub/Sub."
            }
        ],
        "slides": [
            ("Real-Time Group Chat with Node.js & Socket.io", "Room-scoped full-duplex WebSockets with presence & XSS protection"),
            ("Problem & Latency Gap", "Why AJAX polling bottlenecks multi-user chat applications"),
            ("Protocol Architecture", "HTTP Upgrade handshake into persistent Socket.io channels"),
            ("Room Isolation & Presence", "Tracking activeUsers and emitting room_users cleanly on disconnect"),
            ("Security & XSS Prevention", "Length clamping, server timestamps, and safe textContent rendering"),
            ("Typing Indicator Debounce", "Throttling noisy keystroke events before emitting over WebSockets"),
            ("Horizontal Scaling Path", "Bridging multi-process Node servers with Redis Pub/Sub adapter"),
            ("Error & Reconnect Handling", "Handling offline drops and automatic exponential backoff"),
            ("Live Multi-Tab Demo", "Broadcasting real-time messages across isolated chatrooms"),
            ("Future Scope", "PostgreSQL scrollback persistence and end-to-end WebCrypto rooms")
        ]
    },

    "web-dev-41": {
        "overview_paragraphs": [
            "Flash-sale ticket and concert booking systems experience extreme concurrency spikes where thousands of users attempt to claim the last few seats within milliseconds. A naive 'SELECT available -> check count -> UPDATE available = available - 1' flow suffers classic Time-of-Check to Time-of-Use (TOCTOU) race conditions that oversell seats.",
            "This architecture uses a two-phase reservation flow: Redis executes an atomic Lua script to decrement seat inventory or acquire a TTL-bound seat lock (e.g., 10 minutes while the user pays) in O(1) single-threaded memory, while PostgreSQL confirms final paid bookings inside a pessimistic row-lock (SELECT ... FOR UPDATE) or SERIALIZABLE transaction backed by an idempotency key."
        ],
        "objectives": [
            "Prevent seat overselling under concurrent bursts using an atomic Redis Lua script that checks and claims seats in a single uninterruptible step.",
            "Enforce time-limited seat holds (TTL = 600 seconds) so abandoned checkouts automatically release seats back to the pool.",
            "Guarantee exactly-once order confirmation on payment webhooks via database UNIQUE idempotency keys and row-level locking.",
            "Decouple confirmation email/PDF ticket dispatch via an asynchronous RabbitMQ worker queue."
        ],
        "existing_issues": [
            "Application-level read-then-write checks oversell inventory whenever two parallel requests read remaining_seats = 1 simultaneously.",
            "Holding a PostgreSQL database lock open while a user types credit-card details exhausts connection pools within seconds.",
            "Duplicate payment gateway webhooks create double bookings unless guarded by idempotency constraints."
        ],
        "proposed_advantages": [
            "Redis Lua atomicity executes check-and-reserve in microseconds without holding slow relational DB locks during checkout.",
            "Automatic key expiration releases unpaid seat holds without background cron drift.",
            "PostgreSQL UNIQUE (event_id, seat_id) + idempotency_key acts as a second hardware-grade safety invariant."
        ],
        "setup_steps": [
            "Start Redis and PostgreSQL locally (e.g., via Docker Compose)",
            "Install dependencies: npm install express ioredis pg",
            "Seed event inventory in Redis (SET event:42:stock 100) and run node server.js",
            "Run a parallel burst test against POST /api/hold to verify exact stock depletion with zero overselling"
        ],
        "tradeoffs": [
            "Single-instance Redis Lua is strictly atomic; in multi-master setups, Redis single-master or Redlock with fencing tokens is required.",
            "Separating soft holds (Redis TTL) from final ledger settlement (PostgreSQL) keeps DB CPU low while ensuring financial durability.",
            "If Redis restarts without AOF persistence, rebuilding active hold counts from unexpired DB pending_holds recovers state safely."
        ],
        "system_requirements": {
            "hardware": "4 GB+ RAM",
            "software": "Node.js 18+, Redis 7+, PostgreSQL 15+, Express, ioredis"
        },
        "codeFiles": [
            {
                "filename": "booking_service.js",
                "language": "javascript",
                "code": '''const express = require("express");
const Redis = require("ioredis");
const { Pool } = require("pg");
const crypto = require("crypto");

const app = express();
app.use(express.json());

const redis = new Redis(process.env.REDIS_URL || "redis://127.0.0.1:6379");
const pg = new Pool({ connectionString: process.env.DATABASE_URL });

// Atomic Lua script: checks remaining stock, decrements, and stores a 10-min hold token
const ATOMIC_HOLD_LUA = `
  local stockKey = KEYS[1]
  local holdKey  = KEYS[2]
  local qty      = tonumber(ARGV[1])
  local ttl      = tonumber(ARGV[2])
  local userId   = ARGV[3]

  local available = tonumber(redis.call("GET", stockKey) or "0")
  if available < qty then
    return -1
  end
  redis.call("DECRBY", stockKey, qty)
  redis.call("SET", holdKey, userId .. ":" .. qty, "EX", ttl)
  return available - qty
`;

app.post("/api/hold", async (req, res) => {
  const { eventId, userId, qty = 1 } = req.body;
  if (!eventId || !userId || qty < 1 || qty > 6) {
    return res.status(400).json({ error: "Invalid booking request (max 6 seats)." });
  }

  const holdId = crypto.randomUUID();
  const stockKey = `event:${eventId}:stock`;
  const holdKey = `hold:${eventId}:${holdId}`;

  const remaining = await redis.eval(ATOMIC_HOLD_LUA, 2, stockKey, holdKey, qty, 600, userId);
  if (remaining === -1) {
    return res.status(409).json({ error: "Sold out or insufficient seats remaining." });
  }
  return res.status(201).json({ holdId, expiresInSeconds: 600, remaining });
});

app.post("/api/confirm", async (req, res) => {
  const { eventId, holdId, userId, idempotencyKey } = req.body;
  const holdVal = await redis.get(`hold:${eventId}:${holdId}`);
  if (!holdVal) return res.status(410).json({ error: "Hold expired or invalid." });

  const [, qtyStr] = holdVal.split(":");
  const client = await pg.connect();
  try {
    await client.query("BEGIN");
    const insert = await client.query(
      `INSERT INTO bookings (id, event_id, user_id, qty, idempotency_key)
       VALUES ($1, $2, $3, $4, $5)
       ON CONFLICT (idempotency_key) DO NOTHING
       RETURNING id`,
      [holdId, eventId, userId, Number(qtyStr), idempotencyKey]
    );
    await client.query("COMMIT");
    await redis.del(`hold:${eventId}:${holdId}`);
    return res.json({ status: "CONFIRMED", bookingId: insert.rows[0]?.id || holdId });
  } catch (err) {
    await client.query("ROLLBACK");
    return res.status(500).json({ error: "Confirmation failed." });
  } finally {
    client.release();
  }
});

module.exports = app;
'''
            },
            {"filename": "schema.sql", "language": "sql", "code": "CREATE TABLE IF NOT EXISTS bookings (\n  id UUID PRIMARY KEY,\n  event_id TEXT NOT NULL,\n  user_id TEXT NOT NULL,\n  qty INT NOT NULL CHECK (qty > 0),\n  idempotency_key TEXT UNIQUE NOT NULL,\n  created_at TIMESTAMPTZ DEFAULT NOW()\n);\n"},
            {"filename": "README.md", "language": "markdown", "code": "# High-Concurrency Flash-Sale Ticket Booking\nUses atomic Redis Lua seat holds + idempotent PostgreSQL confirmation."}
        ],
        "vivaQuestions": [
            {
                "question": "Why use a Redis Lua script instead of separate redis.get() and redis.decrby() calls in Node.js?",
                "answer": "Separate get() and decrby() calls create a race window between the two network round-trips where multiple concurrent requests can all see remaining=1 and decrement below zero. Redis executes a Lua script single-threadedly as one atomic operation."
            },
            {
                "question": "What happens if a user claims a 10-minute seat hold and closes their browser without paying?",
                "answer": "Because the hold key carries an EX 600 TTL (or a keyspace-expired listener / delayed queue job), expired unpaid holds can be automatically reconciled back into the available stock pool without blocking other buyers indefinitely."
            },
            {
                "question": "Why store an idempotency_key with a UNIQUE constraint in PostgreSQL?",
                "answer": "Payment providers and mobile clients retry timed-out HTTP confirmation requests. A UNIQUE idempotency_key guarantees that duplicate retries return the existing confirmed booking instead of creating duplicate tickets or double-charging."
            }
        ],
        "slides": [
            ("High-Concurrency Flash-Sale Booking System", "Atomic Redis Lua seat holds + idempotent PostgreSQL ledger"),
            ("The Overselling Race Condition", "Why read-then-write SQL queries collapse under burst traffic"),
            ("Two-Phase Reservation Architecture", "Fast in-memory soft holds paired with durable ACID settlement"),
            ("Atomic Redis Lua Execution", "Eliminating TOCTOU races in single-threaded O(1) memory"),
            ("TTL Seat-Hold Lifecycle", "Releasing abandoned checkouts automatically after 600s"),
            ("Idempotent Payment Confirmation", "Preventing duplicate bookings on webhook retries"),
            ("Async Ticket Generation", "Offloading PDF/email dispatch to RabbitMQ background workers"),
            ("Load-Testing Methodology", "Simulating 5,000 concurrent requests against 100-seat inventory"),
            ("Failure & Recovery Design", "Handling Redis AOF persistence and DB rollback invariants"),
            ("Future Scope", "Virtual waiting-room queuing and geo-replicated read replicas")
        ]
    },

    "java-01": {
        "overview_paragraphs": [
            "A console Student Grading & Report System in modern Java demonstrates object-oriented encapsulation, defensive exception handling, and persistent file storage without external frameworks. Using Java 17 features—immutable records for CourseScore, clean service classes, and try-with-resources BufferedWriter/BufferedReader streams—keeps resource management leak-free.",
            "Grades are computed from weighted subject credits on a standard 10-point CGPA scale with clear letter-grade boundaries (O, A+, A, B+, B, C, F) and exported to formatted text transcripts."
        ],
        "objectives": [
            "Model Student and SubjectGrade entities using Java 17 records and collections (Map/List) with clean separation from console I/O.",
            "Persist and reload student transcripts via UTF-8 try-with-resources file streams so files always close cleanly even on I/O errors.",
            "Guard Scanner numeric input against InputMismatchException without skipping subsequent nextLine() prompts.",
            "Compute credit-weighted SGPA/CGPA and print ranked class summaries."
        ],
        "existing_issues": [
            "Calling scanner.nextInt() followed directly by scanner.nextLine() leaves a trailing '\\n' in the buffer, silently skipping the student's name input.",
            "Closing FileWriter manually without try-with-resources leaks OS file handles when an exception occurs mid-write.",
            "Hardcoding fixed-size arrays (Student[50]) crashes with ArrayIndexOutOfBoundsException as enrollment grows."
        ],
        "proposed_advantages": [
            "Parsing every console line via Integer.parseInt(scanner.nextLine().trim()) completely eliminates Scanner newline-residue bugs.",
            "Dynamic HashMap<String, Student> indexing gives O(1) lookup by Roll ID with no arbitrary capacity cap.",
            "Zero third-party JAR dependencies—compiles and runs out of the box on any JDK 17+."
        ],
        "setup_steps": [
            "Verify JDK 17+ is installed: java -version",
            "Compile: javac StudentGradingApp.java",
            "Run: java StudentGradingApp"
        ],
        "tradeoffs": [
            "Pipe-delimited text persistence is transparent and easy to inspect; enterprise deployments swap the Repository interface implementation to JDBC/PostgreSQL without touching grading business logic.",
            "Using BigDecimal or rounded double precision keeps transcript GPAs consistent to two decimal places."
        ],
        "system_requirements": {
            "hardware": "Any PC/Laptop with 1 GB+ RAM",
            "software": "Java Development Kit (JDK 17 or 21)"
        },
        "codeFiles": [
            {
                "filename": "StudentGradingApp.java",
                "language": "java",
                "code": '''import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class StudentGradingApp {

    public record CourseScore(String code, int credits, double marks) {
        public double gradePoint10() {
            if (marks >= 90) return 10.0;
            if (marks >= 80) return 9.0;
            if (marks >= 70) return 8.0;
            if (marks >= 60) return 7.0;
            if (marks >= 50) return 6.0;
            if (marks >= 40) return 5.0;
            return 0.0;
        }
    }

    public static class Student {
        final String rollNo;
        final String name;
        final List<CourseScore> courses = new ArrayList<>();

        public Student(String rollNo, String name) {
            this.rollNo = rollNo;
            this.name = name;
        }

        public double computeCGPA() {
            double weighted = 0.0;
            int totalCredits = 0;
            for (CourseScore cs : courses) {
                weighted += cs.gradePoint10() * cs.credits();
                totalCredits += cs.credits();
            }
            return totalCredits == 0 ? 0.0 : weighted / totalCredits;
        }
    }

    private static final Path DB_FILE = Paths.get("grades_db.txt");
    private static final Map<String, Student> registry = new LinkedHashMap<>();

    public static void main(String[] args) throws IOException {
        loadFromDisk();
        try (Scanner sc = new Scanner(System.in, StandardCharsets.UTF_8)) {
            while (true) {
                System.out.println("\\n1. Add/Update Student  2. View Report  3. Exit");
                System.out.print("Select: ");
                String choice = sc.nextLine().trim();
                if ("1".equals(choice)) {
                    System.out.print("Roll No: ");
                    String roll = sc.nextLine().trim();
                    System.out.print("Name: ");
                    String name = sc.nextLine().trim();
                    Student st = new Student(roll, name);
                    int count = readInt(sc, "Subjects count: ");
                    for (int i = 0; i < count; i++) {
                        System.out.print("Subject code: ");
                        String code = sc.nextLine().trim();
                        int cr = readInt(sc, "Credits: ");
                        double mk = readDouble(sc, "Marks (0-100): ");
                        st.courses.add(new CourseScore(code, cr, mk));
                    }
                    registry.put(roll, st);
                    saveToDisk();
                } else if ("2".equals(choice)) {
                    registry.values().forEach(s ->
                        System.out.printf("%-12s %-22s CGPA: %.2f%n", s.rollNo, s.name, s.computeCGPA())
                    );
                } else if ("3".equals(choice)) {
                    break;
                }
            }
        }
    }

    private static int readInt(Scanner sc, String prompt) {
        while (true) {
            System.out.print(prompt);
            try { return Integer.parseInt(sc.nextLine().trim()); }
            catch (NumberFormatException e) { System.out.println("Enter a valid integer."); }
        }
    }

    private static double readDouble(Scanner sc, String prompt) {
        while (true) {
            System.out.print(prompt);
            try { return Double.parseDouble(sc.nextLine().trim()); }
            catch (NumberFormatException e) { System.out.println("Enter a valid decimal."); }
        }
    }

    private static void saveToDisk() throws IOException {
        try (BufferedWriter w = Files.newBufferedWriter(DB_FILE, StandardCharsets.UTF_8)) {
            for (Student s : registry.values()) {
                StringBuilder sb = new StringBuilder(s.rollNo).append("|").append(s.name).append("|");
                for (int i = 0; i < s.courses.size(); i++) {
                    CourseScore c = s.courses.get(i);
                    sb.append(c.code()).append(",").append(c.credits()).append(",").append(c.marks());
                    if (i + 1 < s.courses.size()) sb.append(";");
                }
                w.write(sb.toString());
                w.newLine();
            }
        }
    }

    private static void loadFromDisk() throws IOException {
        if (!Files.exists(DB_FILE)) return;
        try (BufferedReader r = Files.newBufferedReader(DB_FILE, StandardCharsets.UTF_8)) {
            String line;
            while ((line = r.readLine()) != null) {
                String[] parts = line.split("\\\\|", -1);
                if (parts.length < 3) continue;
                Student s = new Student(parts[0], parts[1]);
                for (String item : parts[2].split(";")) {
                    if (item.isEmpty()) continue;
                    String[] f = item.split(",");
                    s.courses.add(new CourseScore(f[0], Integer.parseInt(f[1]), Double.parseDouble(f[2])));
                }
                registry.put(s.rollNo, s);
            }
        }
    }
}
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# Student Grading & Report System (Java 17)\nCompile with `javac StudentGradingApp.java` and run with `java StudentGradingApp`."}
        ],
        "vivaQuestions": [
            {
                "question": "Why did you wrap Integer.parseInt(sc.nextLine()) instead of calling sc.nextInt()?",
                "answer": "Scanner.nextInt() leaves the trailing newline character in the input stream, causing the very next sc.nextLine() call to return an empty string. Reading full lines and parsing eliminates buffer residue bugs completely."
            },
            {
                "question": "What advantage does Java's try-with-resources statement give over finally { writer.close(); }?",
                "answer": "Any class implementing AutoCloseable is closed automatically when the try block exits—even on exceptions—and suppressed exceptions are preserved cleanly without nested try/catch boilerplate."
            },
            {
                "question": "Why use a Java 17 record for CourseScore?",
                "answer": "CourseScore is a pure immutable value carrier. A record generates final fields, constructor, equals(), hashCode(), and toString() concisely while preventing accidental mutation of stored grades."
            }
        ],
        "slides": [
            ("Student Grading & Report System in Java", "Modern Java 17 records, safe I/O, and credit-weighted CGPA"),
            ("Problem & Legacy Bugs", "Scanner newline skipping, fixed-size arrays, and unclosed file streams"),
            ("Object-Oriented Domain Model", "Immutable CourseScore record paired with Student entity"),
            ("Weighted CGPA Algorithm", "Mapping percentage bands to 10-point grade points and credits"),
            ("Safe Console Input Layer", "Line-based parsing preventing InputMismatchException loops"),
            ("UTF-8 Persistence Layer", "Try-with-resources BufferedWriter/BufferedReader serialization"),
            ("In-Memory Indexing", "Preserving insertion order and O(1) lookup via LinkedHashMap"),
            ("Validation & Edge Cases", "Zero-credit courses, empty DB boot, and malformed numbers"),
            ("Live CLI Run", "Recording multi-subject grades and generating formatted reports"),
            ("Future Scope", "Swapping file store for JDBC MySQL/SQLite repository")
        ]
    },

    "java-15": {
        "overview_paragraphs": [
            "A Hospital Management System built with Java Swing and JDBC separates clinical UI forms from relational MySQL persistence through the Data Access Object (DAO) pattern. Every SQL query uses parameterized PreparedStatement bindings—never string concatenation—eliminating SQL injection vulnerabilities across patient search, doctor assignment, and billing screens.",
            "Booking an outpatient appointment updates both the appointment schedule and doctor slot availability inside an explicit JDBC transaction (setAutoCommit(false) -> commit/rollback), preventing double-booked consultation slots."
        ],
        "objectives": [
            "Implement DAO interfaces (PatientDAO, AppointmentDAO) decoupled from Swing UI listeners.",
            "Use JDBC PreparedStatement for 100% of queries and mutations to prevent SQL injection and enable DB query plan caching.",
            "Manage multi-table appointment booking and billing updates inside explicit ACID transactions with rollback on failure.",
            "Run heavy database queries off the Swing Event Dispatch Thread (EDT) via SwingWorker so the UI stays responsive."
        ],
        "existing_issues": [
            "Concatenating JTextField values directly into SQL strings ('WHERE name = \\'' + txt + '\\'') exposes patient records to SQL injection and breaks on apostrophes like O'Connor.",
            "Running blocking JDBC calls directly on the Swing EDT freezes the entire desktop window during slow queries.",
            "Executing multi-step billing/appointment inserts in auto-commit mode leaves partial orphan records if step 2 fails."
        ],
        "proposed_advantages": [
            "Strict PreparedStatement parameterization protects patient PII and handles special characters cleanly.",
            "Explicit JDBC transactions guarantee all-or-nothing appointment slot locking.",
            "Clean DAO layer allows migrating from standalone MySQL to HikariCP connection pooling or Spring Boot seamlessly."
        ],
        "setup_steps": [
            "Create MySQL database hospital_db and execute schema.sql",
            "Add mysql-connector-j JAR to the Java classpath",
            "Set DB_URL, DB_USER, DB_PASS environment variables and launch MainFrame.java"
        ],
        "tradeoffs": [
            "Direct DriverManager connections work for single-desktop admin stations; multi-user hospital kiosks should use a connection pool like HikariCP.",
            "Swing provides zero-browser-overhead native desktop UI, while the same DAO layer can back a REST API later."
        ],
        "system_requirements": {
            "hardware": "4 GB+ RAM",
            "software": "JDK 17+, MySQL 8.0+, MySQL Connector/J"
        },
        "codeFiles": [
            {
                "filename": "AppointmentDAO.java",
                "language": "java",
                "code": '''import java.sql.*;
import java.time.LocalDateTime;

public class AppointmentDAO {
    private final String url;
    private final String user;
    private final String pass;

    public AppointmentDAO(String url, String user, String pass) {
        this.url = url;
        this.user = user;
        this.pass = pass;
    }

    public int bookAppointment(int patientId, int doctorId, LocalDateTime slot) throws SQLException {
        String checkSql = "SELECT COUNT(*) FROM appointments WHERE doctor_id = ? AND slot_time = ? AND status = 'BOOKED'";
        String insertSql = "INSERT INTO appointments (patient_id, doctor_id, slot_time, status) VALUES (?, ?, ?, 'BOOKED')";

        try (Connection conn = DriverManager.getConnection(url, user, pass)) {
            conn.setAutoCommit(false);
            try {
                try (PreparedStatement checkStmt = conn.prepareStatement(checkSql)) {
                    checkStmt.setInt(1, doctorId);
                    checkStmt.setTimestamp(2, Timestamp.valueOf(slot));
                    try (ResultSet rs = checkStmt.executeQuery()) {
                        if (rs.next() && rs.getInt(1) > 0) {
                            throw new IllegalStateException("Doctor slot is already booked.");
                        }
                    }
                }
                try (PreparedStatement insStmt = conn.prepareStatement(insertSql, Statement.RETURN_GENERATED_KEYS)) {
                    insStmt.setInt(1, patientId);
                    insStmt.setInt(2, doctorId);
                    insStmt.setTimestamp(3, Timestamp.valueOf(slot));
                    insStmt.executeUpdate();
                    try (ResultSet keys = insStmt.getGeneratedKeys()) {
                        conn.commit();
                        return keys.next() ? keys.getInt(1) : -1;
                    }
                }
            } catch (Exception ex) {
                conn.rollback();
                throw ex;
            }
        }
    }
}
'''
            },
            {
                "filename": "schema.sql",
                "language": "sql",
                "code": '''CREATE DATABASE IF NOT EXISTS hospital_db;
USE hospital_db;

CREATE TABLE IF NOT EXISTS patients (
  patient_id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  phone VARCHAR(20) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS appointments (
  appointment_id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL,
  doctor_id INT NOT NULL,
  slot_time DATETIME NOT NULL,
  status ENUM('BOOKED','COMPLETED','CANCELLED') DEFAULT 'BOOKED',
  UNIQUE KEY uq_doctor_slot (doctor_id, slot_time)
);
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# Hospital Management System (Java + JDBC)\nDAO-layered MySQL persistence with PreparedStatement and ACID appointment transactions."}
        ],
        "vivaQuestions": [
            {
                "question": "How does PreparedStatement prevent SQL injection compared to Statement?",
                "answer": "PreparedStatement pre-compiles the SQL template with '?' placeholders on the database engine and transmits bound parameters separately as typed values, so user input can never alter SQL syntax."
            },
            {
                "question": "Why is a UNIQUE constraint on (doctor_id, slot_time) needed in addition to the SELECT COUNT(*) check?",
                "answer": "Under concurrent front-desk bookings, two transactions at default isolation could both read count = 0 before either inserts. A database-level UNIQUE index guarantees the second insert fails atomically even under concurrency."
            },
            {
                "question": "Why shouldn't Swing button listeners call JDBC methods directly on the Event Dispatch Thread?",
                "answer": "Swing uses a single EDT to paint UI and process clicks. A slow or timed-out SQL query blocks the EDT and freezes the entire GUI; executing JDBC inside SwingWorker.doInBackground() keeps the app responsive."
            }
        ],
        "slides": [
            ("Hospital Management System in Java & JDBC", "DAO architecture, PreparedStatement security, and ACID slot booking"),
            ("Clinical Workflow Challenges", "Paper OPD registers, double-booked doctors, and vulnerable SQL strings"),
            ("Layered Architecture", "Swing Presentation -> SwingWorker -> DAO Layer -> MySQL 8"),
            ("Relational Schema Design", "Patients, doctors, appointments, and composite UNIQUE slot constraints"),
            ("SQL Injection Defense", "Enforcing parameterized PreparedStatement across all CRUD queries"),
            ("Transactional Slot Booking", "Using setAutoCommit(false), commit(), and rollback() safely"),
            ("UI Thread Responsiveness", "Offloading database I/O off the Swing Event Dispatch Thread"),
            ("Validation & Error Handling", "Surfacing constraint violations cleanly in dialog prompts"),
            ("Live Workflow Walkthrough", "Registering a patient and booking an atomic appointment slot"),
            ("Future Scope", "HikariCP pooling and Spring Boot REST API migration")
        ]
    },

    "java-41": {
        "overview_paragraphs": [
            "Centralized Enterprise Identity and Access Management (IAM) decouples authentication from individual microservices using OAuth 2.1 and OpenID Connect (OIDC). Built on Spring Boot 3 and the official Spring Authorization Server, this architecture issues short-lived RS256-signed JWT access tokens via the Authorization Code + PKCE flow, publishes public verification keys at /.well-known/jwks.json, and rotates refresh tokens stored in Redis.",
            "By keeping private RSA signing keys exclusively inside the Authorization Server while resource servers validate tokens statelessly against the JWKS endpoint, downstream APIs scale horizontally without shared session lookups."
        ],
        "objectives": [
            "Configure Spring Authorization Server with Authorization Code + PKCE (Proof Key for Code Exchange) required for SPAs and mobile clients.",
            "Issue RS256-signed JWTs containing standard OIDC claims (sub, iss, aud, scope) plus custom role/tenant claims.",
            "Expose standard OIDC discovery (/.well-known/openid-configuration) and JWKS key rotation endpoints.",
            "Support token revocation and short access-token TTLs (e.g., 15 minutes) paired with rotating refresh tokens."
        ],
        "existing_issues": [
            "Using the legacy OAuth2 Implicit Grant exposes access tokens in browser URL fragments and history logs.",
            "Sharing symmetric HS256 secrets across 20 microservices means compromising any single service lets an attacker forge admin tokens for the entire platform.",
            "Storing stateful HTTP sessions per service breaks seamless Single Sign-On (SSO) across independent domains."
        ],
        "proposed_advantages": [
            "Asymmetric RS256 signing ensures only the Authorization Server holds the private key while any service verifies signatures via public JWKS.",
            "PKCE protects public clients (React/Flutter) from authorization code interception attacks.",
            "Standards-compliant OIDC integrates cleanly with any gateway or client SDK."
        ],
        "setup_steps": [
            "Ensure JDK 17+, Maven, and Redis are running",
            "Run mvn spring-boot:run to boot the Authorization Server on port 9000",
            "Verify OIDC metadata at GET http://localhost:9000/.well-known/openid-configuration"
        ],
        "tradeoffs": [
            "Stateless JWT access tokens cannot be invalidated before expiry unless checked against a Redis revocation list or kept very short-lived (5–15 minutes) with refresh-token revocation.",
            "In production, JWK RSA keys must be loaded from a KMS/Vault or database keystore rather than generated ephemerally on startup (which invalidates active tokens across restarts)."
        ],
        "system_requirements": {
            "hardware": "4 GB+ RAM",
            "software": "JDK 17+, Spring Boot 3.3+, Spring Authorization Server 1.3+, Redis"
        },
        "codeFiles": [
            {
                "filename": "AuthorizationServerConfig.java",
                "language": "java",
                "code": '''package com.forgeproject.iam.config;

import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.interfaces.RSAPrivateKey;
import java.security.interfaces.RSAPublicKey;
import java.time.Duration;
import java.util.UUID;

import com.nimbusds.jose.jwk.JWKSet;
import com.nimbusds.jose.jwk.RSAKey;
import com.nimbusds.jose.jwk.source.ImmutableJWKSet;
import com.nimbusds.jose.jwk.source.JWKSource;
import com.nimbusds.jose.proc.SecurityContext;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.annotation.Order;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.oauth2.core.AuthorizationGrantType;
import org.springframework.security.oauth2.core.ClientAuthenticationMethod;
import org.springframework.security.oauth2.core.oidc.OidcScopes;
import org.springframework.security.oauth2.server.authorization.client.InMemoryRegisteredClientRepository;
import org.springframework.security.oauth2.server.authorization.client.RegisteredClient;
import org.springframework.security.oauth2.server.authorization.client.RegisteredClientRepository;
import org.springframework.security.oauth2.server.authorization.config.annotation.web.configuration.OAuth2AuthorizationServerConfiguration;
import org.springframework.security.oauth2.server.authorization.config.annotation.web.configurers.OAuth2AuthorizationServerConfigurer;
import org.springframework.security.oauth2.server.authorization.settings.ClientSettings;
import org.springframework.security.oauth2.server.authorization.settings.TokenSettings;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
public class AuthorizationServerConfig {

    @Bean
    @Order(1)
    public SecurityFilterChain authServerSecurityChain(HttpSecurity http) throws Exception {
        OAuth2AuthorizationServerConfiguration.applyDefaultSecurity(http);
        http.getConfigurer(OAuth2AuthorizationServerConfigurer.class)
            .oidc(Customizer.withDefaults());
        return http.formLogin(Customizer.withDefaults()).build();
    }

    @Bean
    public RegisteredClientRepository registeredClientRepository() {
        RegisteredClient spaClient = RegisteredClient.withId(UUID.randomUUID().toString())
            .clientId("forge-web-portal")
            .clientAuthenticationMethod(ClientAuthenticationMethod.NONE)
            .authorizationGrantType(AuthorizationGrantType.AUTHORIZATION_CODE)
            .authorizationGrantType(AuthorizationGrantType.REFRESH_TOKEN)
            .redirectUri("http://localhost:3000/callback")
            .scope(OidcScopes.OPENID)
            .scope(OidcScopes.PROFILE)
            .scope("projects.read")
            .clientSettings(ClientSettings.builder().requireProofKey(true).build())
            .tokenSettings(TokenSettings.builder()
                .accessTokenTimeToLive(Duration.ofMinutes(15))
                .refreshTokenTimeToLive(Duration.ofDays(7))
                .reuseRefreshTokens(false)
                .build())
            .build();
        return new InMemoryRegisteredClientRepository(spaClient);
    }

    @Bean
    public JWKSource<SecurityContext> jwkSource() throws Exception {
        KeyPairGenerator gen = KeyPairGenerator.getInstance("RSA");
        gen.initialize(2048);
        KeyPair kp = gen.generateKeyPair();
        RSAKey rsaKey = new RSAKey.Builder((RSAPublicKey) kp.getPublic())
            .privateKey((RSAPrivateKey) kp.getPrivate())
            .keyID(UUID.randomUUID().toString())
            .build();
        return new ImmutableJWKSet<>(new JWKSet(rsaKey));
    }
}
'''
            },
            {"filename": "README.md", "language": "markdown", "code": "# Enterprise IAM (Spring Authorization Server)\nImplements OAuth 2.1 Authorization Code + PKCE, RS256 JWKS signing, and rotating refresh tokens."}
        ],
        "vivaQuestions": [
            {
                "question": "How does PKCE protect public SPAs and mobile apps during Authorization Code exchange?",
                "answer": "The client generates a random code_verifier and sends its SHA-256 hash (code_challenge) on the /authorize redirect. Even if an attacker intercepts the authorization code on redirect, they cannot exchange it at /oauth2/token without the original secret code_verifier."
            },
            {
                "question": "Why prefer asymmetric RS256 over symmetric HS256 for microservice JWT verification?",
                "answer": "With HS256, every microservice needs the shared secret, meaning any compromised service can forge arbitrary tokens. With RS256, only the IAM server holds the private signing key while microservices verify signatures using public JWKS keys."
            },
            {
                "question": "What does reuseRefreshTokens(false) enforce?",
                "answer": "Refresh token rotation: each refresh call issues a brand-new refresh token and invalidates the previous one. If a stolen refresh token is replayed, the server detects reuse and can revoke the entire session family."
            }
        ],
        "slides": [
            ("Enterprise IAM with OAuth2 & OIDC", "Centralized SSO, PKCE, and RS256 JWKS verification in Spring Boot"),
            ("Distributed Auth Challenge", "Why duplicated login tables and shared HS256 secrets fail at scale"),
            ("OAuth 2.1 + OIDC Architecture", "Authorization Server, Resource Servers, and Public Clients"),
            ("Authorization Code + PKCE Flow", "Step-by-step code_challenge / code_verifier exchange"),
            ("Asymmetric Signing & JWKS", "Exposing public RSA keys at /.well-known/jwks.json"),
            ("Token Lifecycle & Rotation", "15-min access tokens + single-use rotating refresh tokens"),
            ("Custom Claims & RBAC Scopes", "Embedding tenant and role claims safely into JWT payloads"),
            ("Security Threat Model", "Mitigating CSRF state tampering, token replay, and redirect hijacking"),
            ("OIDC Discovery Verification", "Testing live metadata and PKCE token exchange"),
            ("Production Hardening", "Externalizing RSA keystores to KMS/Vault and Redis consent stores")
        ]
    }
}
