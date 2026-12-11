from APIs.wynnapi import WynnAPI
import asyncio
import json
from pathlib import Path
import time

base_dir = Path(__file__).resolve().parent
db_dir = base_dir / "Wynncraft Online Database"
db_dir.mkdir(parents=True, exist_ok=True)


async def get_online_members(wynn):
    """Fetches API data as a JSON and stores it into a directory."""
    o_json = await wynn.online_players()
    
    try:
        await wynn.close()
    except Exception:
        print("I forgot to add this")
    if o_json is None:
        raise Exception("Wynncraft Data returned as None.")

    current_time = int(time.monotonic())  # It is immune to changes
    output_path = db_dir / f"{current_time}.json"

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(o_json, f, indent=4, ensure_ascii=False)

    cutoff_time = current_time - (8 * 86400) # 8 days (Tracker will only show a week)

    for file_path in db_dir.glob("*.json"):
        if file_path.is_file() and file_path.stat().st_mtime < cutoff_time:
            file_path.unlink()

async def main():
    """
    Runs every 5 minutes due to API key rate limits.
    """
    interval = 300
    while True:    
    start_time = time.monotonic()
        try:
            wynn = await WynnAPI.api()
            
            await get_online_members(wynn)
        except Exception as e:
            print("Error Collecting Data")
            print(e)
        finally:
            elapsed_time = start_time - time.monotonic()
            await asyncio.sleep(interval - elapsed_time)  # 5 minutes refresh rate


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Tracker manually stopped.")
    finally:
        print("Something Stopped the Online Tracker")
