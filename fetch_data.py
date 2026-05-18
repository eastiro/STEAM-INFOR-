"""从 Steam API 拉取游戏库数据"""

import json
import time
import requests
import pandas as pd

API_KEY = "4D697B2DBA5E784BAB38341625AF38DD"
STEAM_ID = "76561199201163762"


def get_owned_games():
    """获取拥有的所有游戏列表"""
    url = "https://api.steampowered.com/IPlayerService/GetOwnedGames/v0001/"
    params = {
        "key": API_KEY,
        "steamid": STEAM_ID,
        "include_appinfo": True,
        "include_played_free_games": True,
        "format": "json",
    }
    resp = requests.get(url, params=params)
    data = resp.json()
    return data["response"].get("games", [])


def get_game_details(app_id):
    """获取单个游戏详情（分类、标签等）"""
    url = f"https://store.steampowered.com/api/appdetails"
    params = {"appids": app_id, "cc": "CN", "l": "schinese"}
    try:
        resp = requests.get(url, params=params, timeout=10)
        data = resp.json()
        if data.get(str(app_id), {}).get("success"):
            return data[str(app_id)]["data"]
    except Exception:
        pass
    return None


def main():
    print("正在获取游戏库...")
    games = get_owned_games()
    print(f"共获取到 {len(games)} 个游戏")

    rows = []
    for i, g in enumerate(games, 1):
        row = {
            "app_id": g["appid"],
            "name": g["name"],
            "playtime_total_minutes": g.get("playtime_forever", 0),
            "playtime_2weeks_minutes": g.get("playtime_2weeks", 0),
            "has_community_stats": g.get("has_community_visible_stats", False),
            "icon_url": g.get("img_icon_url", ""),
            "logo_url": g.get("img_logo_url", ""),
        }
        rows.append(row)
        print(f"  [{i}/{len(games)}] {g['name'].encode('utf-8', errors='replace').decode('utf-8')}")

    df = pd.DataFrame(rows)

    # 算一些衍生字段
    df["playtime_total_hours"] = (df["playtime_total_minutes"] / 60).round(1)
    df["playtime_2weeks_hours"] = (df["playtime_2weeks_minutes"] / 60).round(1)

    # 保存原始数据
    df.to_csv("raw_games.csv", index=False, encoding="utf-8-sig")
    df.to_json("raw_games.json", orient="records", force_ascii=False)
    print(f"\n数据已保存: raw_games.csv ({len(df)} 个游戏)")


if __name__ == "__main__":
    main()
