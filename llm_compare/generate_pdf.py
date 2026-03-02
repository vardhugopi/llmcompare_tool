"""Generate the AI Journey Post #7 PDF document."""

from pathlib import Path

from fpdf import FPDF


BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "AI_Journey_Post7_LLM_Compare.pdf"
SCREENSHOT = BASE / "app_screenshot.png"


class JourneyPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, "AI Journey - Post #7 | LLM Compare Tool", align="R")
        self.ln(12)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(140, 140, 140)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def section_title(self, title: str):
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(30, 30, 30)
        self.cell(0, 12, title)
        self.ln(6)
        self.set_draw_color(139, 92, 246)
        self.set_line_width(0.8)
        self.line(self.get_x(), self.get_y(), self.get_x() + 190, self.get_y())
        self.ln(8)

    def subsection(self, title: str):
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(60, 60, 60)
        self.cell(0, 10, title)
        self.ln(8)

    def body_text(self, text: str):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(50, 50, 50)
        self.multi_cell(0, 6, text)
        self.ln(4)

    def code_block(self, code: str):
        self.set_font("Courier", "", 9)
        self.set_fill_color(245, 245, 245)
        self.set_text_color(30, 30, 30)
        x = self.get_x()
        w = self.w - self.l_margin - self.r_margin
        self.set_draw_color(200, 200, 200)
        self.rect(x, self.get_y(), w, 6 * (code.count("\n") + 1) + 4)
        self.ln(2)
        for line in code.split("\n"):
            self.cell(4)
            self.cell(0, 6, line)
            self.ln()
        self.ln(4)

    def bullet(self, text: str, bold_prefix: str = ""):
        self.cell(6)
        if bold_prefix:
            self.set_font("Helvetica", "B", 10)
            self.set_text_color(50, 50, 50)
            bw = self.get_string_width(bold_prefix) + 2
            self.cell(bw, 6, bold_prefix)
            self.set_font("Helvetica", "", 10)
            self.multi_cell(0, 6, text)
        else:
            self.set_font("Helvetica", "", 10)
            self.set_text_color(50, 50, 50)
            self.multi_cell(0, 6, f"* {text}")
        self.ln(2)


