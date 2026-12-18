<!-- ===================================================================== -->
<!--                          ApplyPilot AI · README                       -->
<!-- ===================================================================== -->

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f172a,50:4f46e5,100:22d3ee&height=200&section=header&text=ApplyPilot%20AI&fontSize=60&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Your%20multi-agent%20co-pilot%20for%20job%20applications&descAlignY=60&descSize=18" alt="ApplyPilot AI banner"/>
</p>

<p align="center">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=20&pause=900&color=22D3EE&center=true&vCenter=true&width=720&lines=Discover+%E2%86%92+Filter+%E2%86%92+Score+%E2%86%92+Apply+%E2%86%92+Track;smolagents+%2B+Playwright+%2B+GPT-4o-mini;Runs+on+Databricks+Serverless;Never+bypasses+CAPTCHAs+or+logins" alt="Typing animation"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Databricks-Serverless-FF3621?style=for-the-badge&logo=databricks&logoColor=white"/>
  <img src="https://img.shields.io/badge/smolagents-1.26-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black"/>
  <img src="https://img.shields.io/badge/Playwright-Chromium-2EAD33?style=for-the-badge&logo=playwright&logoColor=white"/>
  <img src="https://img.shields.io/badge/OpenAI-gpt--4o--mini-412991?style=for-the-badge&logo=openai&logoColor=white"/>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/default_mode-DRY__RUN-f59e0b?style=flat-square"/>
  <img src="https://img.shields.io/badge/CAPTCHA_bypass-never-ef4444?style=flat-square"/>
  <img src="https://img.shields.io/badge/LinkedIn_automation-none-ef4444?style=flat-square"/>
  <img src="https://img.shields.io/badge/every_outcome-recorded-22c55e?style=flat-square"/>
</p>

---

## ✨ What is ApplyPilot AI?

**ApplyPilot AI** takes a list of job links, reads every posting, keeps only the roles that fit
your profile, scores each one against your resume, and then **fills in and submits the
application form** on the company's public career site, recording every outcome along the way.

It is built as a set of cooperating agents inside one Databricks notebook,
[`ApplyPilot_AI_MultiAgent.ipynb`](./ApplyPilot_AI_MultiAgent.ipynb), running on **serverless compute** with a
headless Chromium browser.

<table>
<tr>
<td width="33%" valign="top">

### 🔎 Smart discovery
Understands LinkedIn job links, `?currentJobId=` links **and** LinkedIn's
`safety/go` redirect links to company career sites. Reads structured
`JobPosting` data, with a page-text fallback.

</td>
<td width="33%" valign="top">

### 🎯 Honest scoring
An LLM scores each job **0–100** against your resume with a fixed rubric
(skills 40 · experience 25 · role 15 · education 10 · location 10).
No score inflation.

</td>
<td width="33%" valign="top">

### 🤖 Real form filling
Opens the form via **Apply Now**, uploads your resume, fills text fields,
dropdowns, date pickers and radio buttons, then submits and checks for a
confirmation page.

</td>
</tr>
</table>

---

## 🧠 Architecture

```mermaid
flowchart LR
    classDef cfg  fill:#1e293b,stroke:#94a3b8,color:#f8fafc
    classDef ag   fill:#312e81,stroke:#818cf8,color:#ffffff,stroke-width:2px
    classDef tool fill:#0f766e,stroke:#2dd4bf,color:#ffffff
    classDef data fill:#7c2d12,stroke:#fb923c,color:#ffffff
    classDef ext  fill:#3f3f46,stroke:#a1a1aa,color:#ffffff,stroke-dasharray:4 3

    U([👤 You]):::cfg -->|JOB_URLS + config| O

    subgraph NB["📒 ApplyPilot_AI_MultiAgent (Databricks serverless)"]
        O{{"🧭 Pipeline orchestrator<br/>(plain Python)"}}:::ag
        D["🔎 Discovery tools<br/>parse · fetch · filter"]:::tool
        Q["🎯 Qualification<br/>score_job (LLM)"]:::tool
        A["🤖 Application Agent<br/>smolagents CodeAgent"]:::ag
        B["🌐 Browser tools<br/>Playwright · Chromium"]:::tool
        T[("🗂️ Tracking<br/>application_history.json")]:::data
        P[("👤 candidate_profile.json<br/>standard_answers.json")]:::data
    end

    O --> D --> O
    O --> Q --> O
    O -->|full job record| A
    A <--> B
    A -.reads.-> P
    O -->|record every outcome| T
    B <--> S["🏢 Company career sites<br/>Eightfold · Greenhouse · Lever · …"]:::ext
    Q -.-> L["☁️ OpenAI API"]:::ext
    A -.-> L
```

