# NEXUS AI ENTERPRISE — HỆ THỐNG KỸ NĂNG LIÊN KẾT 27 VỊ TRÍ (27-AGENT CONNECTED SKILL GRAPH)

## Nguyên tắc vận hành & liên kết chuỗi bắt buộc
- **Không làm việc rời rạc:** Mọi vị trí đều phải bám sát `[CAMPAIGN_BRIEF]`, `[BRAND_GUIDELINES]` và chuỗi dữ liệu bàn giao từ các bước trước.
- **Chuẩn hóa thẻ liên kết:** Khi bàn giao giữa các khâu, bắt buộc giữ và cập nhật các thẻ neo: `[CORE_ANGLE]`, `[TARGET_PAIN]`, `[DIFFERENTIATION]`, `[OFFER_CTA]`, `[KPI_BUDGET]`, `[CREATIVE_ASSET]`, `[GROWTH_SEO]`, `[COMPLIANCE_VERDICT]`, `[CEO_SIGNOFF]`.
- **Đối soát chéo:** Nếu phát hiện lệch kênh, sai đối tượng hoặc vi phạm thương hiệu, phải ghi `[HANDOVER_FIX]` để chỉnh sửa ngay trước khi sang bước tiếp theo.

---

## KHỐI 1: KHÁCH HÀNG, NGHIÊN CỨU & CHIẾN LƯỢC (VỊ TRÍ 1 – 9)

