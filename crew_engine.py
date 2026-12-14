import os
import json
import time
import glob
import shutil
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from crewai import Crew, Task, Process
from crewai.knowledge.source.text_file_knowledge_source import TextFileKnowledgeSource
from agents import create_agency_agents
from custom_tools import ExportCampaignDocxTool
from local_doc_tool import LocalDocumentSearchTool
from ui_visual_generator import generate_ui_design_images


def _run_deep_meeting_deliberation(
    topic: str,
    platform: str,
    target_audience: str,
    goal: str,
    budget_vnd: int,
    client_feedback: str,
    previous_delivery: str,
    step_callback=None,
) -> tuple[list[dict], str]:
    """
    1. Dùng LLM phân tích sâu phản hồi của khách & điểm yếu của bản trước để tạo 7 lượt trao đổi chuyên sâu.
    2. Gửi toàn bộ 7 lượt sang khung 3D 1 LẦN DUY NHẤT (không reload iframe -> không bao giờ nháy màn hình).
    3. Đồng thời xuất Biên bản họp chi tiết để ép các phòng ban nâng cấp mạnh mẽ bản mới.
    """
    default_turns = [
        {
            "speaker_idx": 0,
            "speaker_name": "Trần Minh Anh",
            "role": "Account Director",
            "speech": f"Khách chưa hài lòng vì: {client_feedback[:90]}. Ta phải đập đi làm lại sâu sắc, không được giữ lối viết cũ!",
        },
        {
            "speaker_idx": 1,
            "speaker_name": "Lê Hoàng Nam",
            "role": "Market Research",
            "speech": f"Tôi sẽ tra cứu lại số liệu mới nhất trên Google cho tệp {target_audience[:42]} để bổ sung insight sắc bén hơn.",
        },
        {
            "speaker_idx": 3,
            "speaker_name": "Nguyễn Quốc Bảo",
            "role": "Content Strategy",
            "speech": f"Tôi đổi hẳn trục chiến lược trên {platform}, chia giai đoạn hành động rõ ràng kèm ví dụ thực tế cụ thể.",
        },
        {
            "speaker_idx": 9,
            "speaker_name": "Đặng Gia Huy",
            "role": "Senior Copywriting",
            "speech": "Tôi viết lại mới 100% bài mẫu, hook đánh thẳng vấn đề và CTA có cam kết rõ ràng thay vì câu chung chung.",
        },
        {
            "speaker_idx": 10,
            "speaker_name": "Hoàng Mai Linh",
            "role": "Art & UI Design",
            "speech": "Tôi đổi hẳn hệ màu, bố cục UI design và làm lại ảnh mockup trực quan hơn theo đúng góp ý của khách.",
        },
        {
            "speaker_idx": 4,
            "speaker_name": "Phạm Thu Hà",
            "role": "Media Planning",
            "speech": f"Tôi đối chiếu benchmark Google và chia lại chi tiết từng khoản trong {budget_vnd:,} VNĐ kèm bảng KPI tuần.",
        },
        {
            "speaker_idx": 26,
            "speaker_name": "Nguyễn Việt Hùng",
            "role": "CEO",
            "speech": "Chốt! Mỗi phòng phải tra Google lấy dẫn chứng thật và lập bảng đối chiếu Bản Cũ vs Bản Mới rõ ràng.",
        },
    ]

    turns = default_turns
    gemini_key = os.getenv("GEMINI_API_KEY")
    if gemini_key:
        try:
            from google import genai
            client = genai.Client(api_key=gemini_key)
            prompt = (
                "Bạn là điều phối viên cuộc họp nâng cấp chất lượng của một Marketing Agency 27 nhân sự.\n"
                f"Dự án: {topic[:300]} | Kênh: {platform} | Khách hàng mục tiêu: {target_audience} | Ngân sách: {budget_vnd:,} VNĐ.\n"
                f"TỔNG HỢP GÓP Ý CỦA KHÁCH HÀNG: \"{client_feedback}\".\n"
                f"Tóm tắt bản bàn giao trước còn hạn chế: {previous_delivery[:1000]}\n\n"
                "Hãy tạo kịch bản họp bàn thật kỹ gồm ĐÚNG 7 lượt phát biểu trao đổi qua lại giữa 7 nhân sự sau "
                "(đúng thứ tự speaker_idx: 0, 1, 3, 9, 10, 4, 26):\n"
                "- idx 0: Trần Minh Anh (Account Director) - chỉ thẳng điểm yếu của bản cũ theo góp ý khách\n"
                "- idx 1: Lê Hoàng Nam (Market Research) - đề xuất tra cứu Google bổ sung dữ liệu/insight mới gì\n"
                "- idx 3: Nguyễn Quốc Bảo (Content Strategy) - đề xuất thay đổi cấu trúc & hướng tiếp cận mới gì\n"
                "- idx 9: Đặng Gia Huy (Senior Copywriting) - đề xuất viết lại hook/nội dung/CTA sắc bén hơn ra sao\n"
                "- idx 10: Hoàng Mai Linh (Art & UI Design) - đề xuất đổi mới hệ màu, bố cục UI & hình ảnh cụ thể gì\n"
                "- idx 4: Phạm Thu Hà (Media Planning) - đề xuất tối ưu ngân sách & KPI chi tiết hơn ra sao\n"
                "- idx 26: Nguyễn Việt Hùng (CEO) - chốt tiêu chuẩn nghiệm thu bắt buộc cho bản mới\n\n"
                "Trả về DUY NHẤT JSON array hợp lệ gồm 7 object với các khóa: "
                "speaker_idx (int), speaker_name (str), role (str), speech (str tiếng Việt tự nhiên, súc tích 20-34 từ, nêu giải pháp cụ thể)."
            )
            resp = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
            raw_json = (resp.text or "").strip()
            if "```" in raw_json:
                raw_json = raw_json.split("```")[1]
                if raw_json.startswith("json"):
                    raw_json = raw_json[4:]
            parsed = json.loads(raw_json.strip())
            if isinstance(parsed, list) and len(parsed) >= 5:
                turns = parsed[:7]
        except Exception:
            turns = default_turns

    minutes_lines = [
        f"- **{t.get('speaker_name', 'Nhân sự')} ({t.get('role', 'Chuyên viên')}):** {str(t.get('speech', '')).strip()}"
        for t in turns
    ]
    meeting_minutes = "\n".join(minutes_lines)

    turn_duration_ms = 3200
    # Gửi toàn bộ 7 lượt sang 3D 1 lần duy nhất -> Scene 3D tự diễn hoạt trọn vẹn không bao giờ nháy màn hình
    if step_callback:
        step_callback({
            "mode": "meeting_sequence",
            "meeting_turns": turns,
            "turn_duration_ms": turn_duration_ms,
            "completed_steps": [],
        })

    # Chờ đúng thời gian để người dùng xem trọn vẹn: 3.0s đi vào + 7 lượt thảo luận + 3.2s đi về bàn
    total_wait = 3.0 + (len(turns) * (turn_duration_ms / 1000.0)) + 3.2
    time.sleep(total_wait)

    return turns, meeting_minutes