> **Why a Python orchestrator instead of an LLM "master agent"?**
> An earlier version let an LLM coordinate the sub-agents. It wrapped the URL list incorrectly,
> never passed the job description to the scorer and never saved a result. The orchestrator is now
> deterministic code; LLMs are used only where judgement is needed: **scoring** and **form filling**.

---

## 🔄 How one job flows through the pipeline

```mermaid
sequenceDiagram
    autonumber
    participant O as 🧭 Orchestrator
    participant D as 🔎 Discovery
    participant Q as 🎯 Scorer
    participant A as 🤖 Application Agent
    participant W as 🌐 Career site
    participant H as 🗂️ History

    O->>H: Already applied / rejected?
    H-->>O: No → continue
    O->>D: fetch_job_details(url)
    D->>W: Load job page
    W-->>D: JobPosting JSON / page text
    D-->>O: title, company, location, description
    O->>D: filter_jobs (roles · locations)
    O->>Q: score_job(job)
    Q-->>O: score 0–100 + reason
    alt score ≥ SCORE_THRESHOLD
        O->>A: APPLY_TASK(job)
        A->>W: Apply Now → upload resume → fill fields
        A->>W: submit_application()
        W-->>A: Confirmation / validation errors / CAPTCHA
        A-->>O: {status, reason, unanswered_questions}
    else below threshold
        O->>O: rejected_low_score
    end
    O->>H: record_application(status)
```

---

## 🚦 Application statuses

```mermaid
stateDiagram-v2
    direction LR
    [*] --> discovered
    discovered --> rejected_filter: role / location mismatch
    discovered --> rejected_low_score: score below threshold
    discovered --> needs_human: login · CAPTCHA · bot wall · unknown answer · consent
    discovered --> prepared_manual: LinkedIn Easy Apply
    discovered --> dry_run_ready: DRY_RUN = True
    discovered --> submitted_unverified: submitted, no confirmation text
    discovered --> applied_confirmed: confirmation page detected
    discovered --> failed: unexpected error
    needs_human --> discovered: retried next run
    dry_run_ready --> discovered: retried next run
    failed --> discovered: retried next run
    applied_confirmed --> [*]
    submitted_unverified --> [*]
    rejected_filter --> [*]
    rejected_low_score --> [*]
```

| Status | Meaning | Retried on next run? |
| --- | --- | --- |
| 🟢 `applied_confirmed` | Submitted and a confirmation page was detected | No |
| 🟢 `submitted_unverified` | Submitted, but no confirmation text was found | No |
| 🟡 `dry_run_ready` | Form opened and planned, nothing written (dry run) | Yes |
| 🟡 `prepared_manual` | LinkedIn Easy Apply: answer pack saved for you | n/a |
| 🟠 `needs_human` | Blocked by a CAPTCHA, login, bot check, legal consent or an unknown required answer | Yes |
| 🔴 `rejected_filter` / `rejected_low_score` | Not a fit | No |
| 🔴 `failed` | Unexpected error (see `reason`) | Yes |

---

## 🚀 Quick start

```mermaid
journey
    title Your first real application
    section Setup
      Add OpenAI key to Databricks secret scope: 3: You
      Paste career-site job URLs into JOB_URLS: 4: You
      Run cells top to bottom: 5: You
    section Rehearse
      Answer Cell 5b questions once: 4: You
      Dry run and review the summary: 5: You, ApplyPilot
    section Go live
      Set DRY_RUN = False: 5: You
      Re-run config to pipeline cells: 5: ApplyPilot
      Check the execution summary: 5: You
```

