import os
import re
import json
import hashlib
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont


def _load_font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def _extract_ui_spec_from_feedback(
    topic: str,
    platform: str,
    target_audience: str,
    goal: str,
    art_design_text: str,
    final_delivery_text: str,
    client_feedback: str = "",
    revision_num: int = 0,
) -> dict:
    """
    Dùng Gemini phân tích góp ý của khách hàng để tạo thông số thiết kế UI KHÁC BIỆT HOÀN TOÀN
    so với bản gốc (đổi bảng màu, cấu trúc layout, headline, CTA, chỉ số, nội dung từng khối).
    """
    palettes = [
        # V1: Midnight Cyan & Indigo
        {
            "bg": (11, 17, 32),
            "card": (20, 30, 52),
            "accent": (56, 189, 248),
            "accent2": (129, 140, 248),
            "text": (248, 250, 252),
            "muted": (148, 163, 184),
            "badge_bg": (14, 116, 144),
            "style_name": "Modern Tech Dark",
        },
        # REV 1: Emerald Luxury & Warm Gold
        {
            "bg": (10, 24, 22),
            "card": (17, 42, 38),
            "accent": (16, 185, 129),
            "accent2": (245, 158, 11),
            "text": (248, 250, 252),
            "muted": (167, 243, 208),
            "badge_bg": (6, 95, 70),
            "style_name": "Emerald Executive Growth",
        },
        # REV 2: Clean Light Editorial & Royal Blue
        {
            "bg": (244, 247, 252),
            "card": (255, 255, 255),
            "accent": (37, 99, 235),
            "accent2": (225, 29, 72),
            "text": (15, 23, 42),
            "muted": (71, 85, 105),
            "badge_bg": (219, 234, 254),
            "style_name": "High-Contrast Clean Editorial",
        },
        # REV 3: Crimson Obsidian & Violet Neon
        {
            "bg": (20, 12, 28),
            "card": (36, 20, 50),
            "accent": (244, 63, 94),
            "accent2": (192, 132, 252),
            "text": (253, 242, 248),
            "muted": (216, 180, 254),
            "badge_bg": (136, 19, 55),
            "style_name": "Bold Conversion Studio",
        },
    ]

    palette = palettes[revision_num % len(palettes)]
    clean_topic = topic.split("[Tài liệu nội bộ")[0].strip()[:80]

    spec = {
        "palette": palette,
        "hero_title": clean_topic or "Giải Pháp Chiến Dịch Nâng Cấp",
        "hero_subtitle": f"Tối ưu riêng cho {target_audience[:45]} trên {platform}",
        "cta_text": "ĐĂNG KÝ TƯ VẤN NGAY →" if revision_num == 0 else f"NHẬN BÁO GIÁ & DEMO (BẢN REV #{revision_num}) →",
        "kpi_cards": [
            ("Tỷ lệ chuyển đổi", "+185%" if revision_num > 0 else "+120%"),
            ("Chi phí / Lead", "-38%" if revision_num > 0 else "-20%"),
            ("Độ phủ mục tiêu", "94.5%" if revision_num > 0 else "82.0%"),
        ],
        "sections": [
            f"1. Giá trị cốt lõi: Giải quyết trực diện nhu cầu {goal[:40]}",
            f"2. Điểm nâng cấp: {client_feedback[:65] if client_feedback else 'Tối ưu trải nghiệm & luồng chuyển đổi'}",
            "3. Cam kết hiệu quả: Lộ trình minh bạch theo từng tuần triển khai",
        ],
        "image_prompt": (
            f"Modern high-converting web landing page and social campaign UI mockup for '{clean_topic}', "
            f"platform {platform}, target audience {target_audience}. "
            f"Style: {palette['style_name']}. "
            + (f"Must apply client improvements: {client_feedback[:220]}. " if client_feedback else "")
            + "Clean typography, structured hero section, KPI cards, clear CTA button, 4k UI/UX Dribbble showcase."
        ),
    }

    gemini_key = os.getenv("GEMINI_API_KEY")
    if gemini_key:
        try:
            from google import genai
            client = genai.Client(api_key=gemini_key)
            prompt = (
                "Bạn là Art Director. Hãy trích xuất thông số thiết kế UI MỚI hoàn toàn cho dự án sau.\n"
                f"Dự án: {clean_topic} | Kênh: {platform} | Khách hàng: {target_audience} | Mục tiêu: {goal}\n"
                f"Phiên bản hiện tại: REV #{revision_num}\n"
                f"GÓP Ý CHỈNH SỬA CỦA KHÁCH HÀNG (BẮT BUỘC PHẢI THỂ HIỆN RÕ TRÊN UI MỚI): \"{client_feedback}\"\n"
                f"Định hướng Art Design mới: {art_design_text[:700]}\n\n"
                "Trả về DUY NHẤT 1 JSON object hợp lệ gồm các khóa:\n"
                "- hero_title (str tiếng Việt ngắn gọn <= 52 ký tự, hấp dẫn hơn bản cũ)\n"
                "- hero_subtitle (str tiếng Việt <= 85 ký tự, đánh trúng điểm khách góp ý)\n"
                "- cta_text (str nút hành động ngắn <= 32 ký tự)\n"
                "- kpi_1_label, kpi_1_val, kpi_2_label, kpi_2_val, kpi_3_label, kpi_3_val (str)\n"
                "- section_1, section_2, section_3 (3 dòng mô tả 3 khối giao diện mới đã cải tiến theo góp ý, mỗi dòng <= 75 ký tự)\n"
                "- image_prompt (str tiếng Anh mô tả chi tiết UI mockup mới để vẽ ảnh, khác biệt rõ rệt bản cũ)"
            )
            resp = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
            raw = (resp.text or "").strip()
            if "```" in raw:
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            parsed = json.loads(raw.strip())
            if isinstance(parsed, dict):
                spec["hero_title"] = str(parsed.get("hero_title", spec["hero_title"]))[:65]
                spec["hero_subtitle"] = str(parsed.get("hero_subtitle", spec["hero_subtitle"]))[:100]
                spec["cta_text"] = str(parsed.get("cta_text", spec["cta_text"]))[:38]
                spec["kpi_cards"] = [
                    (str(parsed.get("kpi_1_label", "Chuyển đổi")), str(parsed.get("kpi_1_val", "+185%"))),
                    (str(parsed.get("kpi_2_label", "Tối ưu CPA")), str(parsed.get("kpi_2_val", "-38%"))),
                    (str(parsed.get("kpi_3_label", "Tăng trưởng")), str(parsed.get("kpi_3_val", "3.2x"))),
                ]
                spec["sections"] = [
                    str(parsed.get("section_1", spec["sections"][0]))[:85],
                    str(parsed.get("section_2", spec["sections"][1]))[:85],
                    str(parsed.get("section_3", spec["sections"][2]))[:85],
                ]
                if parsed.get("image_prompt"):
                    spec["image_prompt"] = str(parsed["image_prompt"])
        except Exception:
            pass

    return spec


