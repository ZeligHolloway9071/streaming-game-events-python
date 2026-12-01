import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.streaming_game_service import PlayerAssetRequest, build_game_event


def test_player_asset_enters_moderation_while_live_event_stays_live() -> None:
    asset = PlayerAssetRequest("p-42", "Moonlit sword", "player_asset", "write copy")
    live = PlayerAssetRequest("p-42", "Arena opened", "live_event", "write copy")

    assert build_game_event(asset).queue_for_moderation is True
    assert build_game_event(asset).status == "queued"
    assert build_game_event(live).queue_for_moderation is False
    assert build_game_event(live).status == "live"
