# 🤖 ARIA — Five Senses · AI-901 Case Study

**ARIA** (Adaptive Reasoning & Intelligence Agent) is a teaching demo
for the **Microsoft AI-901 (Azure AI Fundamentals)** exam, framed
through a Contoso Logistics scenario.

She has **five senses**, each mapped to one Azure AI workload:

| Sense | Azure Service | What it does |
|---|---|---|
| 🧠 **Brain** | Azure OpenAI / OpenAI / Groq | Reasons & generates text |
| 👁️ **Eyes** | Azure AI Vision | Captions, tags, objects, OCR |
| 👂 **Ears** | Azure AI Speech | Speech-to-Text & Text-to-Speech |
| 📖 **Reading** | Azure AI Document Intelligence | Extracts fields from forms |
| 💬 **Language** | Azure AI Language | Sentiment, NER, key phrases |

…plus two cross-cutting lessons:

| Tab | What it's for |
|---|---|
| ⚖️ **Responsible AI** | Microsoft's 6 RAI principles with paired failure / fix demos + a quiz |
| 💭 **Talk to ARIA** | The agent — chat, streaming, mic input, tool routing |

---

## ⚡ 60-second start (free, no Azure account needed)

```bash
# 1. Unzip / clone, then:
cd aria_app

# 2. (Optional) virtual env
python -m venv .venv && source .venv/bin/activate
#   Windows: .venv\Scripts\activate

# 3. Install
pip install -r requirements.txt

# 4. Run
streamlit run app.py
```

The app opens with **every tab working in DEMO mode** — fully offline.
Perfect for the first class.

### Upgrade Brain to a real LLM in 60 seconds — **free**

1. Sign up at **[console.groq.com](https://console.groq.com)** (no credit card).
2. Create an API key.
3. `cp .env.example .env`
4. Paste the key into `GROQ_API_KEY=…` in `.env`
5. Restart the app — Brain & Talk-to-ARIA are now running on real
   open-source Llama 3.3 70B with very fast streaming.

---

## 🔌 The three Brain providers

ARIA's Brain is provider-agnostic — same Python SDK, swap the constructor:

| Provider | Best for | Cost | How to enable |
|---|---|---|---|
| **Groq** | Class demos, free hands-on labs | Free tier | `GROQ_API_KEY=…` |
| **OpenAI** | If your company allows OpenAI direct | Pay-per-token | `OPENAI_API_KEY=…` |
| **Azure OpenAI / Foundry** | The production target the exam tests | Azure billing | `AZURE_OPENAI_ENDPOINT=` / `AZURE_OPENAI_KEY=` |

If multiple are configured, ARIA picks the highest-priority one
(Azure > OpenAI > Groq), but the **Brain tab** has a dropdown to
switch live — a great teaching moment ("same prompt, three providers, see how they differ").

For the **four other senses** (Eyes, Ears, Reading, Language) the live
upgrade is Azure-only. Each sense's keys are in `.env.example`. You can
upgrade them independently — Brain on Groq and Eyes on Azure is fine.

---

## 🧑‍🏫 How to use this in class — instructor flow

This app is the demo platform for **Week 1 Module 2 (AI-901)**.

### Suggested 50-minute walkthrough

| Time | Tab | What to do |
|---|---|---|
| 0–3 | 🏠 Home | Tell the ARIA story; show how a single customer call touches all five senses |
| 3–13 | 🧠 Brain | Walk through tokens, system/user messages, temperature, streaming. Switch provider mid-demo to show same code → different LLMs |
| 13–18 | 👁️ Eyes | Analyze the warehouse sample; point out caption + tags + objects + OCR from one Azure call |
| 18–22 | 👂 Ears | Transcribe the customer call sample; switch to TTS, pick a regional voice |
| 22–26 | 📖 Reading | Run the sample invoice; contrast OCR ("just text") with field extraction (structured) |
| 26–31 | 💬 Language | Use the angry-customer email; show sentiment + NER + key phrases |
| 31–41 | ⚖️ Responsible AI | Walk Fairness → Reliability → Privacy fast (one slide each); have learners do the quiz at the bottom |
| 41–49 | 💭 Talk to ARIA | The finale — record a question via mic, upload a container photo, ask ARIA what to do. Show the tool-call blocks. |
| 49–50 | Wrap | Show the AI-901 mapping table on the home page |

### Per-sense teaching template (the same across every tab)

1. **Concept callout (💡)** — what you're about to see, plain English
2. **Interactive demo** — input, output, metrics
3. **The code that powers this tab (📝)** — the actual Python SDK call
4. **AI-901 takeaway** — what the exam expects you to know

This consistency is intentional — once learners crack one tab the
others feel familiar.

---

## 📁 Project layout

```
aria_app/
├── app.py                          # Streamlit entry — sidebar + router + home
├── tabs/
│   ├── brain.py                    # 🧠 Generative AI (Azure / OpenAI / Groq)
│   ├── eyes.py                     # 👁️ Computer Vision
│   ├── ears.py                     # 👂 Speech
│   ├── reading.py                  # 📖 Document Intelligence
│   ├── language.py                 # 💬 NLP
│   ├── responsible_ai.py           # ⚖️ The six MS principles
│   └── talk_to_aria.py             # 💭 The agent — chat + mic + tool calls
├── utils/
│   ├── styles.py                   # Palette, CSS, shared UI helpers
│   ├── config.py                   # Env loading + per-sense LIVE detection
│   └── llm.py                      # Unified LLM client (Azure / OpenAI / Groq)
├── requirements.txt
├── .env.example
└── README.md
```

Each tab is **self-contained**: own mocks, own live Azure call, own
teaching content, own SDK snippet. You can lift any tab into another
project as a standalone example.

---

## 🎯 What this app teaches (AI-901 alignment)

| AI-901 syllabus item | Where in the app |
|---|---|
| Common AI workloads | Home + every tab |
| Generative AI **and agents** | 🧠 Brain + 💭 Talk to ARIA |
| Computer vision workloads | 👁️ Eyes |
| NLP workloads | 💬 Language |
| Document intelligence | 📖 Reading |
| Speech | 👂 Ears |
| Responsible AI principles | ⚖️ Responsible AI |
| Fundamental ML principles *(intro)* | Concept callouts |

---

## 🛟 Troubleshooting

**"ModuleNotFoundError: No module named 'azure...'"**
→ You're trying to run a sense in live mode without its SDK installed.
Run `pip install -r requirements.txt`, or remove that sense's keys
from `.env` to drop back to demo mode.

**"Azure ... call failed: 401 / 403"**
→ Wrong key, wrong endpoint, or wrong region. Check `.env` against
your Azure portal resource page. The app falls back to demo output.

**"Groq returned 400 — model not found"**
→ Groq model names change. Check the current list at
`console.groq.com/docs/models` and update `GROQ_MODEL` in `.env`.

**"My Foundry deployment isn't called gpt-4o-mini"**
→ In Foundry, the *deployment name* (not the model name) is what goes
in `AZURE_OPENAI_DEPLOYMENT`. They're often different.

**Microphone in Talk-to-ARIA doesn't show up**
→ Browser permission. The first time the mic widget appears, your
browser asks for mic access — accept it. On Safari, you need HTTPS or
`localhost` (not a LAN IP).

---

## 📜 License

MIT — use it in your classes, modify it, fork it.