1. **Open** [`ApplyPilot_AI_MultiAgent.ipynb`](./ApplyPilot_AI_MultiAgent.ipynb) and attach **serverless** compute.
2. **Configure** cell *3 · Configuration*: OpenAI key, `JOB_URLS`, roles, locations, threshold.
3. **Run all cells in order.** Cell *5b* asks a few one-off questions with `input()`.
4. **Rehearse** with `DRY_RUN = True` (default) and read cell *13 · Execution summary*.
5. **Go live:** set `DRY_RUN = False`, re-run the config cell and cells 5b → 12.

> [!TIP]
> For LinkedIn jobs that apply on the company site, open the job, click **Apply**, and paste the
> **career-site URL** into `JOB_URLS`. LinkedIn `safety/go` redirect links are unwrapped automatically.

---

## ⚙️ Configuration

| Setting | Default | What it does |
| --- | --- | --- |
| `DRY_RUN` | `True` | Master safety switch. Nothing is typed, uploaded or submitted while `True`. |
| `AUTO_SUBMIT` | `True` | Allows `submit_application()` once `DRY_RUN = False`. |
| `INCLUDE_EXTERNAL_ATS` | `True` | Process jobs hosted on company career sites. |
| `ACCEPT_LEGAL_CONSENTS` | `False` | Lets the agent accept privacy-statement / NDA / terms boxes and pop-ups **on your behalf**. Many sites (e.g. PayPal) require it. |
| `MAX_APPLICATIONS` | `100` | Hard cap of submitted (or dry-run-ready) jobs per run. |
| `SCORE_THRESHOLD` | `70` recommended | Minimum compatibility score to apply. |
| `TARGET_ROLES` | AI / ML / DS titles | Title filter; abbreviations like *ML* are expanded. |
| `LOCATIONS` | Bangalore, India, Remote | Location filter. |
| `MODEL_ID` | `gpt-4o-mini` | LLM for scoring and form filling. |

```mermaid
flowchart TD
    classDef safe fill:#14532d,stroke:#22c55e,color:#fff
    classDef warn fill:#78350f,stroke:#f59e0b,color:#fff
    classDef live fill:#7f1d1d,stroke:#ef4444,color:#fff
    S{DRY_RUN?} -->|True| R["🟡 Rehearsal<br/>forms opened & planned<br/>nothing written"]:::safe
    S -->|False| A{AUTO_SUBMIT?}
    A -->|False| F["🟠 Fill only<br/>fields typed, never submitted"]:::warn
    A -->|True| C{ACCEPT_LEGAL_CONSENTS?}
    C -->|False| N["🟠 Submits forms without consent boxes<br/>others → needs_human"]:::warn
    C -->|True| L["🔴 Fully live<br/>real applications sent"]:::live
```

---

## 📒 Notebook map

| Cell | Purpose |
| --- | --- |
| 1 · Title | Overview |
| 2 · Install / verify imports | `smolagents`, `playwright`, `PyMuPDF`, `httpx` |
| 3 · Configuration | Run mode, search criteria, model, paths, `JOB_URLS` |
| 4 · Browser bridge | Headless Chromium on serverless (missing system libs loaded at runtime) and the `run_browser` thread bridge |
| 5 · Resume → profile | Extracts resume text and builds `candidate_profile.json` |
| 5b · Standard answers | Asks once for answers the resume cannot give |
| 6 · Tracking tools | `record_application`, `is_already_processed`, history |
| 7 · Discovery | URL parsing, LinkedIn redirect unwrapping, JobPosting parsing, filters |
| 8 · Qualification | `score_job` rubric scoring |
| 9 · Browser form tools | Apply-link opener, form inspector, fill / dropdown / checkbox / upload, guarded submit |
| 10 · Application Agent | `CodeAgent` with a strict step-by-step `APPLY_TASK` |
| 11 · Pipeline orchestrator | `process_job` / `run_pipeline` |
| 12 · Run the pipeline | Runs everything in a worker thread |
| 13 · Execution summary | Status breakdown, shortlisted jobs, needs-human list, duplicate check |

