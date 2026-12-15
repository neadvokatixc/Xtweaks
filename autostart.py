import os
import sys
import platform
from pathlib import Path

IS_WIN = platform.system() == "Windows"
APP_NAME = "XTweaksEssential"
BAT_NAME = f"{APP_NAME}.bat"


def _startup_dir():
    return Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Startup"


def _bat_path():
    return _startup_dir() / BAT_NAME


def _launch_command():
    if getattr(sys, "frozen", False):
        return f'start "" "{Path(sys.executable).resolve()}"'
    return f'start "" "{Path(sys.executable).resolve()}" "{(Path(__file__).resolve().parent / "app.py").resolve()}"'


def _working_dir():
    return str(Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent)


def is_enabled():
    return IS_WIN and _bat_path().exists()


def enable():
    if not IS_WIN:
        return False, "Только Windows"
    try:
        _startup_dir().mkdir(parents=True, exist_ok=True)
        _bat_path().write_text(
            f'@echo off\r\ncd /d "{_working_dir()}"\r\n{_launch_command()}\r\n',
            encoding="utf-8",
        )
        return True, f"Создан {_bat_path()}"
    except Exception as e:
        return False, str(e)


def disable():
    if not IS_WIN:
        return False, "Только Windows"
    try:
        p = _bat_path()
        if p.exists():
            p.unlink()
            return True, "Автозапуск отключён"
        return True, "Уже выключен"
    except Exception as e:
        return False, str(e)


def toggle():
    if is_enabled():
        ok, msg = disable()
        return False, ok, msg
    ok, msg = enable()
    return ok, ok, msg