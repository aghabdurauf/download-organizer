# Download Organizer

**Automated Download Folder Organization with Windows Task Scheduler Integration**

A Python-based automation agent that keeps your Downloads folder organized by automatically sorting files into categorized folders. Features comprehensive logging, Windows Task Scheduler integration, and intelligent duplicate handling.

---

## 🚀 Quick Start

### One-Click Installation (Recommended)

1. **Right-click** `scripts/install_tasks.bat`
2. Select **"Run as administrator"**
3. Follow the on-screen prompts
4. Done! Your downloads will now be organized automatically

### What Gets Installed

- ✅ **Startup Task**: Organizes downloads 2 minutes after Windows boots
- ✅ **Daily Task**: Organizes downloads every day at 1:00 PM
- ✅ **Logging**: All operations logged to `logs/` directory

---

## 📁 What It Does

The organizer automatically sorts files into folders by type:

| Folder | File Types |
|--------|------------|
| **Images** | .png, .jpg, .jpeg, .gif, .bmp, .svg, .webp |
| **PDF Documents** | .pdf |
| **Word Documents** | .doc, .docx |
| **PPT Documents** | .ppt, .pptx |
| **Excel Documents** | .xls, .xlsx, .csv |
| **Videos** | .mp4, .avi, .mkv, .mov, .wmv |
| **Audio** | .mp3, .wav, .flac, .aac, .ogg |
| **Archives** | .zip, .rar, .7z, .tar, .gz |
| **Code** | .py, .js, .html, .css, .java, .cpp |
| **Installers** | .msi, .exe, .dmg, .pkg |
| **Others** | Everything else |

---

## 🔧 Manual Installation

### Prerequisites

- **Python 3.7+** installed and in PATH
- **Windows 10/11**
- **Administrator privileges** (for Task Scheduler setup)

### Steps

1. **Install Python Dependencies**
   ```bash
   cd "E:\Abdul Rauf\Claude\download_organizer"
   pip install -r requirements.txt
   ```

2. **Configure Settings** (Optional)
   - Edit `config/settings.json` to customize:
     - Download folder path
     - File type mappings
     - Schedule time
     - Logging preferences

3. **Install Scheduled Tasks**
   ```bash
   # Right-click and "Run as administrator"
   scripts\install_tasks.bat
   ```

---

## 📊 Verification

### Check If Tasks Are Installed

```cmd
schtasks /query /tn "DownloadOrganizer*"
```

You should see:
- `DownloadOrganizerStartup`
- `DownloadOrganizerDaily`

### Test the Organizer Immediately

```cmd
schtasks /run /tn "DownloadOrganizerDaily"
```

### View Logs

Check `logs/organizer_YYYYMMDD.log` for detailed operation logs.

---

## 🎯 Usage

### Run Manually

Double-click `scripts/run_organizer.bat` or:

```cmd
python src/main.py --trigger Manual
```

### Run in Scheduler Mode (Continuous)

```cmd
python src/main.py --schedule
```

### Dry Run (Test Without Moving Files)

1. Edit `config/settings.json`
2. Set `"dry_run": true`
3. Run the organizer
4. Check logs to see what would happen

---

## ⚙️ Configuration

Edit `config/settings.json`:

```json
{
  "download_path": "C:\\Users\\admin\\Downloads",
  "schedule_time": "13:00",
  "file_mappings": {
    "Images": [".png", ".jpg", ".jpeg"],
    ...
  },
  "logging": {
    "level": "INFO",
    "retention_days": 30
  },
  "safety": {
    "skip_extensions": [".sys", ".dll", ".tmp"],
    "handle_duplicates": true,
    "dry_run": false
  }
}
```

---

## 🛠️ Troubleshooting

### Tasks Not Running

1. **Verify tasks are installed:**
   ```cmd
   schtasks /query /tn "DownloadOrganizer*"
   ```

2. **Check task history:**
   - Open **Task Scheduler** (search in Start Menu)
   - Navigate to **Task Scheduler Library**
   - Find `DownloadOrganizerDaily`
   - Click **History** tab

3. **Check logs:**
   ```
   logs/organizer_YYYYMMDD.log
   ```

### Files Not Being Moved

- Check if files are locked (in use by another program)
- Check `safety.skip_extensions` in settings
- Look for SKIPPED entries in logs
- Verify `dry_run` is set to `false`

### Python Not Found

- Ensure Python is installed from https://www.python.org/
- During installation, check **"Add Python to PATH"**
- Restart computer after installation

---

## 🗑️ Uninstall

### Remove Scheduled Tasks

```cmd
schtasks /delete /tn "DownloadOrganizerStartup" /f
schtasks /delete /tn "DownloadOrganizerDaily" /f
```

### Remove Project

Simply delete the project folder:
```
E:\Abdul Rauf\Claude\download_organizer\
```

---

## 📝 Logs

- **Location**: `logs/organizer_YYYYMMDD.log`
- **Retention**: 30 days (configurable)
- **Contents**: All operations, errors, and statistics

Example log entry:
```
2025-02-03 13:00:01 [INFO] - Agent started (Trigger: Scheduled)
2025-02-03 13:00:03 [INFO] - MOVED: vacation.jpg → Images/vacation.jpg
2025-02-03 13:00:05 [INFO] - Summary: 45 files moved, 2 skipped, 1 error
```

---

## 🔒 Safety Features

- ✅ **Skips system files** (.exe, .dll, .sys, .tmp)
- ✅ **Handles locked files** (files in use by other programs)
- ✅ **Duplicate protection** (adds timestamp to duplicates)
- ✅ **Dry-run mode** (test without moving files)
- ✅ **Comprehensive logging** (track all operations)
- ✅ **Error handling** (continues on errors, logs details)

---

## 💡 Tips

1. **Test First**: Enable `dry_run` mode to see what would happen
2. **Check Logs**: Always review logs after first run
3. **Customize Mappings**: Add your own file types in `settings.json`
4. **Backup Important Files**: Before first run, backup Downloads folder
5. **Review Skipped Files**: Check logs for files that were skipped

---

## 📚 Documentation

- **Full Documentation**: See `claude.md`
- **Configuration Guide**: See `config/settings.json`
- **Source Code**: See `src/` directory

---

## 🤝 Support

For issues or questions:
1. Check logs in `logs/` directory
2. Review `claude.md` for detailed documentation
3. Check **Troubleshooting** section above

---

## 📄 License

This project is created for personal use by Abdul Rauf Agha.

---

## 🎓 Built With

- Python 3.7+
- Windows Task Scheduler
- Schedule library
- Following Claude Code best practices

---

**Made with ❤️ by Abdul Rauf Agha**
