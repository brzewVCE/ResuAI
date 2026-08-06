# docs/API_KEY_INSTRUCTIONS.md

## Configuring AI Providers and Models in ResuAI (via LangChain)

ResuAI uses **LangChain**, which allows you to use almost any LLM provider (Google Gemini, OpenAI, Anthropic, Ollama, etc.) for AI-powered content generation.

### 1. Get an API Key

#### Option A: Google Gemini (Free Tier Available)
1. **Visit Google AI Studio:** Go to [https://aistudio.google.com/](https://aistudio.google.com/).
2. **Sign In & Create Key:** Generate a new API key.
3. Recommended free-tier models: `gemini-2.5-flash-lite`, `gemini-3.5-flash`, `gemini-3.6-flash`.

#### Option B: OpenAI
1. **Visit OpenAI Platform:** Go to [https://platform.openai.com/](https://platform.openai.com/).
2. **Create Key:** Generate a new API key.
3. Recommended models: `gpt-4o-mini`, `gpt-4o`.

---

### 2. Configure `ai_config.json`

1. **Locate `ai_config.json.example`:** Found in `static/scripts/ai_config.json.example`.
2. **Copy to `ai_config.json`:**
   Ensure `static/scripts/ai_config.json` exists. (It is listed in `.gitignore` to prevent committing your secret keys).
3. **Example configuration for Google Gemini:**
   ```json
   {
       "provider": "google_genai",
       "model_name": "gemini-2.5-flash-lite",
       "api_key": "AIzaSy...your_actual_key..."
   }
   ```
4. **Example configuration for OpenAI:**
   ```json
   {
       "provider": "openai",
       "model_name": "gpt-4o-mini",
       "api_key": "sk-proj-...your_actual_key..."
   }
   ```

---

### 3. Alternative: Environment Variables

You can also set environment variables `GEMINI_API_KEY` or `OPENAI_API_KEY`. ResuAI will automatically detect them if `api_key` in `ai_config.json` is not specified.

---

### Troubleshooting

* **404 Model Not Found:** Check if the model name in `ai_config.json` is still active or supported by the provider.
* **Quota Exceeded / 429:** Switch to a free-tier compatible model like `gemini-2.5-flash-lite` or `gemini-3.5-flash`.
* **API Key Status:** Check the status of your AI configuration anytime in the application UI settings modal.