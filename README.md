# Ticket Monitor

Monitors the Salsateca NYE event page for ticket availability and sends Telegram notifications to your phone when tickets become available.

## Setup

### 1. Create a Telegram Bot

1. Open Telegram on your phone
2. Search for **@BotFather** and start a chat
3. Send `/newbot`
4. Follow the prompts to name your bot
5. Copy the **API token** (looks like `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2. Get Your Chat ID

1. Start a chat with your new bot and send any message (e.g., "hello")
2. Open this URL in your browser (replace `YOUR_TOKEN` with your actual token):
   ```
   https://api.telegram.org/botYOUR_TOKEN/getUpdates
   ```
3. Look for `"chat":{"id":123456789}` in the response - that number is your Chat ID

### 3. Install Dependencies

```bash
cd ~/projects/ticket-monitor
pip install requests
```

### 4. Configure the Script

Option A - Environment variables (recommended):
```bash
export TELEGRAM_BOT_TOKEN="your_token_here"
export TELEGRAM_CHAT_ID="your_chat_id_here"
```

Option B - Edit the script directly:
Open `monitor.py` and replace `YOUR_BOT_TOKEN_HERE` and `YOUR_CHAT_ID_HERE` with your values.

### 5. Run the Monitor

```bash
python monitor.py
```

## Running in the Background

### Option A: Using screen (recommended)

```bash
# Start a screen session
screen -S tickets

# Run the script
python monitor.py

# Detach: press Ctrl+A, then D

# Reattach later
screen -r tickets
```

### Option B: Using nohup

```bash
nohup python monitor.py > monitor.log 2>&1 &

# Check the log
tail -f monitor.log

# Find and stop the process
ps aux | grep monitor.py
kill <PID>
```

### Option C: Using a Launch Agent (auto-start on login)

Create `~/Library/LaunchAgents/com.ticketmonitor.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.ticketmonitor</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>/Users/glaquidara/projects/ticket-monitor/monitor.py</string>
    </array>
    <key>EnvironmentVariables</key>
    <dict>
        <key>TELEGRAM_BOT_TOKEN</key>
        <string>your_token_here</string>
        <key>TELEGRAM_CHAT_ID</key>
        <string>your_chat_id_here</string>
    </dict>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/Users/glaquidara/projects/ticket-monitor/monitor.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/glaquidara/projects/ticket-monitor/monitor.log</string>
</dict>
</plist>
```

Then load it:
```bash
launchctl load ~/Library/LaunchAgents/com.ticketmonitor.plist
```

## Configuration

Edit `monitor.py` to change:

| Variable | Default | Description |
|----------|---------|-------------|
| `URL` | Salsateca event page | The page to monitor |
| `CHECK_INTERVAL` | 300 (5 min) | Seconds between checks |

## How It Works

1. The script fetches the event page every 5 minutes
2. It counts how many times "Sold Out" appears on the page
3. If that count decreases (meaning a ticket type became available), it sends you a Telegram alert
4. You receive the notification on your iPhone and can immediately check the page