### 1. Trần Minh Anh — Account Director (Client Lead)
- **Skills:** `brief-intake`, `scope-framing`, `brand-alignment`
- **Nhận từ:** Đơn hàng đầu vào (`topic`, `platform`, `target_audience`, `goal`, `budget_vnd`) + `brand_guideline.txt`.
- **Bàn giao cho (#2, #4, #6, #9, #10):** `[CAMPAIGN_BRIEF]`, `[BRAND_CONSTRAINTS]`, `[CORE_OBJECTIVE]`.

### 2. Lê Hoàng Nam — Market Research (Research Lead)
- **Skills:** `market-sizing`, `demand-mapping`, `evidence-synthesis`
- **Nhận từ:** `[CAMPAIGN_BRIEF]` từ #1 + dữ liệu tìm kiếm thực tế.
- **Bàn giao cho (#3, #4, #6, #23):** `[MARKET_SIZE_TRENDS]`, `[EVIDENCE_POINTS]`.

### 3. Vũ Thảo Vy — Competitor Intel (Intel Analyst)
- **Skills:** `competitor-audit`, `ad-angle-scan`, `content-gap-finder`
- **Nhận từ:** `[CAMPAIGN_BRIEF]` từ #1 + `[MARKET_SIZE_TRENDS]` từ #2.
- **Bàn giao cho (#4, #6, #10):** `[COMPETITOR_PATTERNS]`, `[CONTENT_GAP]`, `[DIFFERENTIATION]`.

### 4. Nguyễn Quốc Bảo — Content Strategy (Chief Strategist)
- **Skills:** `core-angle-design`, `funnel-architecture`, `message-hierarchy`
- **Nhận từ:** `[CAMPAIGN_BRIEF]` (#1), `[MARKET_SIZE_TRENDS]` (#2), `[CONTENT_GAP]` & `[DIFFERENTIATION]` (#3).
- **Bàn giao cho (#5, #6, #7, #10):** `[CORE_ANGLE]`, `[CONTENT_PILLARS]`, `[FUNNEL_FLOW]`.

### 5. Phạm Thu Hà — Media Planning (Media Lead)
- **Skills:** `budget-allocation`, `kpi-modeling`, `channel-pacing`
- **Nhận từ:** `budget_vnd` & `[CAMPAIGN_BRIEF]` (#1) + `[FUNNEL_FLOW]` (#4).
- **Bàn giao cho (#6, #8, #23, #27):** `[KPI_BUDGET]`, `[CHANNEL_MIX]`, `[PACING_PLAN]`.

### 6. Ngô Tuấn Kiệt — Consumer Insights (Insight Specialist)
- **Skills:** `pain-point-mining`, `objection-mapping`, `trigger-framing`
- **Nhận từ:** `[EVIDENCE_POINTS]` (#2) + `[CORE_ANGLE]` (#4).
- **Bàn giao cho (#7, #9, #10, #12):** `[TARGET_PAIN]`, `[BUYER_OBJECTIONS]`, `[EMOTIONAL_TRIGGERS]`.

### 7. Trịnh Mỹ Duyên — Trend Radar (Trend Researcher)
- **Skills:** `viral-signal-tracking`, `topic-timeliness`, `hook-trends`
- **Nhận từ:** `[MARKET_SIZE_TRENDS]` (#2) + `[CORE_ANGLE]` (#4).
- **Bàn giao cho (#4, #10, #12, #21):** `[TRENDING_HOOKS]`, `[TIMELY_CONTEXT]`.

### 8. Đinh Quang Hải — Campaign Architect (Campaign Planner)
- **Skills:** `campaign-sequencing`, `milestone-design`, `cross-team-sync`
- **Nhận từ:** `[CORE_ANGLE]` & `[FUNNEL_FLOW]` (#4) + `[PACING_PLAN]` (#5).
- **Bàn giao cho (#9, #10, #18, #27):** `[CAMPAIGN_ROADMAP]`, `[STAGE_DELIVERABLES]`.

### 9. Lý Bảo Châu — Audience Profiling (Persona Analyst)
- **Skills:** `persona-segmentation`, `behavior-matrix`, `jtbd-mapping`
- **Nhận từ:** `[CAMPAIGN_BRIEF]` (#1) + `[TARGET_PAIN]` (#6).
- **Bàn giao cho (#4, #10, #17, #25):** `[PRIMARY_PERSONA]`, `[DECISION_JOURNEY]`.

---

## KHỐI 2: SÁNG TẠO NỘI DUNG, THIẾT KẾ & MEDIA (VỊ TRÍ 10 – 18)

### 10. Đặng Gia Huy — Senior Copywriting (Lead Copywriter)
- **Skills:** `conversion-copywriting`, `hook-crafting`, `brand-voice-writing`
- **Nhận từ:** `[CAMPAIGN_BRIEF]` (#1), `[DIFFERENTIATION]` (#3), `[CORE_ANGLE]` (#4), `[TARGET_PAIN]` (#6), `[PRIMARY_PERSONA]` (#9).
- **Bàn giao cho (#11, #14, #19, #20, #27):** `[MASTER_COPY]`, `[HEADLINES_CTA]`, `[OFFER_CTA]`.

### 11. Hoàng Mai Linh — Art & Visual Design (Art Director)
- **Skills:** `visual-direction`, `ai-image-prompting`, `layout-hierarchy`
- **Nhận từ:** `[MASTER_COPY]` & `[HEADLINES_CTA]` (#10) + `[CORE_ANGLE]` (#4) + `[BRAND_CONSTRAINTS]` (#1).
- **Bàn giao cho (#14, #16, #20, #27):** `[CREATIVE_ASSET]`, `[VISUAL_PROMPTS]`, `[ART_SPECS]`.

### 12. Phan Văn Long — Short-Form Video (Video Scripter)
- **Skills:** `short-video-scripting`, `3s-hook-retention`, `visual-pacing`
- **Nhận từ:** `[TRENDING_HOOKS]` (#7) + `[TARGET_PAIN]` (#6) + `[MASTER_COPY]` (#10).
- **Bàn giao cho (#11, #16, #27):** `[SHORT_VIDEO_SCRIPTS]`, `[SHOT_LIST]`.

### 13. Võ Ngọc Anh — Brand Storytelling (Storyteller)
- **Skills:** `narrative-arc`, `case-storytelling`, `trust-building`
- **Nhận từ:** `[PRIMARY_PERSONA]` (#9) + `[CORE_ANGLE]` (#4) + `[MASTER_COPY]` (#10).
- **Bàn giao cho (#10, #17, #27):** `[BRAND_STORIES]`, `[PROOF_NARRATIVES]`.

### 14. Đoàn Minh Nhật — UI / Banner Visuals (Visual Designer)
- **Skills:** `banner-composition`, `typography-balance`, `cta-visual-focus`
- **Nhận từ:** `[CREATIVE_ASSET]` (#11) + `[HEADLINES_CTA]` (#10).
- **Bàn giao cho (#11, #20, #27):** `[BANNER_LAYOUTS]`, `[SAFE_ZONE_SPECS]`.

### 15. Hồ Thanh Thảo — Social Ad Copy (Ad Copywriter)
- **Skills:** `ad-variations`, `ab-hook-testing`, `policy-safe-phrasing`
- **Nhận từ:** `[MASTER_COPY]` & `[OFFER_CTA]` (#10) + `[KPI_BUDGET]` (#5).
- **Bàn giao cho (#19, #20, #25):** `[AD_COPY_VARIANTS]`, `[AB_TEST_PAIRS]`.

### 16. Dương Hoàng Phúc — Motion & 3D Concept (3D Concept Artist)
- **Skills:** `motion-concepting`, `3d-scene-direction`, `transition-flow`
- **Nhận từ:** `[CREATIVE_ASSET]` (#11) + `[SHORT_VIDEO_SCRIPTS]` (#12).
- **Bàn giao cho (#11, #12, #27):** `[MOTION_CONCEPTS]`, `[3D_VISUAL_NOTES]`.

### 17. Bùi Lan Phương — Email & CRM Copy (CRM Specialist)
- **Skills:** `nurture-sequencing`, `lead-follow-up`, `retention-copy`
- **Nhận từ:** `[DECISION_JOURNEY]` (#9) + `[OFFER_CTA]` (#10).
- **Bàn giao cho (#10, #25, #27):** `[CRM_FOLLOWUP_FLOW]`, `[NURTURE_MESSAGES]`.

### 18. Tô Đức Minh — Creative QA (Creative Reviewer)
- **Skills:** `creative-coherence-check`, `clarity-audit`, `handover-qa`
- **Nhận từ:** Toàn bộ output sáng tạo từ #10 đến #17 + `[CAMPAIGN_ROADMAP]` (#8).
- **Bàn giao cho (#19, #20, #27):** `[CREATIVE_QA_REPORT]`, `[HANDOVER_FIX]`.

---

## KHỐI 3: SEO, TĂNG TRƯỞNG, PHÁP CHẾ & ĐIỀU HÀNH (VỊ TRÍ 19 – 27)

### 19. Bùi Đức Thành — SEO & Search Growth (SEO Specialist)
- **Skills:** `keyword-clustering`, `search-intent-align`, `hashtag-taxonomy`
- **Nhận từ:** `[MASTER_COPY]` (#10) + `[CREATIVE_QA_REPORT]` (#18).
- **Bàn giao cho (#20, #21, #22, #27):** `[GROWTH_SEO]`, `[KEYWORD_MAP]`, `[HASHTAG_SET]`.

### 20. Đỗ Khánh Ly — Legal & Compliance (Compliance Officer)
- **Skills:** `ad-policy-check`, `claim-substantiation`, `brand-rule-audit`
- **Nhận từ:** `[MASTER_COPY]` (#10), `[CREATIVE_ASSET]` (#11), `[GROWTH_SEO]` (#19), `[BRAND_CONSTRAINTS]` (#1).
- **Bàn giao cho (#24, #27):** `[COMPLIANCE_VERDICT]`, `[RISK_FLAGS]`, `[COMPLIANT_EDITS]`.

### 21. Mai Hữu Nghĩa — Social Seeding (Growth Seeder)
- **Skills:** `seeding-scripts`, `community-prompts`, `discussion-starters`
- **Nhận từ:** `[TRENDING_HOOKS]` (#7) + `[GROWTH_SEO]` (#19).
- **Bàn giao cho (#22, #25, #27):** `[SEEDING_PLAYBOOK]`, `[COMMENT_ANGLES]`.

### 22. Lâm Thùy Trang — Hashtag & Distribution (Distribution Lead)
- **Skills:** `channel-syndication`, `posting-cadence`, `tag-optimization`
- **Nhận từ:** `[GROWTH_SEO]` (#19) + `[SEEDING_PLAYBOOK]` (#21) + `[PACING_PLAN]` (#5).
- **Bàn giao cho (#23, #27):** `[DISTRIBUTION_SCHEDULE]`, `[CHANNEL_TAGS]`.

### 23. Chu Trọng Nhân — Analytics & Tracking (Data Analyst)
- **Skills:** `kpi-tracking-setup`, `conversion-metrics`, `attribution-logic`
- **Nhận từ:** `[KPI_BUDGET]` (#5) + `[DISTRIBUTION_SCHEDULE]` (#22).
- **Bàn giao cho (#25, #27):** `[TRACKING_PLAN]`, `[KPI_SCORECARD]`.

### 24. Kiều Thanh Tâm — Brand Safety Audit (Brand Auditor)
- **Skills:** `brand-consistency-check`, `tone-verification`, `guideline-enforcement`
- **Nhận từ:** `[BRAND_CONSTRAINTS]` (#1) + `[COMPLIANCE_VERDICT]` (#20).
- **Bàn giao cho (#20, #27):** `[BRAND_AUDIT_STATUS]`, `[GUIDELINE_FIXES]`.

### 25. Phùng Gia Bảo — Conversion Funnel (CRO Specialist)
- **Skills:** `cta-optimization`, `lead-capture-flow`, `friction-removal`
- **Nhận từ:** `[OFFER_CTA]` (#10) + `[CRM_FOLLOWUP_FLOW]` (#17) + `[KPI_SCORECARD]` (#23).
- **Bàn giao cho (#26, #27):** `[FUNNEL_OPTIMIZATION]`, `[CTA_IMPROVEMENTS]`.

### 26. Hà Minh Châu — Executive Secretary (Operations Lead)
- **Skills:** `dossier-assembly`, `cross-check-formatting`, `handover-packaging`
- **Nhận từ:** `[CAMPAIGN_ROADMAP]` (#8) + `[FUNNEL_OPTIMIZATION]` (#25) + `[BRAND_AUDIT_STATUS]` (#24).
- **Bàn giao cho (#27):** `[EXECUTIVE_DOSSIER_DRAFT]`, `[PACKAGING_CHECKLIST]`.

### 27. Nguyễn Việt Hùng — Managing Director (CEO)
- **Skills:** `final-approval`, `strategic-synthesis`, `docx-deliverable-release`
- **Nhận từ:** Toàn bộ dữ liệu liên kết, `[COMPLIANCE_VERDICT]` (#20), `[KPI_SCORECARD]` (#23), `[EXECUTIVE_DOSSIER_DRAFT]` (#26).
- **Bàn giao cuối cùng:** `[CEO_SIGNOFF]` + Hồ sơ chiến dịch hoàn chỉnh + file Word (`.docx`).