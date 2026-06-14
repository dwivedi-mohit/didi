import os
from pathlib import Path
from typing import Any, Dict

import yaml
from dotenv import load_dotenv

load_dotenv()


class ConfigLoader:
    _instances: Dict[str, "ConfigLoader"] = {}

    def __init__(self, env: str = "dev") -> None:
        self.env = env
        self.config_dir = Path(__file__).resolve().parent.parent.parent / "config"
        self._config: Dict[str, Any] = {}
        self._load()

    @classmethod
    def get_instance(cls, env: str = "dev") -> "ConfigLoader":
        if env not in cls._instances:
            cls._instances[env] = cls(env)
        return cls._instances[env]

    def _load(self) -> None:
        base_path = self.config_dir / "default.yaml"
        if base_path.exists():
            with open(base_path) as f:
                self._config = yaml.safe_load(f) or {}

        env_path = self.config_dir / f"{self.env}.yaml"
        if env_path.exists():
            with open(env_path) as f:
                env_config = yaml.safe_load(f) or {}
            self._deep_merge(self._config, env_config)

        self._resolve_env_vars(self._config)

    def _deep_merge(self, base: Dict, override: Dict) -> None:
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value

    def _resolve_env_vars(self, config: Dict) -> None:
        for key, value in config.items():
            if isinstance(value, dict):
                self._resolve_env_vars(value)
            elif isinstance(value, str) and value.startswith("${") and value.endswith("}"):
                raw = value[2:-1]
                if ":-" in raw:
                    env_var, default = raw.split(":-", 1)
                    config[key] = os.getenv(env_var, default)
                else:
                    config[key] = os.getenv(raw, "")

    def get(self, key: str, default: Any = None) -> Any:
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default

    @property
    def raw_config(self) -> Dict:
        return self._config.copy()
