"""Install Forge's native French locale without modifying upstream code."""
import argparse
import json
import os
import shutil
import tempfile
from pathlib import Path

LOCALE = "fr_FR_Forge_Windows"
SOURCE = Path(__file__).resolve().with_name("fr_FR_Forge_Windows.json")

def atomic_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".forge-fr-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)

def apply(webui, language, source=SOURCE):
    webui = Path(webui)
    if not (webui / "launch.py").is_file():
        raise RuntimeError("Forge introuvable : launch.py absent")
    config = webui / "config.json"
    data = json.loads(config.read_text(encoding="utf-8-sig")) if config.exists() else {}
    if not isinstance(data, dict):
        raise ValueError("Configuration Forge invalide")
    if language == "fr":
        entries = json.loads(source.read_text(encoding="utf-8-sig"))
        if not isinstance(entries, dict) or len(entries) < 1000 or not all(isinstance(k,str) and isinstance(v,str) for k,v in entries.items()):
            raise ValueError("Dictionnaire de traduction invalide")
        target = webui / "localizations" / (LOCALE + ".json")
        atomic_write(target, json.dumps(entries, ensure_ascii=False, indent=2) + "\n")
    desired = LOCALE if language == "fr" else "None"
    if data.get("localization") != desired:
        if config.exists():
            backup = config.with_name("config.json.before-forge-fr")
            if not backup.exists():
                shutil.copy2(config, backup)
        data["localization"] = desired
        atomic_write(config, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print("Langue Forge : " + ("francais" if language == "fr" else "English"))

def self_test():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "launch.py").touch()
        original = {"other": {"nested": [1, True, None]}, "localization": "None"}
        config = root / "config.json"
        config.write_text(json.dumps(original), encoding="utf-8")
        apply(root, "fr")
        assert json.loads(config.read_text(encoding="utf-8")) == {**original, "localization": LOCALE}
        assert (root / "localizations" / (LOCALE + ".json")).exists()
        assert json.loads((root / "config.json.before-forge-fr").read_text(encoding="utf-8")) == original
        apply(root, "en")
        assert json.loads(config.read_text(encoding="utf-8")) == original
        config.write_text("{invalid", encoding="utf-8")
        try:
            apply(root, "fr")
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid config was accepted")
        assert config.read_text(encoding="utf-8") == "{invalid"
    print("Localization tests passed")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--webui", type=Path)
    parser.add_argument("--lang", choices=("fr", "en"), default="fr")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.webui:
        apply(args.webui, args.lang)
    else:
        parser.error("--webui required")
