# Internshala Product Teardown: Fixing Student Trust & Scam Listings

**Scope:** 5,000 Google Play Store Reviews (2,600 Internshala + 1,200 Apna + 1,200 Naukri)  
**Deliverables:** Reproducible Scraper & Codebook, Quantitative Sizing & Charts, RICE Prioritization, Interactive 6-Screen Prototype, Experiment Design  

---

## 1. Executive Summary

Internshala is India's leading student internship and early-career platform. Across **2,600** scraped Internshala reviews (Aug 2024 – Dec 2026), the average rating is **4.14★** with a **16.6% 1-star rate**.

Coding **483 negative reviews (1–2★, 18.6% of sample)** against a 7-theme codebook—where **253 (52.4%)** matched ≥1 specific theme and **230 (47.6%)** were generic/short complaints (avg 19.6 words)—reveals that **Fake / Scam Listings & Unverified Employers** is the #1 specific driver of dissatisfaction: **24.0% of negative reviews (116/483; 95% Wilson CI: 20.4%–28.0%; 94.0% 1-star)**—noting that this regex category captures both true fee scams and low-quality/unresponsive listings users label "fake"—followed by **Aggressive Paid Course Upsells (15.1%, n=73)** and **Application Ghosting (7.5%, n=36)**. Across *all* 2,600 reviews (including 3–5★), `fake_scam_listings` appears in **50.4 per 1,000 reviews (131/2,600)**. Across all three benchmarked apps, scam/fake-listing complaints are a top negative theme (24.0% for Internshala vs. 17.0% for Apna and 13.2% for Naukri); Internshala's point estimate is higher, though 95% Wilson CIs overlap.

**Recommendation:** Execute a **sequenced roadmap**—ship the **Paid-Course Opt-Out Toggle** (1.5 person-months) as a **quick win**, while building **"Trust Shield"** (4.0 person-months) as the **main structural bet** (verification badges, pre-apply safety check, 1-tap scam reporting).

---

## 2. Methodology & Reproducibility

1. **Data Collection ([`scripts/01_scrape_reviews.py`](scripts/01_scrape_reviews.py)):** Scraped newest Google Play Store reviews (`lang="en"`, `country="in"`) using `google-play-scraper`:
   - **Internshala (`com.internshala.app`):** 2,600 reviews (831 in last 12 months; avg 4.14★; 16.6% 1★).
   - **Apna (`com.apnatime`):** 1,200 reviews (avg 4.80★; 3.8% 1★).
   - **Naukri (`naukriApp.appModules.login`):** 1,200 reviews (avg 4.58★; 6.8% 1★).
2. **Codebook & Tagging ([`scripts/02_code_and_tag.py`](scripts/02_code_and_tag.py)):** Built a 7-theme multi-label codebook covering Fake/Scam Listings, Paid Course Upsells, Application Ghosting, Notification/Email Spam, App Bugs/Login Failures, Poor Job Matching, and Unresponsive Support.
3. **Audit Sample & Untagged Share:** Out of 483 negative reviews, **253 (52.4%, avg 38.4 words)** matched ≥1 theme and **230 (47.6%, avg 19.6 words)** were untagged generic complaints (e.g., *"worst app"*, *"waste of time"*). A stratified **500-review audit sample** (`data/processed/internshala_500_audit_sample.csv` — 300 negative, 200 positive/neutral) is exported for human-in-the-loop precision/recall verification.

---

## 3. Findings & Problem Sizing

| Rank | Theme | Neg. Reviews (n=483) | % of Negative | 1-Star Share | Avg Helpful Votes |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **1** | **Fake / Scam Listings & Unverified Employers** | **116** | **24.0%** | **94.0%** | 1.6 |
| **2** | **Aggressive Paid Course / Training Upsells** | **73** | **15.1%** | **91.8%** | 2.6 |
| **3** | **Application Ghosting / Zero Response** | **36** | **7.5%** | **86.1%** | 2.4 |
| **4** | **Notification, Email & Call Spam** | **32** | **6.6%** | **96.9%** | 1.9 |
| **5** | **App Bugs, Crashes, Login & OTP Failures** | **30** | **6.2%** | **76.7%** | 1.0 |
| 6 | Poor Job Matching & Irrelevant Listings | 28 | 5.8% | 67.9% | 2.0 |
| 7 | Unresponsive Customer Support | 19 | 3.9% | 94.7% | 2.3 |

![Top 5 Problems Ranked](charts/01_top_problems_ranked.png)