def build():
    pdf = JourneyPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ---- PAGE 1: Title & Prompt ----
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 26)
    pdf.set_text_color(139, 92, 246)
    pdf.cell(0, 16, "AI Journey - Post #7", align="C")
    pdf.ln(12)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 12, "Building an LLM Compare Tool with Python", align="C")
    pdf.ln(8)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "Compare Claude, GPT-4o & Gemini side-by-side with one click", align="C")
    pdf.ln(16)

    pdf.section_title("1. The Prompt - Context Engineering for Code Gen")
    pdf.body_text(
        "The prompt below uses 7 key elements to produce production-grade code "
        "from any LLM. Each element serves a specific purpose in guiding the model."
    )

    elements = [
        ("ROLE: ", "Sets expertise level - 'Senior Python engineer, 15 yrs experience, clean architecture'"),
        ("CONTEXT: ", "Grounds the LLM in YOUR project - tech stack, existing files, constraints"),
        ("CONSTRAINTS: ", "Hard rules - SOLID principles, no hardcoded values, functions < 20 lines"),
        ("CHAIN OF THOUGHT: ", "Forces step-by-step reasoning BEFORE writing code"),
        ("FEW-SHOT EXAMPLES: ", "Shows exact pattern you want AND what to avoid"),
        ("OUTPUT FORMAT: ", "Guarantees consistent structure - Summary, Files, Code, Tests"),
        ("GUARDRAILS: ", "Safety net - ask before big changes, never delete tests, flag breaking changes"),
    ]
    for bold, text in elements:
        pdf.bullet(text, bold)

    pdf.ln(4)
    pdf.subsection("Example Prompt Structure")
    pdf.code_block(
        "### ROLE\n"
        "You are a senior Python software engineer...\n"
        "\n"
        "### CONTEXT\n"
        "Building an LLM comparison desktop app.\n"
        "Tech: Python 3.14, CustomTkinter, Anthropic/OpenAI/Google SDKs\n"
        "\n"
        "### CONSTRAINTS\n"
        "- SOLID principles | Threaded API calls | Unit tests for all\n"
        "\n"
        "### CHAIN OF THOUGHT\n"
        "1.Understand 2.Analyze 3.Design 4.Dependencies\n"
        "5.Edge Cases 6.Implement 7.Test 8.Verify\n"
        "\n"
        "### TASK\n"
        "[Your specific feature request here]\n"
        "\n"
        "### OUTPUT FORMAT\n"
        "Summary -> Files Changed -> Implementation -> Tests"
    )

    # ---- PAGE 2: Folder Structure ----
    pdf.add_page()
    pdf.section_title("2. Production-Grade Folder Structure")
    pdf.body_text(
        "The project follows clean architecture principles: config, LLM clients, "
        "UI, and tests are fully separated. Each module has a single responsibility."
    )

    pdf.code_block(
        "llm_compare/\n"
        "|-- main.py                  # Entry point\n"
        "|-- requirements.txt         # Dependencies\n"
        "|-- .env                     # API keys (gitignored)\n"
        "|-- config/\n"
        "|   |-- __init__.py\n"
        "|   |-- settings.py          # Loads .env, Settings dataclass\n"
        "|-- ui/\n"
        "|   |-- __init__.py\n"
        "|   |-- app.py               # CustomTkinter UI + threading\n"
        "|-- llm/\n"
        "|   |-- __init__.py\n"
        "|   |-- base.py              # Abstract LLMClient interface\n"
        "|   |-- claude_client.py     # Anthropic SDK\n"
        "|   |-- gpt_client.py        # OpenAI SDK\n"
        "|   |-- gemini_client.py     # Google GenAI SDK\n"
        "|-- tests/\n"
        "    |-- test_config.py       # 7 tests - settings, validation\n"
        "    |-- test_llm.py          # 6 tests - mocked API calls\n"
        "    |-- test_ui.py           # 13 tests - buttons, actions"
    )

    pdf.ln(2)
    pdf.subsection("Key Architecture Decisions")
    decisions = [
        ("Abstract Base: ", "LLMClient.generate(prompt)->str. Adding Mistral takes ~15 lines."),
        ("Threading: ", "API calls run in background threads. UI never freezes."),
        ("Config: ", "python-dotenv loads .env. Settings dataclass validates keys."),
        ("Error Handling: ", "API errors display inline in the respective textbox."),
        ("Testability: ", "26 unit tests with mocked SDKs. All passing."),
    ]
    for bold, text in decisions:
        pdf.bullet(text, bold)

    pdf.ln(4)
    pdf.subsection("LLM Client Pattern (Example: Claude)")
    pdf.code_block(
        "class ClaudeClient(LLMClient):\n"
        "    def __init__(self, api_key, model='claude-sonnet-4-20250514'):\n"
        "        self.client = anthropic.Anthropic(api_key=api_key)\n"
        "        self.model = model\n"
        "\n"
        "    def generate(self, prompt: str) -> str:\n"
        "        response = self.client.messages.create(\n"
        "            model=self.model, max_tokens=1024,\n"
        "            messages=[{'role': 'user', 'content': prompt}],\n"
        "        )\n"
        "        return response.content[0].text"
    )

    # ---- PAGE 3: App Screenshot & Summary ----
    pdf.add_page()
    pdf.section_title("3. The App in Action")
    pdf.body_text(
        'Query: "What is the best LLM to generate Python code with test cases?" '
        "All three models respond simultaneously via Compare All. "
        "Each response appears in its own labeled textbox."
    )

    if SCREENSHOT.exists():
        pw = pdf.w - pdf.l_margin - pdf.r_margin
        pdf.image(str(SCREENSHOT), x=pdf.l_margin, w=pw)
    else:
        pdf.body_text("[Screenshot: app_screenshot.png not found]")

    pdf.ln(6)

    pdf.subsection("How to Run")
    pdf.code_block(
        "# 1. Clone and install\n"
        "pip install -r llm_compare/requirements.txt\n"
        "\n"
        "# 2. Set your API keys in llm_compare/.env\n"
        "ANTHROPIC_API_KEY=sk-ant-...\n"
        "OPENAI_API_KEY=sk-...\n"
        "GEMINI_API_KEY=AIza...\n"
        "\n"
        "# 3. Launch\n"
        "python -m llm_compare.main\n"
        "\n"
        "# 4. Run tests\n"
        "pytest llm_compare/tests/ -v  # 26 tests passing"
    )

    pdf.ln(4)
    pdf.subsection("What I Learned Comparing Models")
    learnings = [
        "Response length varies wildly - Gemini concise, Claude thorough, GPT in between",
        "Error handling matters - rate limits & timeouts hit differently per provider",
        "Latency is a real differentiator when you see all three race side-by-side",
        "Each model has distinct strengths for different types of queries",
    ]
    for item in learnings:
        pdf.bullet(item)

    pdf.ln(6)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(139, 92, 246)
    pdf.cell(0, 8, "#AI  #LLM  #Python  #Claude  #GPT  #Gemini  #BuildInPublic  #AIJourney", align="C")

    pdf.output(str(OUTPUT))
    print(f"PDF generated: {OUTPUT}")


if __name__ == "__main__":
    build()
