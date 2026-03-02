import threading

import customtkinter as ctk

from llm_compare.config import Settings
from llm_compare.llm import ClaudeClient, GPTClient, GeminiClient


PROVIDERS = ("claude", "gpt", "gemini")
BUTTON_COLORS = {
    "claude": ("#D97706", "#B45309"),   # amber
    "gpt":    ("#10B981", "#059669"),    # green
    "gemini": ("#3B82F6", "#2563EB"),    # blue
}


class LLMCompareApp(ctk.CTk):
    def __init__(self, settings: Settings | None = None):
        super().__init__()

        self.settings = settings or Settings.load()
        self._clients: dict = {}
        self._init_clients()

        self.title("LLM Compare")
        self.geometry("1100x700")
        self.minsize(900, 550)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self._build_ui()

    # ------------------------------------------------------------------
    # Client init
    # ------------------------------------------------------------------
    def _init_clients(self):
        s = self.settings
        if s.claude_api_key:
            self._clients["claude"] = ClaudeClient(s.claude_api_key, s.claude_model)
        if s.openai_api_key:
            self._clients["gpt"] = GPTClient(s.openai_api_key, s.openai_model)
        if s.gemini_api_key:
            self._clients["gemini"] = GeminiClient(s.gemini_api_key, s.gemini_model)

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # --- Query section ---
        query_frame = ctk.CTkFrame(self, fg_color="transparent")
        query_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        query_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(query_frame, text="Enter your query:", font=ctk.CTkFont(size=14, weight="bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 5)
        )
        self.query_input = ctk.CTkTextbox(query_frame, height=80, font=ctk.CTkFont(size=13))
        self.query_input.grid(row=1, column=0, sticky="ew")

        # --- Buttons ---
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")

        self.buttons: dict[str, ctk.CTkButton] = {}
        for i, provider in enumerate(PROVIDERS):
            btn = ctk.CTkButton(
                btn_frame,
                text=provider.capitalize(),
                width=140,
                height=36,
                fg_color=BUTTON_COLORS[provider][0],
                hover_color=BUTTON_COLORS[provider][1],
                command=lambda p=provider: self._on_single(p),
            )
            btn.grid(row=0, column=i, padx=(0, 10))
            self.buttons[provider] = btn

        compare_btn = ctk.CTkButton(
            btn_frame, text="Compare All", width=160, height=36,
            fg_color="#8B5CF6", hover_color="#7C3AED",
            command=self._on_compare_all,
        )
        compare_btn.grid(row=0, column=len(PROVIDERS), padx=(10, 0))
        self.buttons["compare_all"] = compare_btn

        # --- Response textboxes ---
        resp_frame = ctk.CTkFrame(self, fg_color="transparent")
        resp_frame.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="nsew")
        for i in range(3):
            resp_frame.grid_columnconfigure(i, weight=1)
        resp_frame.grid_rowconfigure(1, weight=1)

        self.response_boxes: dict[str, ctk.CTkTextbox] = {}
        for i, provider in enumerate(PROVIDERS):
            ctk.CTkLabel(resp_frame, text=f"{provider.capitalize()} Response", font=ctk.CTkFont(size=13, weight="bold")).grid(
                row=0, column=i, sticky="w", padx=5, pady=(0, 4)
            )
            tb = ctk.CTkTextbox(resp_frame, font=ctk.CTkFont(size=12), wrap="word")
            tb.grid(row=1, column=i, padx=5, sticky="nsew")
            self.response_boxes[provider] = tb

        # --- Clear button ---
        clear_btn = ctk.CTkButton(
            self, text="Clear All", width=120, height=32,
            fg_color="#6B7280", hover_color="#4B5563",
            command=self._on_clear,
        )
        clear_btn.grid(row=3, column=0, padx=20, pady=(0, 20))
        self.buttons["clear"] = clear_btn

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def _get_prompt(self) -> str:
        return self.query_input.get("1.0", "end").strip()

    def _set_response(self, provider: str, text: str):
        box = self.response_boxes[provider]
        box.delete("1.0", "end")
        box.insert("1.0", text)

    def _on_single(self, provider: str):
        prompt = self._get_prompt()
        if not prompt:
            self._set_response(provider, "Please enter a query first.")
            return
        client = self._clients.get(provider)
        if not client:
            self._set_response(provider, f"Error: No API key configured for {provider}.")
            return
        self._set_response(provider, "Loading...")
        self._set_buttons_state("disabled")
        threading.Thread(target=self._call_llm, args=(provider, prompt), daemon=True).start()

    def _on_compare_all(self):
        prompt = self._get_prompt()
        if not prompt:
            for p in PROVIDERS:
                self._set_response(p, "Please enter a query first.")
            return
        self._set_buttons_state("disabled")
        for provider in PROVIDERS:
            client = self._clients.get(provider)
            if not client:
                self._set_response(provider, f"Error: No API key configured for {provider}.")
                continue
            self._set_response(provider, "Loading...")
            threading.Thread(target=self._call_llm, args=(provider, prompt), daemon=True).start()

    def _call_llm(self, provider: str, prompt: str):
        try:
            result = self._clients[provider].generate(prompt)
        except Exception as e:
            result = f"Error: {e}"
        self.after(0, self._set_response, provider, result)
        self.after(0, self._set_buttons_state, "normal")

    def _on_clear(self):
        self.query_input.delete("1.0", "end")
        for box in self.response_boxes.values():
            box.delete("1.0", "end")

    def _set_buttons_state(self, state: str):
        for btn in self.buttons.values():
            btn.configure(state=state)
