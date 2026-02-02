"""
Scheduler - Fallback Python-based scheduling (if Task Scheduler fails)
"""

import schedule
import time
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class OrganizerScheduler:
    """Fallback Python-based scheduler for running organization tasks"""

    def __init__(self, organizer, schedule_time: str = "13:00"):
        """
        Initialize scheduler

        Args:
            organizer: DownloadOrganizer instance
            schedule_time: Time to run daily (HH:MM format)
        """
        self.organizer = organizer
        self.schedule_time = schedule_time
        self.is_running = False

    def run_task(self):
        """Run the organization task"""
        logger.info(f"Scheduled task triggered at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        try:
            self.organizer.organize(trigger_type="Scheduled")
        except Exception as e:
            logger.error(f"Scheduled task failed: {e}", exc_info=True)

    def start(self):
        """Start the scheduler (runs continuously)"""
        logger.info(f"Starting scheduler - will run daily at {self.schedule_time}")

        # Schedule the task
        schedule.every().day.at(self.schedule_time).do(self.run_task)

        self.is_running = True
        logger.info("Scheduler started successfully")

        # Run continuously
        try:
            while self.is_running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute

        except KeyboardInterrupt:
            logger.info("Scheduler stopped by user")
            self.stop()

    def stop(self):
        """Stop the scheduler"""
        self.is_running = False
        logger.info("Scheduler stopped")

    def run_once(self):
        """Run the task immediately (for testing)"""
        logger.info("Running task immediately (test mode)")
        self.run_task()
