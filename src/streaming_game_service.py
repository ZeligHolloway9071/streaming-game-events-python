"""Typed game events with a streaming OpenAI-compatible model call."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Iterator

from openai import OpenAI


@dataclass(frozen=True)
class PlayerAssetRequest:
    player_id: str
    asset_name: str
    asset_kind: str
    prompt: str


@dataclass(frozen=True)
class GameEvent:
    player_id: str
    asset_name: str
    asset_kind: str
    queue_for_moderation: bool
    status: str


def build_game_event(request: PlayerAssetRequest) -> GameEvent:
    """Create the stable UI state before any model tokens are streamed."""
    needs_moderation = request.asset_kind == "player_asset"
    return GameEvent(
        player_id=request.player_id,
        asset_name=request.asset_name,
        asset_kind=request.asset_kind,
        queue_for_moderation=needs_moderation,
        status="queued" if needs_moderation else "live",
    )


def stream_asset_copy(request: PlayerAssetRequest) -> Iterator[str]:
    """Yield text deltas for the event; the caller can forward each one as SSE."""
    client = OpenAI(
        base_url="https://api.infrai.cc/v1",
        api_key=os.environ["INFRAI_API_KEY"],
    )
    stream = client.chat.completions.create(
        model="auto",
        messages=[
            {
                "role": "system",
                "content": "Write concise, family-friendly game asset copy.",
            },
            {"role": "user", "content": request.prompt},
        ],
        stream=True,
    )
    for chunk in stream:
        text = chunk.choices[0].delta.content
        if text:
            yield text


def main() -> None:
    request = PlayerAssetRequest(
        player_id="p-42",
        asset_name="Moonlit sword",
        asset_kind="player_asset",
        prompt="Describe a Moonlit sword in one vivid sentence.",
    )
    event = build_game_event(request)
    print(f"event={event.asset_name} status={event.status}")
    print("copy=", end="", flush=True)
    for delta in stream_asset_copy(request):
        print(delta, end="", flush=True)
    print()


if __name__ == "__main__":
    main()
