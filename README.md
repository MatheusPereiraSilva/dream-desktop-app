# DREAM Desktop Prototype

Desktop prototype inspired by DREAM (Dynamic Retention Episodic Architecture for Memory).

This project explores a practical memory layer around an LLM:
- episodic memories generated from conversations
- explicit user opt-in before saving memory
- topic-based memory retrieval
- adaptive retention through TTL growth on revisit
- a desktop chat UI for testing memory flows

## References

- DOI: https://doi.org/10.5281/zenodo.18224436
- Public overview: https://www.tabnews.com.br/MatheusDevMP/apresento-dream-uma-nova-arquitetura-para-memoria-em-sistemas-de-ia

## Status

This repository should be treated as a `v0.1` prototype, not a full production implementation of the DREAM paper.

What it already demonstrates:
- conversation-level memory opt-in
- memory review before persistence
- topic-based memory recall
- memory-aware orchestration around an LLM
- ARM-style TTL updates per episodic unit

What is intentionally still limited in this version:
- memories are session-only right now
- one conversation usually becomes one memory
- retrieval is still a baseline mix of topic matching and vector search
- there is no distributed or service-based memory layer yet

## Current Architecture

Main pieces:
- `app.py`: application entrypoint
- `core/orchestrator.py`: decides when to use memory and when to call the LLM
- `dream/episodic_unit.py`: atomic memory object
- `dream/episodic_store.py`: episodic memory storage
- `dream/arm.py`: adaptive retention mechanism
- `dream/summarizer.py`: builds memory candidates from user interactions
- `dream/vector_index.py`: semantic retrieval
- `ui/chat_view.py`: chat interface

## Requirements

- Python 3.11+ recommended
- Windows was the primary test environment for this prototype
- For real local inference, `Ollama` is the easiest path

Install Python dependencies:

```powershell
pip install -r requirements.txt
```

## Quick Start With Ollama

1. Install Ollama on your machine.
2. Pull a lightweight model:

```powershell
ollama pull qwen2.5:1.5b
```

3. Start the app:

```powershell
python main.py
```

The app is configured to use Ollama by default with:
- provider: `ollama`
- model: `qwen2.5:1.5b`
- base URL: `http://127.0.0.1:11434`

If you want to quickly test the UI without a real model, choose `mock` in the setup dialog.

## How To Test The Memory Flow

1. Start a conversation.
2. Turn on `Save as memory`.
3. Tell the app a clear fact, for example:

```text
eu gosto de bacon com batatas fritas
```

4. Create a new conversation. The app will ask you to review the memory before saving it.
5. In another conversation, call the saved topic or ask about the fact again.

Expected behavior:
- if you call the topic directly, the app can answer from memory
- if you ask a normal question, the app should use memory as context for the LLM

## Supported Providers

- `ollama`: recommended default for local testing
- `mock`: deterministic test provider
- `local`: direct Transformers-based local model loading
- `openai`
- `huggingface`

Notes:
- `ollama` does not require a paid API key
- `local` may require heavier dependencies and significantly more RAM

## Known Limitations

- Session-only memory: all memories disappear when the app closes.
- Session-only conversations: chat history is reset on restart.
- Retrieval quality is still evolving.
- Summarization is more grounded than before, but still prototype-level.
- There are no automated tests yet.

## Roadmap

High-priority next steps:
- persistent long-term memory across sessions
- multiple episodic memories from a single long conversation
- stronger hybrid retrieval and reranking
- better metadata extraction per episodic unit
- clearer visualization of saved memories in the UI

## Publication Note

This repository is best published as an early public prototype of DREAM, not as a complete implementation of the full architecture described in the paper.

That is a strength, not a weakness: the current codebase already demonstrates the core idea in a form that other people can run, inspect, and improve.

## License

MIT
