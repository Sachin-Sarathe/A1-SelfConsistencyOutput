# A1 - Self-Consistency Output

A small CLI tool that sends the same prompt to multiple LLM providers in parallel and prints each response side by side, so you can compare outputs for consistency.

## How it works

1. You pass a prompt as a command-line argument.
2. The prompt is sent concurrently to three providers using `concurrent.futures.ThreadPoolExecutor`.
3. A `tqdm` progress bar tracks how many providers have responded.
4. Once all calls finish (or fail), each provider's output is printed under its own heading.

## CLI-based

This is a CLI tool, not a UI app. Run it from the terminal:

```bash
uv run main.py "your prompt here"
```

## Providers / models used

| Provider  | Function             | Model              |
|-----------|-----------------------|--------------------|
| OpenAI    | `openai_response`     | `gpt-4o-mini`      |
| Google    | `google_response`     | `gemini-3.5-flash` |
| Anthropic | `claude_response`     | `claude-sonnet-5`  |

API keys are read from environment variables via `python-dotenv` (see `.env`), e.g. `ANTHROPIC_API_KEY`, plus whatever the OpenAI and Google SDKs expect by default.

## Self-consistency flow

"Self-consistency" here means querying multiple independent models with the identical prompt and comparing their answers, rather than relying on a single model's output. The flow is:

- All three provider calls are submitted to a thread pool at once (`ThreadPoolExecutor`), so they run concurrently instead of sequentially.
- Results are collected as they complete (`as_completed`), with per-provider error handling so one failing provider doesn't block the others.
- The final printed output shows all three responses together, letting you visually check where the models agree or disagree on the same prompt.
