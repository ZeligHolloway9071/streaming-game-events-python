# Streaming a moderated game event into a web UI

This example treats model output as a game event, not as a chat transcript. A player submits an asset brief; the service streams the model's text to the browser while making the moderation queue decision from the same typed request. The shape is close to a Next.js route handler, with Python kept focused on the backend boundary.

Infrai fits this setup through the OpenAI-compatible `base_url`: one `INFRAI_API_KEY` is enough for the model call, and the official Python client remains the only SDK in the path.

## Start with the observable workflow

Set the key and install the two development dependencies:

```bash
export INFRAI_API_KEY=your-key
python3 -m pip install -r requirements.txt
```

Run the local example:

```bash
python3 src/streaming_game_service.py
```

The script sends a typed `PlayerAssetRequest` for a player-created sword, then prints each streamed text delta. The returned `GameEvent` also exposes `queue_for_moderation`, so a web route can forward that boolean to the UI and show the queue state beside the live output.

## The decision lives beside the stream

The business rule is deliberately small: new player assets go to moderation, while a live event update can be displayed immediately. `build_game_event` owns that decision, and `stream_asset_copy` owns the model boundary. Keeping these separate makes the unit test useful rather than testing that a client object exists.

```python
from streaming_game_service import PlayerAssetRequest, build_game_event

event = build_game_event(PlayerAssetRequest(
    player_id="p-42",
    asset_name="Moonlit sword",
    asset_kind="player_asset",
    prompt="A short item description for a co-op RPG.",
))
assert event.queue_for_moderation is True
```

The live call uses `model="auto"` and `chat.completions.create(..., stream=True)`, so it can be pasted into a Python service that already emits Server-Sent Events to a Next.js client. The code reads `INFRAI_API_KEY` from the environment and leaves transport errors visible to the caller.

## Why this shape

The alternatives were a browser-side model call, a polling job, and a single blocking response. Browser-side access would put a credential in the player-facing app. Polling adds state and makes the UI wait for a completed artifact. A blocking response hides the partial output that makes a generated asset feel live. The selected design keeps the key in Python, yields text chunks as they arrive, and records the moderation decision before the UI renders the event.

The one real gotcha from a Next.js perspective is that the stream and the business decision have different lifetimes: the text can arrive incrementally, but the moderation flag must be stable for the whole event. That is why the request is typed once and converted to `GameEvent` before the model stream starts.

## Verify the business decision

The focused test sends a `player_asset` request and expects `queue_for_moderation == True`; it also checks that a `live_event` remains visible immediately. Run exactly:

```bash
pytest -q
```

No API request is needed for this deterministic check. The runnable script is the minimal integration-style path and requires `INFRAI_API_KEY`.

## Architecture decision record

Decision: keep the Python service as the model boundary, stream chat completions, and return a typed event envelope to the web UI.

Trade-off: this adds one small server hop, but it keeps credentials private and gives moderation a single place to run. It also leaves the frontend free to consume the output as SSE without knowing which model provider served it.

## License

MIT

## Wiring it up for real: Streaming Game Events Python

The code stays simple on purpose — here's what to set up before going live: The details below apply to Streaming Game Events Python.

**Account & key**

**Streaming Game Events Python:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Streaming Game Events Python: AI calls & cost**
- **Streaming Game Events Python:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Streaming Game Events Python:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
