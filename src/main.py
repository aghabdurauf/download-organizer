"""
Main entry point for Download Organizer
"""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime
import argparse

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent))

from config_manager import ConfigManager
from organizer import DownloadOrganizer
from scheduler import OrganizerScheduler


def setup_logging(config_manager):
    """
    Setup logging configuration

    Args:
        config_manager: ConfigManager instance
    """
    # Get logging configuration
    log_level = config_manager.get('logging.level', 'INFO')
    console_output = config_manager.get('logging.console_output', True)
    retention_days = config_manager.get('logging.retention_days', 30)

    # Create logs directory
    project_root = Path(__file__).parent.parent
    log_dir = project_root / "logs"
    log_dir.mkdir(exist_ok=True)

    # Log file name with date
    log_file = log_dir / f"organizer_{datetime.now().strftime('%Y%m%d')}.log"

    # Configure logging
    log_format = '%(asctime)s [%(levelname)s] - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'

    # Create handlers
    handlers = []

    # File handler
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(logging.Formatter(log_format, date_format))
    handlers.append(file_handler)

    # Console handler
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(logging.Formatter(log_format, date_format))
        handlers.append(console_handler)

    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        handlers=handlers,
        format=log_format,
        datefmt=date_format
    )

    # Clean old logs
    _clean_old_logs(log_dir, retention_days)

    return logging.getLogger(__name__)


def _clean_old_logs(log_dir: Path, retention_days: int):
    """
    Remove log files older than retention period

    Args:
        log_dir: Directory containing log files
        retention_days: Number of days to keep logs
    """
    try:
        current_time = datetime.now().timestamp()
        retention_seconds = retention_days * 24 * 60 * 60

        for log_file in log_dir.glob("organizer_*.log"):
            file_age = current_time - log_file.stat().st_mtime

            if file_age > retention_seconds:
                log_file.unlink()
                print(f"Deleted old log file: {log_file.name}")

    except Exception as e:
        print(f"Error cleaning old logs: {e}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Download Organizer - Automated file organization')
    parser.add_argument('--trigger', type=str, default='Manual',
                       help='Trigger type: Startup, Scheduled, or Manual')
    parser.add_argument('--schedule', action='store_true',
                       help='Run in scheduler mode (continuous)')
    parser.add_argument('--once', action='store_true',
                       help='Run once and exit (default)')

    args = parser.parse_args()

    try:
        # Load configuration
        config_manager = ConfigManager()
        config_manager.load_config()

        # Setup logging
        logger = setup_logging(config_manager)
        logger.info("="*60)
        logger.info("Download Organizer v1.0.0")
        logger.info("="*60)

        # Create organizer
        organizer = DownloadOrganizer(config_manager)

        if args.schedule:
            # Run in scheduler mode
            schedule_time = config_manager.get('schedule_time', '13:00')
            scheduler = OrganizerScheduler(organizer, schedule_time)
            scheduler.start()
        else:
            # Run once
            organizer.organize(trigger_type=args.trigger)

    except KeyboardInterrupt:
        logger.info("Application stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Application failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
