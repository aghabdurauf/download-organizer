"""
Download Organizer - Main file organization logic
"""

import os
import shutil
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple
import sys

logger = logging.getLogger(__name__)


class DownloadOrganizer:
    """Organizes files in download folder by type"""

    def __init__(self, config_manager):
        """
        Initialize organizer with configuration

        Args:
            config_manager: ConfigManager instance
        """
        self.config = config_manager
        self.download_path = self.config.get_download_path()
        self.file_mappings = self.config.get_file_mappings()
        self.skip_extensions = self.config.get_skip_extensions()
        self.dry_run = self.config.is_dry_run()

        # Statistics
        self.files_moved = 0
        self.files_skipped = 0
        self.files_errors = 0
        self.folders_created = set()

    def organize(self, trigger_type: str = "Manual") -> Dict[str, int]:
        """
        Main organization method

        Args:
            trigger_type: How the agent was triggered (Startup, Scheduled, Manual)

        Returns:
            Dictionary with statistics
        """
        try:
            logger.info(f"Agent started (Trigger: {trigger_type})")
            logger.info(f"Configuration loaded from settings.json")

            if self.dry_run:
                logger.warning("DRY RUN MODE - No files will be moved")

            # Verify download path exists
            if not self.download_path.exists():
                logger.error(f"Download path does not exist: {self.download_path}")
                return self._get_stats()

            logger.info(f"Scanning: {self.download_path}")

            # Get all files in download folder
            files = self._get_files_to_process()
            logger.info(f"Found {len(files)} files to process")

            if len(files) == 0:
                logger.info("No files to organize")
                return self._get_stats()

            # Process each file
            for file_path in files:
                self._process_file(file_path)

            # Log summary
            self._log_summary()
            logger.info("Agent completed successfully")

            return self._get_stats()

        except Exception as e:
            logger.critical(f"Agent failed with exception: {e}", exc_info=True)
            return self._get_stats()

    def _get_files_to_process(self) -> List[Path]:
        """
        Get list of files to process from download folder

        Returns:
            List of Path objects for files to process
        """
        files = []

        try:
            for item in self.download_path.iterdir():
                # Skip directories
                if item.is_dir():
                    continue

                # Skip hidden files
                if item.name.startswith('.'):
                    continue

                files.append(item)

        except PermissionError as e:
            logger.error(f"Permission denied accessing download folder: {e}")

        return files

    def _process_file(self, file_path: Path):
        """
        Process a single file

        Args:
            file_path: Path to file to process
        """
        try:
            # Get file extension
            extension = file_path.suffix.lower()

            # Check if should skip
            if self._should_skip_file(file_path, extension):
                return

            # Determine destination folder
            dest_folder = self._get_destination_folder(extension)

            if dest_folder is None:
                logger.warning(f"No mapping found for {extension}, moving to Others/")
                dest_folder = "Others"

            # Create destination folder if needed
            dest_path = self.download_path / dest_folder
            if not dest_path.exists() and not self.dry_run:
                dest_path.mkdir(parents=True, exist_ok=True)
                self.folders_created.add(dest_folder)
                logger.info(f"Created folder: {dest_folder}")

            # Move file
            self._move_file(file_path, dest_path)

        except Exception as e:
            self.files_errors += 1
            logger.error(f"Failed to process {file_path.name}: {e}", exc_info=True)

    def _should_skip_file(self, file_path: Path, extension: str) -> bool:
        """
        Check if file should be skipped

        Args:
            file_path: Path to file
            extension: File extension

        Returns:
            True if file should be skipped
        """
        # Check if file is in skip list
        if extension in self.skip_extensions:
            self.files_skipped += 1
            logger.info(f"SKIPPED: {file_path.name} (system file type)")
            return True

        # Check if file is locked/in use
        if self._is_file_locked(file_path):
            self.files_skipped += 1
            logger.warning(f"SKIPPED: {file_path.name} (file in use)")
            return True

        return False

    def _is_file_locked(self, file_path: Path) -> bool:
        """
        Check if file is locked or in use

        Args:
            file_path: Path to file

        Returns:
            True if file is locked
        """
        try:
            # Try to open file in exclusive mode
            with open(file_path, 'a'):
                pass
            return False
        except (PermissionError, IOError):
            return True

    def _get_destination_folder(self, extension: str) -> str:
        """
        Get destination folder name for file extension

        Args:
            extension: File extension (e.g., '.pdf')

        Returns:
            Folder name or None if not found
        """
        for folder_name, extensions in self.file_mappings.items():
            if extension in extensions:
                return folder_name

        return None

    def _move_file(self, source: Path, dest_folder: Path):
        """
        Move file to destination folder

        Args:
            source: Source file path
            dest_folder: Destination folder path
        """
        try:
            dest_file = dest_folder / source.name

            # Handle duplicates
            if dest_file.exists():
                dest_file = self._handle_duplicate(dest_file)

            # Move file (or simulate in dry-run)
            if not self.dry_run:
                shutil.move(str(source), str(dest_file))

            self.files_moved += 1
            logger.info(f"MOVED: {source.name} -> {dest_folder.name}/{dest_file.name}")

        except Exception as e:
            self.files_errors += 1
            logger.error(f"Failed to move {source.name}: {e}")

    def _handle_duplicate(self, dest_file: Path) -> Path:
        """
        Handle duplicate file by adding timestamp

        Args:
            dest_file: Destination file path that already exists

        Returns:
            New destination path with timestamp
        """
        if not self.config.should_handle_duplicates():
            logger.warning(f"DUPLICATE: {dest_file.name} (overwriting)")
            return dest_file

        # Add timestamp to filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        stem = dest_file.stem
        suffix = dest_file.suffix
        new_name = f"{stem}_{timestamp}{suffix}"
        new_path = dest_file.parent / new_name

        logger.info(f"DUPLICATE: {dest_file.name} -> renamed to {new_name}")
        return new_path

    def _log_summary(self):
        """Log summary of operations"""
        logger.info(f"Summary: {self.files_moved} files moved, "
                   f"{self.files_skipped} skipped, "
                   f"{self.files_errors} errors")

        if len(self.folders_created) > 0:
            logger.info(f"Folders created: {', '.join(self.folders_created)}")

    def _get_stats(self) -> Dict[str, int]:
        """Get statistics dictionary"""
        return {
            'files_moved': self.files_moved,
            'files_skipped': self.files_skipped,
            'files_errors': self.files_errors,
            'folders_created': len(self.folders_created)
        }