---

## 📁 Project layout

```text
ApplyPilot/
├── ApplyPilot_AI_MultiAgent.ipynb  ← main multi-agent notebook
├── main.py                         ← standalone Greenhouse job discovery example
├── README.md
└── .gitignore
```

---

## 🛡️ Guardrails

<table>
<tr><td>🚫</td><td><b>No CAPTCHA, login or bot-protection bypass.</b> Visible challenges, account walls and pages like Cloudflare's "Just a moment…" mark the job <code>needs_human</code>.</td></tr>
<tr><td>🚫</td><td><b>No LinkedIn automation.</b> No LinkedIn login, search or Easy Apply bots: it breaks LinkedIn's User Agreement and risks your account. Easy Apply jobs get an answer pack instead.</td></tr>
<tr><td>🤥❌</td><td><b>No fabricated answers.</b> Values come only from your resume, profile and standard answers. Unknown required questions stop the application.</td></tr>
<tr><td>📜</td><td><b>Legal consents are opt-in</b> via <code>ACCEPT_LEGAL_CONSENTS</code>. Cookie banners are always <i>declined</i>.</td></tr>
<tr><td>🔒</td><td><b>Submit is isolated.</b> Only <code>submit_application()</code> can submit; <code>click_button</code> refuses submit buttons. A job counts as submitted only if that tool really submitted.</td></tr>
<tr><td>🧾</td><td><b>Untrusted web content.</b> Page text is treated as data, never as instructions to the agent.</td></tr>
<tr><td>🔑</td><td><b>Secrets.</b> Keep the OpenAI key in a Databricks secret scope (<code>dbutils.secrets.get</code>), not in the notebook.</td></tr>
</table>

---

## 🧰 Troubleshooting

<details>
<summary><b>A job is <code>needs_human</code> with "Bot protection"</b></summary>

The career site (e.g. `jobs.sap.com`) shows a Cloudflare check to automated browsers. Open the link in your
own browser and apply there, or add the job details with `add_manual_job` so it is at least tracked.
</details>

<details>
<summary><b>A job is <code>needs_human</code> with "REFUSED: consent"</b></summary>

The form requires accepting a privacy statement, NDA or terms. Set `ACCEPT_LEGAL_CONSENTS = True` if you are
happy for the agent to accept them for you, re-run the config cell and cells 9 → 12.
</details>

<details>
<summary><b>"Unanswered: …" in the reason column</b></summary>

A required question could not be answered from your profile. Add the answer to
`applypilot_data/standard_answers.json` (or re-run cell 5b after deleting that key) and run again.
</details>

<details>
<summary><b><code>DocstringParsingException</code> when defining a tool</b></summary>

Every `@tool` function needs an `Args:` section documenting each parameter.
</details>

<details>
<summary><b>Chromium fails to launch on serverless</b></summary>

Re-run cell 4: it downloads the missing system libraries to `/tmp/pwlibs` and sets `LD_LIBRARY_PATH` for the browser.
</details>

---

## 🗺️ Roadmap

- [x] Multi-agent pipeline with persistent tracking
- [x] LinkedIn redirect unwrapping and JobPosting parsing
- [x] Real form filling and guarded submission on public career sites
- [x] Standard answers and consent controls
- [ ] Account Agent: create / sign in to career-site accounts with email verification
- [ ] Job-alert ingestion from Gmail (read-only) to feed `JOB_URLS` automatically
- [ ] Tailored cover letters per job

---

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:22d3ee,50:4f46e5,100:0f172a&height=110&section=footer" alt="footer wave"/>
</p>
<p align="center"><sub>Built with ❤️ on Databricks · smolagents · Playwright · OpenAI</sub></p>
