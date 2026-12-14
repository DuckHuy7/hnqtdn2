from crewai import Task


def create_agency_tasks(agents_tuple):
    """Tạo chuỗi 10 Task liên kết dữ liệu xuyên suốt cho toàn bộ hệ thống."""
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
    ) = agents_tuple

    t1_brief = Task(
        description=(
            "Tiếp nhận và chuẩn hóa đơn hàng:\n"
            "- Chủ đề: {topic}\n- Kênh: {platform}\n- Khách hàng mục tiêu: {target_audience}\n"
            "- Mục tiêu: {goal}\n- Ngân sách: {budget_vnd} VNĐ\n"
            "Đối chiếu Brand Guideline và xuất [CAMPAIGN_BRIEF], [BRAND_CONSTRAINTS], [CORE_OBJECTIVE]."
        ),
        expected_output="Bản Creative Brief chuẩn hóa kèm các thẻ liên kết [CAMPAIGN_BRIEF], [BRAND_CONSTRAINTS], [CORE_OBJECTIVE].",
        agent=account_director,
    )

    t2_market = Task(
        description=(
            "Dựa trên [CAMPAIGN_BRIEF] từ Account Director, phân tích thị trường thực tế, "
            "nỗi đau khách hàng [TARGET_PAIN] và xu hướng [MARKET_SIZE_TRENDS] cho '{topic}'."
        ),
        expected_output="Báo cáo nghiên cứu thị trường & insight khách hàng có kèm thẻ bàn giao [MARKET_SIZE_TRENDS], [TARGET_PAIN].",
        agent=market_researcher,
        context=[t1_brief],
    )

    t3_competitor = Task(
        description=(
            "Dựa trên [CAMPAIGN_BRIEF] và [MARKET_SIZE_TRENDS], phân tích đối thủ cạnh tranh, "
            "chỉ ra [CONTENT_GAP] và góc khác biệt hóa [DIFFERENTIATION]."
        ),
        expected_output="Bản phân tích đối thủ kèm thẻ [CONTENT_GAP] và [DIFFERENTIATION].",
        agent=competitor_analyst,
        context=[t1_brief, t2_market],
    )

    t4_strategy = Task(
        description=(
            "Tổng hợp [CAMPAIGN_BRIEF], [MARKET_SIZE_TRENDS], [TARGET_PAIN], [CONTENT_GAP] và [DIFFERENTIATION] "
            "để chốt [CORE_ANGLE], phễu nội dung và dàn ý chi tiết cho kênh '{platform}'."
        ),
        expected_output="Chiến lược nội dung hoàn chỉnh kèm [CORE_ANGLE] và dàn ý từng phần.",
        agent=content_strategist,
        context=[t1_brief, t2_market, t3_competitor],
    )

    t5_media = Task(
        description=(
            "Dựa trên [CAMPAIGN_BRIEF] và [CORE_ANGLE], sử dụng công cụ ước tính KPI để phân bổ ngân sách "
            "{budget_vnd} VNĐ và dự báo chỉ số hiệu quả cho mục tiêu '{goal}' trên '{platform}'."
        ),
        expected_output="Kế hoạch ngân sách & dự báo KPI kèm thẻ [KPI_BUDGET].",
        agent=media_planner,
        context=[t1_brief, t4_strategy],
    )

    t6_copy = Task(
        description=(
            "Dựa trên [CORE_ANGLE], dàn ý chiến lược, [TARGET_PAIN] và [KPI_BUDGET], "
            "viết nội dung hoàn chỉnh, tiêu đề thu hút, lời kêu gọi hành động [OFFER_CTA] "
            "và biến thể triển khai đa điểm chạm."
        ),
        expected_output="Bản thảo nội dung hoàn chỉnh kèm [OFFER_CTA] và các biến thể thông điệp.",
        agent=copywriter,
        context=[t1_brief, t2_market, t4_strategy, t5_media],
    )

    t7_art = Task(
        description=(
            "Dựa trên bản thảo nội dung, [CORE_ANGLE] và [BRAND_CONSTRAINTS], thiết kế [CREATIVE_ASSET], "
            "bố cục hình ảnh, concept 3D/video và bộ AI Image Prompts đồng bộ."
        ),
        expected_output="Hồ sơ thiết kế & AI Prompts kèm thẻ [CREATIVE_ASSET].",
        agent=art_director,
        context=[t1_brief, t4_strategy, t6_copy],
    )

    t8_seo = Task(
        description=(
            "Dựa trên bản thảo nội dung, [CREATIVE_ASSET] và [KPI_BUDGET], xây dựng [GROWTH_SEO] "
            "(từ khóa, hashtag, kịch bản seeding và kế hoạch phân phối tăng trưởng)."
        ),
        expected_output="Kế hoạch SEO, seeding & phân phối kèm thẻ [GROWTH_SEO].",
        agent=seo_growth,
        context=[t5_media, t6_copy, t7_art],
    )

    t9_compliance = Task(
        description=(
            "Kiểm tra toàn bộ nội dung, [CREATIVE_ASSET], [GROWTH_SEO] và [BRAND_CONSTRAINTS] "
            "để xuất [COMPLIANCE_VERDICT], cảnh báo rủi ro và phương án chỉnh sửa nếu cần."
        ),
        expected_output="Biên bản kiểm duyệt pháp chế & thương hiệu kèm [COMPLIANCE_VERDICT].",
        agent=compliance_officer,
        context=[t1_brief, t6_copy, t7_art, t8_seo],
    )

    t10_ceo = Task(
        description=(
            "Nghiệm thu toàn bộ kết quả từ các khâu trước, áp dụng [COMPLIANCE_VERDICT] và [KPI_BUDGET], "
            "chốt [CEO_SIGNOFF] và gọi công cụ xuất file Word (.docx) hoàn chỉnh."
        ),
        expected_output="Hồ sơ bàn giao chiến dịch hoàn chỉnh kèm [CEO_SIGNOFF] và đường dẫn file .docx.",
        agent=managing_director,
        context=[t4_strategy, t5_media, t6_copy, t7_art, t8_seo, t9_compliance],
    )

    return [
        t1_brief,
        t2_market,
        t3_competitor,
        t4_strategy,
        t5_media,
        t6_copy,
        t7_art,
        t8_seo,
        t9_compliance,
        t10_ceo,
    ]