def _try_generate_ai_image(prompt: str, out_path: str) -> bool:
    """Thử sinh ảnh thật bằng Imagen 3 qua Gemini API nếu tài khoản hỗ trợ."""
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        return False
    try:
        from google import genai
        client = genai.Client(api_key=gemini_key)
        result = client.models.generate_images(
            model="imagen-3.0-generate-002",
            prompt=prompt,
            config={"number_of_images": 1, "aspect_ratio": "16:9"},
        )
        if getattr(result, "generated_images", None):
            img_bytes = result.generated_images[0].image.image_bytes
            with open(out_path, "wb") as f:
                f.write(img_bytes)
            return True
    except Exception:
        return False
    return False


def _render_structured_ui_wireframe(
    spec: dict,
    out_path: str,
    platform: str,
    revision_num: int,
    client_feedback: str,
    variant: str = "landing",
):
    """Vẽ mockup UI high-fidelity bằng Pillow với layout & bảng màu thay đổi rõ rệt theo từng phiên bản."""
    W, H = 1360, 780
    p = spec["palette"]
    img = Image.new("RGB", (W, H), p["bg"])
    draw = ImageDraw.Draw(img)

    f_tag = _load_font(16, bold=True)
    f_h1 = _load_font(34, bold=True)
    f_h2 = _load_font(21, bold=True)
    f_body = _load_font(18, bold=False)
    f_kpi = _load_font(30, bold=True)

    # Top Browser / App Bar
    draw.rounded_rectangle([28, 22, W - 28, 76], radius=14, fill=p["card"], outline=p["accent"], width=2)
    draw.ellipse([48, 41, 62, 55], fill=(239, 68, 68))
    draw.ellipse([70, 41, 84, 55], fill=(245, 158, 11))
    draw.ellipse([92, 41, 106, 55], fill=(16, 185, 129))

    ver_label = f"VERSION REV #{revision_num} • {p['style_name'].upper()}" if revision_num > 0 else f"VERSION V1 • {p['style_name'].upper()}"
    draw.text((126, 38), f"NEXUS UI STUDIO  |  {platform.upper()}  |  {ver_label}", fill=p["accent"], font=f_tag)

    # Bố cục thay đổi theo revision_num để khác biệt rõ ràng về mặt thị giác
    if variant == "landing":
        if revision_num % 2 == 1:
            # Layout B (Split-Screen: Nội dung bên phải, Khối KPI & Visual bên trái)
            draw.rounded_rectangle([28, 96, 520, 520], radius=18, fill=p["card"], outline=p["accent2"], width=2)
            draw.text((54, 120), "📊 CHỈ SỐ & CAM KẾT NÂNG CẤP", fill=p["accent2"], font=f_tag)
            for idx, (k_lbl, k_val) in enumerate(spec["kpi_cards"]):
                y0 = 165 + idx * 110
                draw.rounded_rectangle([52, y0, 496, y0 + 92], radius=12, fill=p["bg"], outline=p["accent"], width=1)
                draw.text((72, y0 + 14), k_lbl, fill=p["muted"], font=f_body)
                draw.text((72, y0 + 44), k_val, fill=p["accent"], font=f_kpi)

            draw.rounded_rectangle([544, 96, W - 28, 520], radius=18, fill=p["card"], outline=p["accent"], width=2)
            draw.rounded_rectangle([574, 124, 860, 158], radius=16, fill=p["badge_bg"])
            draw.text((590, 132), f"✨ ĐÃ CẢI TIẾN THEO GÓP Ý #{revision_num}", fill=p["accent"], font=f_tag)
            draw.text((574, 182), spec["hero_title"][:42], fill=p["text"], font=f_h1)
            draw.text((574, 236), spec["hero_subtitle"][:62], fill=p["muted"], font=f_body)
            if client_feedback:
                draw.rounded_rectangle([574, 286, W - 58, 372], radius=12, fill=p["bg"], outline=p["accent2"], width=1)
                draw.text((592, 300), "Điểm nâng cấp trọng tâm:", fill=p["accent2"], font=f_tag)
                draw.text((592, 328), client_feedback[:68], fill=p["text"], font=f_body)

            draw.rounded_rectangle([574, 412, 980, 476], radius=14, fill=p["accent"])
            draw.text((602, 433), spec["cta_text"], fill=(255, 255, 255), font=f_h2)
        else:
            # Layout A (Hero Banner Top + 3 KPI Columns)
            draw.rounded_rectangle([28, 96, W - 28, 376], radius=18, fill=p["card"], outline=p["accent"], width=2)
            draw.rounded_rectangle([58, 122, 360, 156], radius=16, fill=p["badge_bg"])
            tag_txt = f"✨ BẢN NÂNG CẤP REV #{revision_num}" if revision_num > 0 else "🚀 GIAO DIỆN ĐỀ XUẤT V1"
            draw.text((76, 130), tag_txt, fill=p["accent"], font=f_tag)
            draw.text((58, 176), spec["hero_title"][:56], fill=p["text"], font=f_h1)
            draw.text((58, 228), spec["hero_subtitle"][:84], fill=p["muted"], font=f_body)

            draw.rounded_rectangle([58, 282, 490, 344], radius=14, fill=p["accent"])
            draw.text((84, 302), spec["cta_text"], fill=(255, 255, 255), font=f_h2)

            col_w = (W - 56 - 40) // 3
            for idx, (k_lbl, k_val) in enumerate(spec["kpi_cards"]):
                x0 = 28 + idx * (col_w + 20)
                draw.rounded_rectangle([x0, 396, x0 + col_w, 520], radius=16, fill=p["card"], outline=p["accent2"], width=2)
                draw.text((x0 + 24, 416), k_lbl, fill=p["muted"], font=f_body)
                draw.text((x0 + 24, 452), k_val, fill=p["accent"], font=f_kpi)

        # Bottom Architecture Blocks
        draw.rounded_rectangle([28, 540, W - 28, H - 24], radius=18, fill=p["card"], outline=p["accent"], width=1)
        draw.text((54, 558), "🧩 KIẾN TRÚC NỘI DUNG & TRẢI NGHIỆM NGƯỜI DÙNG", fill=p["accent"], font=f_tag)
        for idx, sec in enumerate(spec["sections"]):
            draw.text((54, 594 + idx * 46), sec, fill=p["text"], font=f_body)
    else:
        # Variant 2: Social Ad / Mobile Feed Card + Conversion Funnel
        draw.rounded_rectangle([28, 96, 660, H - 24], radius=18, fill=p["card"], outline=p["accent"], width=2)
        draw.text((56, 122), f"📱 SOCIAL / AD CREATIVE CARD ({ver_label})", fill=p["accent"], font=f_tag)
        draw.rounded_rectangle([56, 164, 632, 430], radius=16, fill=p["bg"], outline=p["accent2"], width=2)
        draw.text((80, 192), spec["hero_title"][:34], fill=p["text"], font=f_h1)
        draw.text((80, 254), spec["hero_subtitle"][:52], fill=p["muted"], font=f_body)
        if client_feedback:
            draw.text((80, 314), f"✔ Tối ưu: {client_feedback[:48]}", fill=p["accent"], font=f_body)
        draw.rounded_rectangle([80, 356, 480, 408], radius=12, fill=p["accent"])
        draw.text((104, 372), spec["cta_text"][:28], fill=(255, 255, 255), font=f_h2)

        for idx, sec in enumerate(spec["sections"]):
            draw.text((56, 464 + idx * 78), sec[:56], fill=p["text"], font=f_body)

        draw.rounded_rectangle([688, 96, W - 28, H - 24], radius=18, fill=p["card"], outline=p["accent2"], width=2)
        draw.text((716, 122), "🎯 PHỄU CHUYỂN ĐỔI & KPI MỤC TIÊU", fill=p["accent2"], font=f_tag)
        for idx, (k_lbl, k_val) in enumerate(spec["kpi_cards"]):
            y0 = 178 + idx * 175
            draw.rounded_rectangle([716, y0, W - 56, y0 + 145], radius=14, fill=p["bg"], outline=p["accent"], width=2)
            draw.text((742, y0 + 24), k_lbl, fill=p["muted"], font=f_h2)
            draw.text((742, y0 + 68), k_val, fill=p["accent"], font=f_kpi)

    img.save(out_path, format="PNG")


