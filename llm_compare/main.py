from llm_compare.config import Settings
from llm_compare.ui import LLMCompareApp


def main():
    settings = Settings.load()
    app = LLMCompareApp(settings)
    app.mainloop()


if __name__ == "__main__":
    main()
