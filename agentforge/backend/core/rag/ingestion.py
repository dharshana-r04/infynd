from __future__ import annotations

from pathlib import Path

from docx import Document as DocxDocument
from langchain_text_splitters import RecursiveCharacterTextSplitter
from openpyxl import load_workbook
from pypdf import PdfReader

from backend.core.rag.embedder import embed_batch
from backend.core.rag.vector_store import add_documents


def _read_pdf(file_path: Path) -> str:
    reader = PdfReader(str(file_path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def _read_docx(file_path: Path) -> str:
    doc = DocxDocument(str(file_path))
    return "\n".join(p.text for p in doc.paragraphs if p.text)


def _read_xlsx(file_path: Path) -> str:
    wb = load_workbook(filename=str(file_path), read_only=True, data_only=True)
    rows: list[str] = []
    for sheet in wb.worksheets:
        rows.append(f"Sheet: {sheet.title}")
        for row in sheet.iter_rows(values_only=True):
            values = [str(cell).strip() for cell in row if cell is not None and str(cell).strip()]
            if values:
                rows.append(" | ".join(values))
    return "\n".join(rows)


def _read_txt(file_path: Path) -> str:
    return file_path.read_text(encoding="utf-8", errors="ignore")


def _load_file_text(file_path: Path) -> str:
    extension = file_path.suffix.lower()
    if extension == ".pdf":
        return _read_pdf(file_path)
    if extension == ".docx":
        return _read_docx(file_path)
    if extension == ".xlsx":
        return _read_xlsx(file_path)
    if extension == ".txt":
        return _read_txt(file_path)
    raise ValueError(f"Unsupported file type: {extension}")


def ingest_file(agent_id: str, file_path: str) -> int:
    path = Path(file_path)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    raw_text = _load_file_text(path).strip()
    if not raw_text:
        return 0

    splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=64)
    chunks = splitter.split_text(raw_text)
    embeddings = embed_batch(chunks)
    metadatas = [
        {
            "agent_id": agent_id,
            "source_file": path.name,
            "chunk_index": idx,
        }
        for idx, _ in enumerate(chunks)
    ]

    return add_documents(agent_id=agent_id, chunks=chunks, embeddings=embeddings, metadatas=metadatas)
