import shutil
from pathlib import Path

import pandas as pd
from docx import Document as DocxDocument
from pypdf import PdfReader

from langchain_core.documents import Document

from config import DATA_DIR


def read_pdf(path: Path) -> list[Document]:
    reader = PdfReader(str(path))
    documents = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": path.name,
                        "page": page_number,
                    },
                )
            )

    return documents


def read_docx(path: Path) -> list[Document]:
    doc = DocxDocument(str(path))

    paragraphs = [
        paragraph.text.strip()
        for paragraph in doc.paragraphs
        if paragraph.text.strip()
    ]

    for table in doc.tables:
        for row in table.rows:
            values = [cell.text.strip() for cell in row.cells]
            paragraphs.append(" | ".join(values))

    text = "\n".join(paragraphs)

    if not text.strip():
        return []

    return [
        Document(
            page_content=text,
            metadata={"source": path.name},
        )
    ]


def read_txt(path: Path) -> list[Document]:
    text = path.read_text(
        encoding="utf-8",
        errors="ignore",
    )

    if not text.strip():
        return []

    return [
        Document(
            page_content=text,
            metadata={"source": path.name},
        )
    ]


def read_csv(path: Path) -> list[Document]:
    dataframe = pd.read_csv(path)
    documents = []

    for row_number, row in dataframe.fillna("").iterrows():
        content = "\n".join(
            f"{column}: {value}"
            for column, value in row.items()
            if str(value).strip()
        )

        if content:
            documents.append(
                Document(
                    page_content=content,
                    metadata={
                        "source": path.name,
                        "row": int(row_number) + 2,
                    },
                )
            )

    return documents


def load_documents(uploaded_files) -> list[Document]:
    shutil.rmtree(DATA_DIR, ignore_errors=True)
    DATA_DIR.mkdir(exist_ok=True)

    documents = []

    for uploaded_file in uploaded_files:
        safe_name = Path(uploaded_file.name).name
        file_path = DATA_DIR / safe_name

        file_path.write_bytes(uploaded_file.getvalue())

        suffix = file_path.suffix.lower()

        if suffix == ".pdf":
            documents.extend(read_pdf(file_path))

        elif suffix == ".docx":
            documents.extend(read_docx(file_path))

        elif suffix == ".txt":
            documents.extend(read_txt(file_path))

        elif suffix == ".csv":
            documents.extend(read_csv(file_path))

        else:
            raise ValueError(
                f"Unsupported file type: {suffix}"
            )

    if not documents:
        raise ValueError(
            "No readable text was found in the uploaded files."
        )

    return documents