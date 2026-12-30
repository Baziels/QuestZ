import os, re, winreg
from pathlib import Path

SETTINGS = Path(os.environ["LOCALAPPDATA"]) / "QuestZ" / "game.txt"


def valid(folder):
    return all((folder / f).is_file() for f in ("DBXV.exe", "data2.cpk"))


def detect():
    try:
        saved = Path(SETTINGS.read_text(encoding="utf8"))
        if valid(saved):
            return saved
    except OSError:
        pass
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            steam = Path(winreg.QueryValueEx(key, "SteamPath")[0])
        libs = (steam / "steamapps/libraryfolders.vdf").read_text(encoding="utf8")
        for base in [steam, *map(Path, re.findall(r'"path"\s+"([^"]+)"', libs))]:
            folder = base / "steamapps/common/DB Xenoverse"
            if valid(folder):
                return folder
    except OSError:
        pass
    return None
