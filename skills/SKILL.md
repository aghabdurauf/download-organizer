# Download Organizer Skill

## Skill Information

**Name**: download-organizer
**Version**: 1.0.0
**Category**: File Management, Automation
**Platform**: Windows
**Author**: Abdul Rauf Agha

## Description

Automated download folder organization system with Windows Task Scheduler integration and comprehensive logging. Organizes files by type into categorized folders with safety features and duplicate handling.

## Features

- ✅ Automatic file organization by type
- ✅ Windows Task Scheduler integration (startup + daily)
- ✅ Comprehensive logging with daily rotation
- ✅ Safety features (locked file detection, duplicate handling)
- ✅ Configurable file mappings
- ✅ Dry-run mode for testing
- ✅ One-click installation

## Installation

```bash
# Navigate to project directory
cd "E:\Abdul Rauf\Claude\download_organizer"

# Install Python dependencies
pip install -r requirements.txt

# Install Windows Scheduled Tasks (run as administrator)
scripts\install_tasks.bat
```

## Usage

### Quick Start

```bash
# Run manually
python src/main.py --trigger Manual

# Run once and exit (default)
python src/main.py --once

# Run in continuous scheduler mode
python src/main.py --schedule
```

### Configuration

Edit `config/settings.json`:

```json
{
  "download_path": "C:\\Users\\admin\\Downloads",
  "schedule_time": "13:00",
  "file_mappings": {
    "Images": [".png", ".jpg", ".jpeg"],
    "Documents": [".pdf", ".doc", ".docx"]
  },
  "safety": {
    "dry_run": false
  }
}
```

### Verify Installation

```bash
# Check if tasks are installed
schtasks /query /tn "DownloadOrganizer*"

# Test task execution
schtasks /run /tn "DownloadOrganizerDaily"

# View logs
type logs\organizer_YYYYMMDD.log
```

## Components

### Python Modules

- **main.py**: Entry point, logging setup
- **organizer.py**: Core file organization logic
- **config_manager.py**: Configuration management
- **scheduler.py**: Fallback Python scheduler

### Scripts

- **install_tasks.bat**: One-click task installation
- **setup_scheduler.ps1**: PowerShell task creator
- **run_organizer.bat**: Manual execution

### Configuration

- **settings.json**: User configuration
- **requirements.txt**: Python dependencies

## Logging

**Location**: `logs/organizer_YYYYMMDD.log`

**Format**:
```
2025-02-03 13:00:01 [INFO] - Agent started (Trigger: Scheduled)
2025-02-03 13:00:03 [INFO] - MOVED: file.pdf → Documents/file.pdf
2025-02-03 13:00:05 [INFO] - Summary: 45 files moved, 2 skipped, 1 error
```

## Task Scheduler Integration

### Tasks Created

1. **DownloadOrganizerStartup**
   - Trigger: System startup (+2 minutes)
   - Purpose: Organize downloads after boot

2. **DownloadOrganizerDaily**
   - Trigger: Daily at 13:00 (1:00 PM)
   - Purpose: Daily organization

### Management Commands

```bash
# List tasks
schtasks /query /tn "DownloadOrganizer*"

# Run task immediately
schtasks /run /tn "DownloadOrganizerDaily"

# Delete tasks
schtasks /delete /tn "DownloadOrganizerStartup" /f
schtasks /delete /tn "DownloadOrganizerDaily" /f
```

## Safety Features

- ✅ Skips system files (.exe, .dll, .sys, .tmp)
- ✅ Detects and skips locked files
- ✅ Handles duplicates with timestamps
- ✅ Dry-run mode for testing
- ✅ Comprehensive error logging
- ✅ Automatic log rotation (30 days)

## Customization

### Add File Types

Edit `config/settings.json`:

```json
{
  "file_mappings": {
    "My Custom Folder": [".custom", ".ext"]
  }
}
```

### Change Schedule Time

Edit `config/settings.json`:

```json
{
  "schedule_time": "09:00"
}
```

Then reinstall tasks:
```bash
scripts\install_tasks.bat
```

## Testing

```bash
# Run unit tests
python tests/test_organizer.py

# Test with dry-run mode
# 1. Set "dry_run": true in settings.json
# 2. Run: python src/main.py
# 3. Check logs to see what would happen
```

## Troubleshooting

### Tasks Not Running

1. Verify installation: `schtasks /query /tn "DownloadOrganizer*"`
2. Check task history in Task Scheduler GUI
3. Review logs in `logs/` directory
4. Test manually: `schtasks /run /tn "DownloadOrganizerDaily"`

### Files Not Moving

1. Check dry-run mode is disabled
2. Look for SKIPPED messages in logs
3. Verify download path in configuration
4. Ensure file extensions include dot (e.g., ".pdf")

### Python Not Found

1. Install Python from https://python.org/
2. Check "Add Python to PATH" during installation
3. Restart command prompt/computer

## Requirements

- Python 3.7+
- Windows 10/11
- Administrator privileges (for task installation)
- Python packages: schedule, python-dateutil

## Documentation

- **Quick Start**: See README.md
- **Technical Docs**: See claude.md
- **Configuration**: See config/settings.json
- **Tests**: See tests/test_organizer.py

## Best Practices

1. Test with dry_run mode first
2. Backup important files before first run
3. Review logs regularly
4. Customize file mappings for your needs
5. Keep Python updated

## License

Created for personal use by Abdul Rauf Agha.

## Version History

**1.0.0** (2025-02-03)
- Initial release
- Core organization functionality
- Task Scheduler integration
- Comprehensive logging
- Safety features

---

**Skill Type**: File System Automation
**Language**: Python
**Platform**: Windows
**Complexity**: Intermediate

For detailed documentation, see `claude.md` in the project root.