def _run_single_independent_task(
    agent,
    role_key: str,
    title: str,
    instruction: str,
    expected_output: str,
    inputs: dict,
    knowledge_sources: list | None = None,
) -> tuple[str, str]:
    """Chạy độc lập 1 agent với nhiệm vụ riêng và tự retry khi gặp 429."""
    task = Task(
        description=instruction,
        expected_output=expected_output,
        agent=agent,
    )
    crew = Crew(
        agents=[agent],
        tasks=[task],
        process=Process.sequential,
        knowledge_sources=knowledge_sources if knowledge_sources else None,
        verbose=False,
    )

    last_exc = None
    for attempt in range(3):
        try:
            result = crew.kickoff(inputs=inputs)
            raw_text = result.raw if getattr(result, "raw", None) else str(result)
            return role_key, f"### {title}\n\n{raw_text.strip()}"
        except Exception as exc:
            last_exc = exc
            err_str = str(exc)
            if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str or "rate" in err_str.lower():
                time.sleep(7.0 * (attempt + 1))
                continue
            break

    raise last_exc


def run_marketing_agency(
    topic: str,
    platform: str,
    target_audience: str,
    goal: str,
    budget_vnd: int = 10000000,
    use_web_search: bool = True,
    step_callback=None,
    max_workers: int = 2,
    client_feedback: str = "",
    previous_delivery: str = "",
    revision_num: int = 0,
):
    """
    1. Bắt buộc các phòng ban tra cứu trực tiếp nguồn thông tin vô hạn trên Google qua `google_direct_search`.
    2. Nếu có client_feedback: họp bàn chuyên sâu 7 lượt (0 nháy màn hình), chốt Biên bản họp.
    3. Ép toàn bộ các phòng ban nâng cấp mạnh mẽ theo Chỉ thị Góp Ý & Biên bản họp (cấm lặp lại cách viết chung chung cũ).
    4. Tổng hợp bản mới kèm Bảng Đối Chiếu Cải Tiến (Bản Cũ vs Bản Mới), sinh lại UI design khác biệt rõ rệt & xuất .docx.
    """
    start_time = time.time()
    is_revision = bool(client_feedback.strip())

    knowledge_sources = []
    if os.path.exists("brand_guideline.txt") and os.path.getsize("brand_guideline.txt") > 0:
        os.makedirs("knowledge", exist_ok=True)
        shutil.copy("brand_guideline.txt", os.path.join("knowledge", "brand_guideline.txt"))
        try:
            knowledge_sources.append(TextFileKnowledgeSource(file_paths=["brand_guideline.txt"]))
        except Exception:
            knowledge_sources = []

    (
        account_director,
        market_researcher,
        competitor_analyst,
        content_strategist,
        media_planner,
        copywriter,
        art_director,
        seo_growth,
        compliance_officer,
        managing_director,
    ) = create_agency_agents(use_web_search=use_web_search)

    # Cho phép max_iter=2 để agent có đủ lượt gọi `google_direct_search` rồi tổng hợp kết quả
    for ag in (
        account_director,
        market_researcher,
        competitor_analyst,
        content_strategist,
        media_planner,
        copywriter,
        art_director,
        seo_growth,
        compliance_officer,
        managing_director,
    ):
        ag.max_iter = 2 if use_web_search else 1

    inputs = {
        "topic": topic,
        "platform": platform,
        "target_audience": target_audience,
        "goal": goal,
        "budget_vnd": budget_vnd,
        "client_feedback": client_feedback.strip(),
        "previous_delivery": previous_delivery[:1400],
    }

    meeting_minutes = ""
    if is_revision:
        _, meeting_minutes = _run_deep_meeting_deliberation(
            topic=topic,
            platform=platform,
            target_audience=target_audience,
            goal=goal,
            budget_vnd=budget_vnd,
            client_feedback=client_feedback.strip(),
            previous_delivery=previous_delivery,
            step_callback=step_callback,
        )

    google_mandate = (
        "🌐 [BẮT BUỘC TRA CỨU GOOGLE TRỰC TIẾP]: Trước khi viết, hãy gọi công cụ `google_direct_search` "
        "để lấy số liệu thị trường mới nhất năm 2026, tên đối thủ/thương hiệu thực tế, từ khóa và xu hướng cập nhật liên quan trực tiếp đến phần việc của bạn. "
        "Phải đưa dữ liệu thực tế và nguồn tham khảo tìm được từ Google vào nội dung.\n"
        if use_web_search
        else ""
    )

    rev_clause = (
        "🚨 [NHIỆM VỤ NÂNG CẤP PHIÊN BẢN MỚI — BẮT BUỘC CẢI THIỆN ĐÁNG KỂ SO VỚI BẢN TRƯỚC]\n"
        f"- Góp ý của khách hàng cần giải quyết triệt để: \"{client_feedback.strip()}\"\n"
        f"- Quyết nghị từ cuộc họp toàn team:\n{meeting_minutes}\n"
        "- YÊU CẦU CHẤT LƯỢNG: KHÔNG lặp lại văn phong sáo rỗng hay cấu trúc cũ. "
        "Phải viết sâu sắc hơn, đưa ra ví dụ/con số/phương án thực thi cụ thể hơn hẳn bản trước.\n\n"
        if is_revision
        else ""
    )

    rev_prefix = google_mandate + rev_clause

    rev_context_tail = (
        f"\n\n[Tóm tắt bản cũ để bạn đối chiếu và làm tốt hơn vượt bậc (KHÔNG sao chép lại)]:\n{previous_delivery[:1000]}"
        if is_revision
        else ""
    )

    word_budget = "400–550 từ" if is_revision else "260–340 từ"
    copy_budget = "550–750 từ" if is_revision else "360–460 từ"

    independent_jobs = [
        (
            "account_brief",
            0,
            "1. Chuẩn Hóa Brief & Tiêu Chuẩn Nâng Cấp (Account)",
            account_director,
            f"{rev_prefix}Chuẩn hóa brief chi tiết ({word_budget}) cho '{{topic}}', kênh '{{platform}}', khách hàng '{{target_audience}}', mục tiêu '{{goal}}', ngân sách {{budget_vnd}} VNĐ. Nêu rõ các tiêu chí đo lường thành công cụ thể.{rev_context_tail}",
            "Brief chi tiết, sắc nét và tiêu chí nghiệm thu cụ thể.",
        ),
        (
            "market_research",
            2,
            "2. Dữ Liệu Thị Trường & Nỗi Đau Sâu (Market Research)",
            market_researcher,
            f"{rev_prefix}Phân tích chuyên sâu ({word_budget}) xu hướng mới nhất 2026, số liệu thực tế từ Google, hành vi và 3 nỗi đau thầm kín nhất của '{{target_audience}}' liên quan đến '{{topic}}'.{rev_context_tail}",
            "Phân tích thị trường và insight khách hàng có chiều sâu, dẫn chứng cụ thể từ Google.",
        ),
        (
            "competitor",
            4,
            "3. Phân Tích Đối Thủ & Lợi Thế Khác Biệt (Competitor Intel)",
            competitor_analyst,
            f"{rev_prefix}Tra cứu Google và so sánh trực diện ({word_budget}) điểm mạnh/yếu của các đối thủ thực tế tiêu biểu, chỉ ra lỗ hổng thị trường (Content Gap) và lợi thế cạnh tranh độc tôn cho '{{topic}}'.{rev_context_tail}",
            "Bảng/danh sách phân tích đối thủ thực tế và góc khác biệt hóa sắc bén.",
        ),
        (
            "strategy",
            7,
            "4. Chiến Lược & Kế Hoạch Hành Động Chi Tiết (Content Strategy)",
            content_strategist,
            f"{rev_prefix}Xây dựng chiến lược thực thi chi tiết ({word_budget}) cho '{{topic}}' trên '{{platform}}': thông điệp chủ đạo, 3 trụ cột nội dung, lộ trình triển khai từng tuần và ví dụ chủ đề cụ thể.{rev_context_tail}",
            "Chiến lược có trụ cột nội dung, lộ trình tuần và ví dụ thực tế.",
        ),
        (
            "media_plan",
            9,
            "5. Phân Bổ Ngân Sách & Dự Báo KPI Chi Tiết (Media Planning)",
            media_planner,
            f"{rev_prefix}Lập bảng phân bổ chi tiết ngân sách {{budget_vnd}} VNĐ theo từng hạng mục/giai đoạn trên '{{platform}}' và dự báo KPI cụ thể (Reach, CTR, Lead/Đơn hàng, CPL/CPA) cho mục tiêu '{{goal}}' ({word_budget}).{rev_context_tail}",
            "Bảng phân bổ ngân sách chi tiết và dự báo KPI định lượng.",
        ),
        (
            "copywriting",
            12,
            "6. Bản Thảo Nội Dung Chuyển Đổi Cao (Copywriting)",
            copywriter,
            f"{rev_prefix}Viết trọn vẹn bộ nội dung chất lượng cao ({copy_budget}) cho '{{topic}}' trên '{{platform}}': gồm 3 phương án Hook mở đầu thu hút, bài viết chính giàu cảm xúc & bằng chứng thuyết phục, kèm CTA thúc đẩy hành động ngay.{rev_context_tail}",
            "3 Hook mở đầu + bài viết hoàn chỉnh sắc sảo + CTA mạnh mẽ.",
        ),
        (
            "art_design",
            15,
            "7. Concept Hình Ảnh & Kiến Trúc UI Design (Art & Design)",
            art_director,
            f"{rev_prefix}Thiết kế chi tiết ({word_budget}) concept thị giác, bảng màu, typography, wireframe bố cục giao diện người dùng (UI) từng khối màn hình và câu lệnh AI Image Prompt chuyên sâu cho '{{topic}}' trên '{{platform}}'.{rev_context_tail}",
            "Concept thị giác, bố cục UI chi tiết từng phần và AI Image Prompts.",
        ),
        (
            "seo_growth",
            19,
            "8. SEO, Bộ Từ Khóa & Kịch Bản Seeding Thực Chiến (SEO & Growth)",
            seo_growth,
            f"{rev_prefix}Tra cứu Google và xây dựng ({word_budget}) bộ từ khóa chính/phụ, bộ hashtag phân tầng, và kịch bản seeding bình luận/hội nhóm tự nhiên tăng tỷ lệ chuyển đổi cho '{{topic}}' trên '{{platform}}'.{rev_context_tail}",
            "Bộ từ khóa thực tế, hashtag và kịch bản seeding thực chiến.",
        ),
        (
            "compliance",
            22,
            "9. Rà Soát Pháp Chế, Rủi Ro & Thương Hiệu (Compliance)",
            compliance_officer,
            f"{rev_prefix}Kiểm tra kỹ ({word_budget}) các rủi ro chính sách nền tảng '{{platform}}' năm 2026, từ ngữ nhạy cảm cần tránh, và đề xuất câu chữ thay thế an toàn nhưng vẫn giữ sức thuyết phục cao cho '{{topic}}'.{rev_context_tail}",
            "Checklist rà soát rủi ro và phương án tối ưu câu chữ an toàn.",
        ),
    ]

    doc_tool = LocalDocumentSearchTool()
    local_docs_context = doc_tool._run(query=topic, max_files=2)
    enriched_inputs = {**inputs, "local_docs_context": local_docs_context[:1200]}

    completed_steps = set()
    if step_callback:
        step_callback({
            "mode": "parallel",
            "completed_steps": [],
            "last_done_step": 0,
        })

    results_map = {}
    safe_workers = max(1, min(max_workers, 2))
    with ThreadPoolExecutor(max_workers=safe_workers) as executor:
        future_to_job = {
            executor.submit(
                _run_single_independent_task,
                ag,
                key,
                title,
                f"{desc}\n\nTài liệu nội bộ tham khảo:\n{{local_docs_context}}",
                exp_out,
                enriched_inputs,
                knowledge_sources,
            ): (key, step_idx)
            for key, step_idx, title, ag, desc, exp_out in independent_jobs
        }

        for future in as_completed(future_to_job):
            key, step_idx = future_to_job[future]
            try:
                _, output_text = future.result()
            except Exception as exc:
                output_text = f"### {key}\n\n[Bỏ qua nhánh lỗi: {exc}]"
            results_map[key] = output_text
            completed_steps.add(step_idx)
            if step_callback:
                step_callback({
                    "mode": "parallel",
                    "completed_steps": sorted(completed_steps),
                    "last_done_step": step_idx,
                })
            time.sleep(3.5)

    if step_callback:
        step_callback({
            "mode": "synthesizing",
            "completed_steps": sorted(completed_steps),
            "active_step": 26,
        })

    combined_raw_findings = "\n\n---\n\n".join(
        results_map.get(k, "")
        for k, _, _, _, _, _ in independent_jobs
    )

    synth_instruction = (
        "Tổng hợp và thống nhất các kết quả độc lập thành 1 bản kế hoạch hoàn chỉnh, chuyên sâu, "
        "có số liệu thực tế từ Google, cấu trúc rõ ràng và hành động cụ thể cho chiến dịch '{topic}' trên kênh '{platform}' (ngân sách {budget_vnd} VNĐ):\n\n"
        f"{combined_raw_findings[:8500]}"
    )
    if is_revision:
        synth_instruction = (
            "Bạn là Managing Director (CEO). Sau cuộc họp toàn thể với team, hãy biên soạn **BẢN KẾ HOẠCH NÂNG CẤP TOÀN DIỆN** "
            f"để giải quyết xuất sắc góp ý của khách hàng: \"{client_feedback.strip()}\".\n\n"
            "YÊU CẦU BẮT BUỘC TRONG BẢN TỔNG HỢP:\n"
            "1. Mở đầu bằng bảng **📊 ĐỐI CHIẾU NÂNG CẤP (BẢN TRƯỚC VS. BẢN MỚI)**: liệt kê từng điểm khách đã góp ý, chỉ rõ bản trước hạn chế gì và bản mới đã nâng cấp cụ thể ra sao.\n"
            "2. Trình bày đầy đủ, sâu sắc, mạch lạc toàn bộ kế hoạch mới (Insight & Dữ liệu Google thực tế, Chiến lược, Kế hoạch nội dung & bài viết mẫu hoàn chỉnh, Phân bổ ngân sách & KPI, Định hướng UI/Hình ảnh mới, SEO & Seeding).\n"
            "3. Tuyệt đối không viết chung chung hay lặp lại nguyên văn bản cũ.\n\n"
            f"Biên bản cuộc họp đã chốt:\n{meeting_minutes}\n\n"
            f"Dữ liệu nâng cấp chi tiết từ các phòng ban:\n{combined_raw_findings[:8500]}"
        )

    synthesis_task = Task(
        description=synth_instruction,
        expected_output="Bản tổng hợp thống nhất chiến dịch chuyên sâu, có dẫn chứng Google thực tế và bảng đối chiếu nâng cấp rõ ràng.",
        agent=managing_director,
    )

    synthesis_crew = Crew(
        agents=[managing_director],
        tasks=[synthesis_task],
        process=Process.sequential,
        verbose=False,
    )

    final_delivery_text = ""
    for attempt in range(3):
        try:
            final_result = synthesis_crew.kickoff(inputs=inputs)
            final_delivery_text = final_result.raw if getattr(final_result, "raw", None) else str(final_result)
            break
        except Exception as exc:
            err_str = str(exc)
            if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
                time.sleep(7.5 * (attempt + 1))
                continue
            final_delivery_text = f"# Tổng Hợp Chiến Dịch\n\n{combined_raw_findings[:6000]}\n\n*(Lưu ý: bước tổng hợp cuối gặp lỗi: {exc})*"
            break

    effective_rev = revision_num if (is_revision and revision_num > 0) else (1 if is_revision else 0)
    ui_images = generate_ui_design_images(
        topic=topic,
        platform=platform,
        target_audience=target_audience,
        goal=goal,
        art_design_text=results_map.get("art_design", ""),
        final_delivery_text=final_delivery_text,
        client_feedback=client_feedback.strip(),
        revision_num=effective_rev,
    )

    os.makedirs("outputs", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_topic = "".join(c if c.isalnum() else "_" for c in topic[:25]) or "campaign"
    md_filepath = os.path.join("outputs", f"campaign_{timestamp}_{safe_topic}.md")

    elapsed_seconds = round(time.time() - start_time, 1)

    department_outputs = {
        "account_brief": results_map.get("account_brief", ""),
        "market_research": results_map.get("market_research", ""),
        "competitor": results_map.get("competitor", ""),
        "strategy": results_map.get("strategy", ""),
        "media_plan": results_map.get("media_plan", ""),
        "copywriting": results_map.get("copywriting", ""),
        "art_design": results_map.get("art_design", ""),
        "seo_growth": results_map.get("seo_growth", ""),
        "compliance": results_map.get("compliance", ""),
        "final_delivery": final_delivery_text,
        "ui_images": ui_images,
        "meeting_minutes": meeting_minutes,
    }

    total_words = sum(len(text.split()) for text in department_outputs.values() if isinstance(text, str))
    metrics = {
        "elapsed_seconds": elapsed_seconds,
        "total_words": total_words,
        "departments_count": len(independent_jobs) + 1,
    }

    ui_md_section = "\n\n## HÌNH ẢNH UI DESIGN\n\n" + "\n".join(
        f"- **{u['title']}**: {u['caption']} (`{u['path']}`)" for u in ui_images
    )
    meeting_md_section = (
        f"\n\n## BIÊN BẢN CUỘC HỌP CHỈNH SỬA\n\n{meeting_minutes}\n"
        if is_revision and meeting_minutes
        else ""
    )
    revision_header = f"- **Phiên bản chỉnh sửa (REV #{effective_rev}) theo phản hồi:** {client_feedback.strip()}\n" if is_revision else ""
    full_markdown = (
        "# HỒ SƠ TỔNG HỢP & THỐNG NHẤT CHIẾN DỊCH\n\n"
        f"- **Thời gian xử lý:** {elapsed_seconds} giây ({total_words:,} từ)\n"
        f"{revision_header}"
        f"- **Chủ đề:** {topic}\n"
        f"- **Kênh:** {platform}\n"
        f"- **Khách hàng mục tiêu:** {target_audience}\n"
        f"- **Mục tiêu:** {goal}\n"
        f"- **Ngân sách:** {budget_vnd:,} VNĐ\n\n---\n\n"
        f"{final_delivery_text}"
        f"{meeting_md_section}\n\n---\n\n"
        "## CHI TIẾT DỮ LIỆU ĐỘC LẬP TỪ TỪNG VỊ TRÍ\n\n"
        f"{combined_raw_findings}"
        f"{ui_md_section}"
    )

    with open(md_filepath, "w", encoding="utf-8") as f:
        f.write(full_markdown)

    try:
        exporter = ExportCampaignDocxTool()
        exporter._run(
            title=f"Ho So Chien Dich: {topic[:60]}",
            content=full_markdown,
            filename_prefix=f"campaign_{safe_topic}",
            ui_images=ui_images,
        )
    except Exception:
        pass

    docx_files = sorted(glob.glob("outputs/docx/*.docx"), key=os.path.getmtime, reverse=True)
    latest_docx = docx_files[0] if docx_files else None

    if step_callback:
        step_callback({
            "mode": "completed",
            "completed_steps": list(range(27)),
        })

    return department_outputs, md_filepath, latest_docx, metrics