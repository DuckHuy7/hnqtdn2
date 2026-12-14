import os
import re
from datetime import datetime
from typing import Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


class WebSearchInput(BaseModel):
    query: str = Field(..., description="Từ khóa hoặc câu hỏi cần tra cứu trực tiếp trên Google.")


class GoogleDirectSearchTool(BaseTool):
    name: str = "google_direct_search"
    description: str = (
        "Tra cứu trực tiếp nguồn thông tin vô hạn trên Google theo thời gian thực "
        "(số liệu thị trường 2026, đối thủ cạnh tranh, xu hướng ngành, hành vi khách hàng, giá cả, từ khóa) "
        "và trả về thông tin kèm nguồn trích dẫn."
    )
    args_schema: Type[BaseModel] = WebSearchInput

    def _run(self, query: str) -> str:
        results_blocks = []

        # 1. Nguồn chính: Google Search Grounding trực tiếp qua Gemini API (không giới hạn chủ đề)
        gemini_key = os.getenv("GEMINI_API_KEY")
        if gemini_key:
            try:
                from google import genai
                client = genai.Client(api_key=gemini_key)
                resp = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=(
                        f"Hãy tra cứu trực tiếp trên Google và tổng hợp thông tin thực tế, chính xác, cập nhật nhất "
                        f"cho truy vấn sau (nêu rõ số liệu, tên thương hiệu/đối thủ thực tế, xu hướng cụ thể và nguồn tham khảo):\n"
                        f"Truy vấn: {query}"
                    ),
                    config={"tools": [{"google_search": {}}]},
                )
                if resp and resp.text:
                    sources_list = []
                    try:
                        cand = resp.candidates[0]
                        g_meta = getattr(cand, "grounding_metadata", None)
                        chunks = getattr(g_meta, "grounding_chunks", None) or []
                        for ch in chunks[:6]:
                            web = getattr(ch, "web", None)
                            if web and getattr(web, "uri", None):
                                title = getattr(web, "title", "") or web.uri
                                sources_list.append(f"- {title}: {web.uri}")
                    except Exception:
                        pass

                    block = f"[KẾT QUẢ GOOGLE SEARCH TRỰC TIẾP]:\n{resp.text.strip()}"
                    if sources_list:
                        block += "\n\n[NGUỒN GOOGLE ĐÃ ĐỐI CHIẾU]:\n" + "\n".join(sources_list)
                    results_blocks.append(block)
            except Exception as e:
                results_blocks.append(f"[Lưu ý Google Grounding]: {e}")

        # 2. Nguồn bổ sung: Tavily Search (nếu có cấu hình key)
        tavily_key = os.getenv("TAVILY_API_KEY")
        if tavily_key:
            try:
                from tavily import TavilyClient
                t_client = TavilyClient(api_key=tavily_key)
                res = t_client.search(query=query, search_depth="advanced", max_results=5)
                items = []
                for r in res.get("results", []):
                    items.append(
                        f"- {r.get('title', 'Nguồn web')} ({r.get('url', '')}): {r.get('content', '')[:320]}"
                    )
                if items:
                    results_blocks.append("[DỮ LIỆU BỔ SUNG TỪ TAVILY]:\n" + "\n".join(items))
            except Exception:
                pass

        if not results_blocks:
            return "Không thể kết nối Google Search lúc này do thiếu GEMINI_API_KEY."

        return "\n\n---\n\n".join(results_blocks)


class ExportDocxInput(BaseModel):
    title: str = Field(..., description="Tiêu đề hồ sơ chiến dịch.")
    content: str = Field(..., description="Nội dung Markdown đầy đủ cần xuất ra Word.")
    filename_prefix: str = Field(default="campaign", description="Tiền tố tên file.")
    ui_images: list = Field(default_factory=list, description="Danh sách đường dẫn ảnh UI cần chèn.")


class ExportCampaignDocxTool(BaseTool):
    name: str = "export_campaign_docx"
    description: str = "Xuất hồ sơ chiến dịch hoàn chỉnh kèm hình ảnh UI ra file Microsoft Word (.docx)."
    args_schema: Type[BaseModel] = ExportDocxInput

    def _run(
        self,
        title: str,
        content: str,
        filename_prefix: str = "campaign",
        ui_images: list | None = None,
    ) -> str:
        os.makedirs("outputs/docx", exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_prefix = re.sub(r"[^a-zA-Z0-9_-]", "_", filename_prefix)[:30] or "campaign"
        out_path = os.path.join("outputs", "docx", f"{safe_prefix}_{ts}.docx")

        doc = Document()
        heading = doc.add_heading(title, level=0)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

        for raw_line in content.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("# "):
                doc.add_heading(line[2:].strip(), level=1)
            elif line.startswith("## "):
                doc.add_heading(line[3:].strip(), level=2)
            elif line.startswith("### "):
                doc.add_heading(line[4:].strip(), level=3)
            elif line.startswith(("- ", "* ")):
                p = doc.add_paragraph(line[2:].strip(), style="List Bullet")
                p.paragraph_format.space_after = Pt(4)
            else:
                p = doc.add_paragraph(line)
                p.paragraph_format.space_after = Pt(6)
                for run in p.runs:
                    run.font.size = Pt(11)
                    run.font.color.rgb = RGBColor(30, 41, 59)

        if ui_images:
            doc.add_heading("PHỤ LỤC HÌNH ẢNH UI DESIGN", level=1)
            for item in ui_images:
                img_path = item.get("path", "")
                if img_path and os.path.exists(img_path):
                    doc.add_paragraph(item.get("title", "UI Design"), style="Heading 3")
                    doc.add_picture(img_path, width=Inches(6.0))
                    cap = doc.add_paragraph(item.get("caption", ""))
                    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

        doc.save(out_path)
        return out_path