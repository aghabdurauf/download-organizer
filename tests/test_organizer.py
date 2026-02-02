"""
Unit tests for Download Organizer
"""

import unittest
import sys
from pathlib import Path
import tempfile
import shutil

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from config_manager import ConfigManager
from organizer import DownloadOrganizer


class TestConfigManager(unittest.TestCase):
    """Test configuration management"""

    def setUp(self):
        """Set up test configuration"""
        self.test_dir = Path(tempfile.mkdtemp())
        self.config_file = self.test_dir / "test_settings.json"

        # Create test config
        test_config = """{
            "download_path": "C:\\\\Users\\\\admin\\\\Downloads",
            "file_mappings": {
                "Images": [".png", ".jpg"],
                "Documents": [".pdf", ".docx"]
            },
            "logging": {
                "level": "INFO",
                "retention_days": 30
            },
            "safety": {
                "skip_extensions": [".exe"],
                "handle_duplicates": true,
                "dry_run": false
            }
        }"""

        self.config_file.write_text(test_config)

    def tearDown(self):
        """Clean up test files"""
        shutil.rmtree(self.test_dir)

    def test_load_config(self):
        """Test loading configuration"""
        config = ConfigManager(self.config_file)
        loaded = config.load_config()

        self.assertIsNotNone(loaded)
        self.assertIn('download_path', loaded)
        self.assertIn('file_mappings', loaded)

    def test_get_config_value(self):
        """Test getting configuration values"""
        config = ConfigManager(self.config_file)
        config.load_config()

        # Test simple key
        path = config.get('download_path')
        self.assertIsNotNone(path)

        # Test nested key
        level = config.get('logging.level')
        self.assertEqual(level, 'INFO')

        # Test default value
        missing = config.get('nonexistent', 'default')
        self.assertEqual(missing, 'default')

    def test_file_mappings(self):
        """Test file mappings"""
        config = ConfigManager(self.config_file)
        config.load_config()

        mappings = config.get_file_mappings()
        self.assertIn('Images', mappings)
        self.assertIn('.png', mappings['Images'])

    def test_safety_settings(self):
        """Test safety settings"""
        config = ConfigManager(self.config_file)
        config.load_config()

        self.assertFalse(config.is_dry_run())
        self.assertTrue(config.should_handle_duplicates())
        self.assertIn('.exe', config.get_skip_extensions())


class TestDownloadOrganizer(unittest.TestCase):
    """Test download organizer"""

    def setUp(self):
        """Set up test environment"""
        # Create temporary directories
        self.test_dir = Path(tempfile.mkdtemp())
        self.download_dir = self.test_dir / "downloads"
        self.download_dir.mkdir()

        # Create test files
        (self.download_dir / "test.png").touch()
        (self.download_dir / "document.pdf").touch()
        (self.download_dir / "system.exe").touch()

        # Create test config
        self.config_file = self.test_dir / "test_settings.json"
        test_config = f"""{{
            "download_path": "{str(self.download_dir).replace(chr(92), chr(92)*2)}",
            "file_mappings": {{
                "Images": [".png", ".jpg"],
                "Documents": [".pdf"]
            }},
            "safety": {{
                "skip_extensions": [".exe"],
                "handle_duplicates": true,
                "dry_run": true
            }},
            "logging": {{
                "level": "INFO"
            }}
        }}"""
        self.config_file.write_text(test_config)

        # Create config manager
        self.config = ConfigManager(self.config_file)
        self.config.load_config()

    def tearDown(self):
        """Clean up test files"""
        shutil.rmtree(self.test_dir)

    def test_get_files_to_process(self):
        """Test file discovery"""
        organizer = DownloadOrganizer(self.config)
        files = organizer._get_files_to_process()

        self.assertEqual(len(files), 3)
        self.assertTrue(any(f.name == 'test.png' for f in files))

    def test_should_skip_system_files(self):
        """Test skipping system files"""
        organizer = DownloadOrganizer(self.config)

        exe_file = self.download_dir / "system.exe"
        should_skip = organizer._should_skip_file(exe_file, '.exe')

        self.assertTrue(should_skip)
        self.assertEqual(organizer.files_skipped, 1)

    def test_get_destination_folder(self):
        """Test destination folder determination"""
        organizer = DownloadOrganizer(self.config)

        # Test known extensions
        self.assertEqual(organizer._get_destination_folder('.png'), 'Images')
        self.assertEqual(organizer._get_destination_folder('.pdf'), 'Documents')

        # Test unknown extension
        self.assertIsNone(organizer._get_destination_folder('.xyz'))

    def test_organize_dry_run(self):
        """Test organization in dry-run mode"""
        organizer = DownloadOrganizer(self.config)
        stats = organizer.organize(trigger_type="Test")

        # In dry run, no files should actually move
        self.assertTrue((self.download_dir / "test.png").exists())
        self.assertTrue((self.download_dir / "document.pdf").exists())

        # But stats should still be tracked
        self.assertGreater(stats['files_moved'] + stats['files_skipped'], 0)


def run_tests():
    """Run all tests"""
    unittest.main(argv=[''], exit=False, verbosity=2)


if __name__ == '__main__':
    run_tests()
