"""
Configuration Manager - Handles loading and validating settings
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any

logger = logging.getLogger(__name__)


class ConfigManager:
    """Manages application configuration from settings.json"""

    def __init__(self, config_path: str = None):
        """
        Initialize configuration manager

        Args:
            config_path: Path to settings.json file
        """
        if config_path is None:
            # Default to config/settings.json relative to project root
            project_root = Path(__file__).parent.parent
            config_path = project_root / "config" / "settings.json"

        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}

    def load_config(self) -> Dict[str, Any]:
        """
        Load configuration from settings.json

        Returns:
            Dictionary containing configuration

        Raises:
            FileNotFoundError: If config file doesn't exist
            json.JSONDecodeError: If config file is invalid JSON
        """
        try:
            logger.info(f"Loading configuration from: {self.config_path}")

            if not self.config_path.exists():
                raise FileNotFoundError(f"Configuration file not found: {self.config_path}")

            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)

            # Validate required keys
            self._validate_config()

            logger.info("Configuration loaded successfully")
            return self.config

        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in configuration file: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            raise

    def _validate_config(self):
        """Validate that required configuration keys exist"""
        required_keys = ['download_path', 'file_mappings']

        for key in required_keys:
            if key not in self.config:
                raise ValueError(f"Required configuration key missing: {key}")

        # Validate download path exists
        download_path = Path(self.config['download_path'])
        if not download_path.exists():
            logger.warning(f"Download path does not exist: {download_path}")

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key

        Args:
            key: Configuration key (supports dot notation, e.g., 'logging.level')
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def get_download_path(self) -> Path:
        """Get download path as Path object"""
        return Path(self.config['download_path'])

    def get_file_mappings(self) -> Dict[str, list]:
        """Get file type mappings"""
        return self.config.get('file_mappings', {})

    def is_dry_run(self) -> bool:
        """Check if dry-run mode is enabled"""
        return self.get('safety.dry_run', False)

    def should_handle_duplicates(self) -> bool:
        """Check if duplicate handling is enabled"""
        return self.get('safety.handle_duplicates', True)

    def get_skip_extensions(self) -> list:
        """Get list of extensions to skip"""
        return self.get('safety.skip_extensions', [])