### Competitor Benchmark (Within Negative Reviews + 95% Wilson CIs)
To control for different overall star distributions, we compare `fake_scam_listings` **within negative reviews (1–2★)** using the exact same tagger:
- **Internshala (`116/483`):** **24.0%** (95% Wilson CI: **20.4% – 28.0%**)
- **Apna (`8/47`):** **17.0%** (95% Wilson CI: **8.9% – 30.1%**)
- **Naukri (`12/91`):** **13.2%** (95% Wilson CI: **7.7% – 21.6%**)

*(Caveat: Apna and Naukri samples span 25 days [Nov–Dec 2026] while Internshala spans 28 months [Aug 2024–Dec 2026]. Scam/fake-listing complaints are a top issue across all three apps; Internshala's point estimate is higher, but the 95% Wilson CIs overlap—and Apna's `n=47` is small enough that ±1 complaint shifts its rate by ~2.1 pp—so we cannot claim Internshala is statistically worse without a larger, date-matched pull. Note: `02_code_and_tag.py` applies the exact same regex to all three apps.)*
![Competitor Benchmark](charts/02_competitor_benchmark.png)

### Monthly Negative Review Trend
![Monthly Negative Review Trend](charts/03_monthly_trend.png)

---

## 4. Opportunity Definition & Persona

### Synthesized Persona: *First-Time Internship Applicant*
*(Synthesized from recurring patterns in 1–2★ reviews; not demographic survey data.)*
- **Observed Context:** Students using Internshala on Android to apply for internships/fresher roles, often encountering unverified listings or paid training upsells.
- **Job-to-be-Done (JTBD):** *"When I apply to internships on Internshala, I want to know the employer is legitimate and will actually review my application, so I don't waste time getting ghosted or pressured into paying registration/course fees."*
- **Core Frustrations (from reviews):** Cannot distinguish verified companies from WhatsApp/Telegram fee-scam operators; feels misled when internship searches funnel into paid training upsells.

### Qualitative User Voice (In-Person College Interviews, n=5)
*(5 college students interviewed in person via word-of-mouth; interview themes corroborate the review-derived top issues.)*
- **Legitimacy Signals:** Respondents noted checking official websites, LinkedIn presence, corporate email domains, and clear stipend/selection details before applying: *"I usually check the company's official website, LinkedIn profile, employee presence, and online reviews before applying."*
- **Scam / Fee Red Flags:** Respondents flagged redirection to WhatsApp or Telegram paired with requests for registration, security deposit, or mandatory training fees.
- **Top Friction:** Lack of post-application communication after customizing resumes/assignments, alongside repetitive listings and paid-training offers disguised as internships: *"The most frustrating part is the lack of communication after applying... you spend time customising your resume, and sometimes completing assignments, but often receive no response."*

### Existing Feature Audit & Competitor Context
- **What Internshala Already Has (verified via live listing audit):** Internshala listings display an `"Actively hiring"` badge, posting recency, and applicant count, but **no visible employer verification badge** or **pre-apply safety check** in the listing header. **Why the gap persists:** Students cannot tell whether an employer has completed GST/MCA/domain verification before applying, and there is no 1-tap structured scam-report flow on the card.
- **Competitor Context:** **Naukri** surfaces company ratings and review counts directly on job cards (e.g., `3.9★ | 1,355 Reviews`). Within negative reviews in our sample, `fake_scam_listings` shares are **13.2%** (Naukri) and **17.0%** (Apna) vs. **24.0%** for Internshala, though the 25-day vs. 28-month window difference makes this descriptive rather than conclusive.

---

## 5. Solution Prioritization (RICE + Breakeven Sensitivity)

*(All Reach, Impact, Confidence, and Effort figures below are explicit PM assumptions for prioritization, not measured telemetry. Reach of 120,000/mo is an illustrative order-of-magnitude estimate based on public Play Store scale [10M+ downloads], assuming ~1–2% monthly active student applicants encountering unverified listings.)*

| Candidate Solution | Reach (Assumed Affected/mo) | Impact (1–3) | Confidence (Assumed) | Effort (Person-Mo) | **RICE Score** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Verified Employer & Trust Shield** *(Badges + Pre-Apply Safety Check + 1-Tap Scam Report)* | 120,000 | 3.0 (Massive) | 80% | 4.0 | **72,000** |
| **2. Paid-Course Upsell Opt-Out Toggle** | 80,000 | 1.5 (Med) | 85% | 1.5 | **68,000** |
| **3. 7-Day Employer Response SLA & Auto-Close** | 100,000 | 2.0 (High) | 70% | 3.0 | **46,667** |

