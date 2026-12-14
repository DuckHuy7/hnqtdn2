import os
from typing import Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool

try:
    from docx import Document as DocxDocument
except Exception:
    DocxDocument = None


class LocalDocSearchInput(BaseModel):
    query: str = Field(..., description="Từ khóa hoặc chủ đề cần tìm trong tài liệu nội bộ của dự án.")
    max_files: int = Field(default=5, description="Số file khớp tối đa cần đọc nội dung.")


class LocalDocumentSearchTool(BaseTool):
    name: str = "Search Local Project Documents"
    description: str = (
        "Tự động tìm kiếm và đọc nội dung từ các tài liệu có sẵn trong thư mục dự án "
        "(.md, .txt, .docx, .csv, .json) để lấy dữ liệu, thuật ngữ, brand guideline hoặc tài liệu tham khảo."
    )
    args_schema: Type[BaseModel] = LocalDocSearchInput

    def _read_file_text(self, filepath: str) -> str:
        ext = os.path.splitext(filepath)[1].lower()
        try:
            if ext in {".md", ".txt", ".csv", ".json", ".log"}:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    return f.read()
            if ext == ".docx" and DocxDocument is not None:
                doc = DocxDocument(filepath)
                return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        except Exception:
            return ""
        return ""

    def _run(self, query: str, max_files: int = 5) -> str:
        keywords = [k.strip().lower() for k in query.split() if len(k.strip()) >= 2]
        skip_dirs = {".git", "__pycache__", "venv", ".venv", "env", "node_modules"}
        allowed_exts = {".md", ".txt", ".docx", ".csv", ".json"}

        matches = []
        for root, dirs, files in os.walk("."):
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            for fname in files:
                ext = os.path.splitext(fname)[1].lower()
                if ext not in allowed_exts:
                    continue
                fpath = os.path.join(root, fname)
                content = self._read_file_text(fpath)
                if not content:
                    continue

                lower_content = content.lower()
                score = sum(lower_content.count(kw) for kw in keywords) if keywords else 1
                if score > 0:
                    # Trích đoạn quanh từ khóa đầu tiên nếu có
                    snippet = content[:1800]
                    if keywords:
                        for kw in keywords:
                            idx = lower_content.find(kw)
                            if idx != -1:
                                start = max(0, idx - 300)
                                snippet = content[start:start + 1800]
                                break
                    matches.append((score, fpath, snippet.strip()))

        if not matches:
            return f"Không tìm thấy tài liệu nội bộ nào khớp với từ khóa '{query}'. Hãy tiếp tục dùng Web Search hoặc suy luận dựa trên brief hiện có."

        matches.sort(key=lambda x: x[0], reverse=True)
        selected = matches[:max_files]
        parts = [f"Tìm thấy {len(matches)} tài liệu liên quan (hiển thị {len(selected)} file phù hợp nhất):"]
        for _, fpath, snippet in selected:
            parts.append(f"\n--- File: {fpath} ---\n{snippet}")
        return "\n".join(parts)