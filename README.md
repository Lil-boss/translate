# Local Translator

Translate text from any language into English on your own machine. It uses a small
AI model, [Qwen3.5 0.8B](https://ollama.com/library/qwen3.5), running in
[Ollama](https://ollama.com), so your text isn't sent to a cloud translation service.

![The web page translating a Bengali sentence into English](screenshot.png)

- Web page and JSON API, built with FastAPI
- Simple checks that flag some bad translations, such as missing numbers or links
- A small evaluation script to measure translation quality

> **Accuracy:** the model is small and makes mistakes. It got 15 of 20 test sentences
> right, and the automatic checks caught none of the 5 wrong ones. Use it to get the gist,
> not for prices, bookings, or medical or legal text. See [Quality](#quality).

## Getting started

You need [Docker](https://docs.docker.com/get-docker/) with Compose, and
[Ollama](https://ollama.com/download) running on the same machine. The setup was built and
tested on Linux. It uses Docker host networking, which Docker Desktop on Mac and Windows
may need you to enable.

```bash
ollama pull qwen3.5:0.8b      # download the model (1.3 GB)
docker compose up -d --build  # run from the project folder
```

Open <http://localhost:8001>. To stop the app, run `docker compose down`.

### Run without Docker

With [uv](https://docs.astral.sh/uv/) installed:

```bash
uv run uvicorn main:app --port 8001 --reload
```

## API

| Route | Purpose |
|---|---|
| `GET /` | Web page |
| `POST /translate` | Translate text (1 to 4000 characters) into English |
| `GET /health` | Check that Ollama is reachable and the model is installed |
| `GET /docs` | Interactive API docs |

```bash
curl localhost:8001/translate \
  -H 'content-type: application/json' \
  -d '{"text": "Je ne mange pas de viande."}'
```

```json
{"translation": "I do not eat meat.", "passed_checks": true, "problems": []}
```

`passed_checks: true` means no rule failed. It does **not** mean the translation is correct.
When a check fails, `problems` says why.

| Status | Meaning |
|---|---|
| `422` | The text is blank, missing or too long |
| `503` | Ollama isn't reachable, or the model failed |

## How it works

```
browser or curl → FastAPI → Ollama (qwen3.5:0.8b) → rule checks → response
```

The rule checks flag a translation when:

- it is empty or cut off
- it is mostly in a non-Latin script
- a number, URL or email from the source is missing
- it is far too long or too short for the source

They can't tell whether the meaning is right.

## Quality

```bash
uv run test_main.py  # tests the rule checks, no model needed
uv run eval.py       # translates 20 sentences, needs the app running
```

The evaluation has 20 short sentences in 16 languages, so treat the score as a rough guide.
Mistakes it found include:

| Language | Correct | Model's answer |
|---|---|---|
| Bengali | The ticket price is 500 taka. | The ticket price is 500 rupees. |
| Turkish | My luggage is lost, can you help me? | My farm has been lost, can you help me? |
| Swahili | I need drinking water. | Payo na kumwanya. |

To test your own sentences, add them to `CASES` in `eval.py`. To try another model, pull it
with Ollama, change `MODEL` in `main.py`, and run the evaluation again.

## Project files

| File | Purpose |
|---|---|
| `main.py` | API, model prompt and rule checks |
| `index.html` | Web page |
| `test_main.py` | Tests for the rule checks |
| `eval.py` | Translation quality evaluation |
| `Dockerfile`, `compose.yaml` | Docker setup |
| `pyproject.toml`, `uv.lock` | Python dependencies |

## Security

The app has no login or rate limiting. It listens only on `127.0.0.1`, so other machines
can't reach it. Add both before exposing it to a network.