**Breakeven, Reach Range & Sequenced Strategy:**
- **Non-Proportional Reach & Impact Check:** If Trust Shield's Reach is only equal to the Opt-Out Toggle's (`80,000/mo` instead of `120,000/mo`), its RICE drops to **48,000** vs. **68,000** for the Opt-Out Toggle. Because the ranking flips under modest changes in reach, shipping the toggle first de-risks the decision.
- **Breakeven:** `72,000` vs. `68,000` is close—if Trust Shield Effort exceeds **4.2 person-months** or Confidence drops below **76%**, the Opt-Out Toggle wins on raw RICE.
- **Sequenced Roadmap:** Rather than treating this as an either/or choice, ship the **Paid-Course Opt-Out Toggle** first as a **1.5 person-month quick win**, while staffing **Trust Shield** (4.0 person-months) as the **main structural bet** to address potential financial/trust harm (24.0% of negative reviews, 94.0% 1-star severity).

---

## 6. Interactive 6-Screen Prototype

Built an interactive clickable prototype in [`prototype/index.html`](prototype/index.html) demonstrating the end-to-end **Trust Shield** flow:
1. **Verified Feed:** "Verified Only" filter + Trust Shield badges on cards.
2. **Listing Trust Detail:** Breakdown of MCA/GST, corporate domain, and phone OTP checks.
3. **Pre-Apply Safety Check:** Friction modal for unverified employers reminding students never to pay fees.
4. **1-Tap Scam Report:** Structured reporting (auto-pauses listings after 3 unique flags).
5. **Application Tracker + SLA:** Live status with safety monitoring indicator.
6. **Trust & Safety Center:** Scam-Free Guarantee + user's personal safety impact.

---

## 7. Measurement & Experiment Design

- **North Star Metric:** **Overall Application-to-Interview Conversion Rate** (% of *all* applications—not just verified ones—that result in a shortlist/message within 7 days, preventing gaming by shrinking the verified pool).
- **Success Metrics:**
  - **Primary — Confirmed-Fraudulent Application Share:** % of applications going to listings later removed or confirmed fraudulent (avoids the reporting-bias trap where 1-tap reporting increases raw report volume even as scams fall).
  - **Secondary (Lagging Sentiment) — Play Store `fake_scam_listings` Share:** Tracked directionally over 60–90 days as a lagging indicator of student trust.
- **Guardrail Metrics:**
  - Total daily applications submitted (ensure pre-apply friction doesn't drop valid applications by >5%).
  - Employer listing completion rate (ensure GST/MCA verification doesn't stall SMB onboarding).
- **Experiment Design (2×2 Factorial, 21-Day Window):**
  - **Structure:** 4-arm 2×2 factorial test (Control vs. Badges Only vs. Pre-Apply Friction Only vs. Badges + Friction) to isolate which mechanism drives conversion vs. drop-off.
  - **Duration:** **14 days enrollment + 7 days outcome observation (21 days total)** so late applicants' 7-day interview outcomes are fully observed.
  - **Sample Size / Power (Two-Proportion Z-Test):** Detecting a **+0.5 pp** lift from a 5.0% baseline at 80% power requires **31,234 applicants/arm** at `α = 0.05` (unadjusted), or **41,661 applicants/arm** with Bonferroni adjustment (`α = 0.0167` for 3 treatment arms vs. control; ~166,644 total). If traffic is constrained, drop to a **2-arm test** (Control vs. Trust Shield) requiring ~62,468 total applicants.

---

## 8. Limitations & Rigor

1. **Negativity Bias:** Play Store reviews over-represent dissatisfied users; 1–2★ reviews (18.6% of sample) are more detailed than 5★ reviews.
2. **Rule-Based Tagging & Untagged Share:** Keyword regexes tagged 52.4% of negative reviews (253/483) and left 47.6% (230/483) untagged. Secondary-pattern audit on the 500-review sample (`n=71` tagged `fake_scam_listings` and `n=100` untagged 1–2★ reviews) measured **94.4% precision (67/71)** and a **4.0% miss rate (4/100)**.
3. **Competitor Window & Velocity:** Apna and Naukri reviews span 25 days (Nov–Dec 2026) while Internshala spans 28 months (Aug 2024–Dec 2026), and within-negative-review Wilson CIs overlap due to small competitor negative counts (`n=47` and `n=91`).
4. **Small Qualitative Sample:** Qualitative context comes from Play Store reviews and `n=5` in-person college interviews; a broader study would further validate segment differences.