def generate_ui_design_images(
    topic: str,
    platform: str,
    target_audience: str,
    goal: str,
    art_design_text: str = "",
    final_delivery_text: str = "",
    client_feedback: str = "",
    revision_num: int = 0,
) -> list[dict]:
    """
    Sinh bộ 2 hình ảnh UI Design mới rõ rệt theo từng lần góp ý (REV #N) và gắn timestamp riêng
    để Streamlit không bao giờ hiển thị lại ảnh cũ trong cache.
    """
    os.makedirs("outputs/ui", exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:19]
    rev_tag = f"rev{revision_num}" if revision_num > 0 else "v1"

    spec = _extract_ui_spec_from_feedback(
        topic=topic,
        platform=platform,
        target_audience=target_audience,
        goal=goal,
        art_design_text=art_design_text,
        final_delivery_text=final_delivery_text,
        client_feedback=client_feedback,
        revision_num=revision_num,
    )

    img1_path = os.path.join("outputs", "ui", f"ui_hero_{rev_tag}_{ts}.png")
    img2_path = os.path.join("outputs", "ui", f"ui_social_{rev_tag}_{ts}.png")

    # Ưu tiên vẽ bằng AI Imagen 3 nếu tài khoản có quyền; nếu không sẽ dùng wireframe nâng cấp đổi theme & layout
    ai_ok_1 = _try_generate_ai_image(spec["image_prompt"], img1_path)
    if not ai_ok_1:
        _render_structured_ui_wireframe(
            spec=spec,
            out_path=img1_path,
            platform=platform,
            revision_num=revision_num,
            client_feedback=client_feedback,
            variant="landing",
        )

    _render_structured_ui_wireframe(
        spec=spec,
        out_path=img2_path,
        platform=platform,
        revision_num=revision_num,
        client_feedback=client_feedback,
        variant="social",
    )

    ver_str = f"Bản nâng cấp REV #{revision_num}" if revision_num > 0 else "Bản gốc V1"
    return [
        {
            "title": f"1. Giao Diện Landing Page & Bố Cục Chính ({ver_str})",
            "path": img1_path,
            "caption": f"Phong cách: {spec['palette']['style_name']} — {spec['hero_title']}",
        },
        {
            "title": f"2. Thẻ Truyền Thông & Phễu Chuyển Đổi ({ver_str})",
            "path": img2_path,
            "caption": f"Tối ưu theo góp ý: {client_feedback[:90]}" if client_feedback else f"Kênh {platform} — {goal}",
        },
    ]