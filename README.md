# Web Scrapers Collection

A collection of Python scrapers for extracting data from various platforms.

## Scrapers Included

- **ProductHunt Scraper** - Extract product information from ProductHunt
- **Slack Member Scraper** - Extract member information from Slack channels

## Installation

```bash
# Clone the repository
git clone https://github.com/yuktastv/Yuktaworking.git
cd Yuktaworking

# Install dependencies
pip install -r requirements.txt
```

## Slack Channel Member Scraper

A Python tool to extract member information from Slack channels using the official Slack API.

### Features

- Supports both Bot Tokens (`xoxb-`) and User Tokens (`xoxp-`)
- Find channels by ID or by name
- Extracts detailed user information:
  - Username, real name, display name
  - Email address
  - Job title
  - Phone number
  - Timezone
  - Admin/Owner status
  - Bot detection
  - Profile avatar URL
- Export to CSV and JSON formats
- Built-in rate limiting to comply with Slack API limits
- Option to include or exclude bot users

### Getting a Slack Token

1. Go to [Slack API Apps](https://api.slack.com/apps)
2. Click **Create New App** > **From scratch**
3. Name your app and select your workspace
4. Go to **OAuth & Permissions** in the sidebar
5. Under **Scopes**, add the following Bot Token Scopes:
   - `channels:read` - Access public channel info
   - `groups:read` - Access private channel info
   - `users:read` - Access user info
   - `users:read.email` - Access user email (optional)
6. Click **Install to Workspace** and authorize
7. Copy the **Bot User OAuth Token** (starts with `xoxb-`)

### Usage

```bash
# Basic usage with channel ID
python slack_member_scraper.py --token xoxb-YOUR-TOKEN --channel C01234567

# Find channel by name
python slack_member_scraper.py --token xoxb-YOUR-TOKEN --channel-name general

# Using environment variable for token
export SLACK_TOKEN=xoxb-YOUR-TOKEN
python slack_member_scraper.py --channel C01234567

# Export to CSV
python slack_member_scraper.py --token xoxb-YOUR-TOKEN --channel C01234567 --csv

# Export to both CSV and JSON
python slack_member_scraper.py --token xoxb-YOUR-TOKEN --channel C01234567 --csv --json

# Include bot users in output
python slack_member_scraper.py --token xoxb-YOUR-TOKEN --channel C01234567 --include-bots

# Custom output filename
python slack_member_scraper.py --token xoxb-YOUR-TOKEN --channel C01234567 --output my_team

# Quiet mode (summary only)
python slack_member_scraper.py --token xoxb-YOUR-TOKEN --channel C01234567 --quiet
```

### Command Line Options

| Option | Description |
|--------|-------------|
| `--token`, `-t` | Slack Bot or User Token (or use `SLACK_TOKEN` env var) |
| `--channel`, `-c` | Slack channel ID (e.g., `C01234567`) |
| `--channel-name`, `-n` | Slack channel name (e.g., `general`) |
| `--include-bots` | Include bot users in the output |
| `--csv` | Export results to CSV file |
| `--json` | Export results to JSON file |
| `--output`, `-o` | Output filename without extension (default: `slack_members`) |
| `--quiet`, `-q` | Suppress detailed output, show summary only |

### Output Example

```
======================================================================
SLACK CHANNEL MEMBER SCRAPER RESULTS
======================================================================

Workspace: My Company
Scraped at: 2024-01-15T10:30:00

--- Channel Information ---
  Channel ID: C01234567
  Channel Name: #engineering
  Is Private: False
  Topic: Engineering team discussions
  Purpose: For all engineering-related conversations

--- Summary ---
  Total Members: 25
  Humans: 23
  Bots: 2
  Admins: 3
  Owners: 1

--- Members ---

  1. John Doe
     Username: @johndoe
     Display Name: John
     Email: john.doe@company.com
     Title: Senior Engineer
     Timezone: America/New_York
     Admin: False
     Bot: False
  ...
```

### Troubleshooting

**"not_in_channel" error**
- The bot needs to be added to the channel. Invite the bot by typing `/invite @YourBotName` in the channel.

**"channel_not_found" error**
- Check the channel ID is correct
- Ensure the bot has access to the channel (for private channels, bot must be a member)

**"missing_scope" error**
- Add the required OAuth scopes in your Slack app settings and reinstall the app

**No email addresses in output**
- Add the `users:read.email` scope to your Slack app

## ProductHunt Scraper

Extract product information from ProductHunt listings.

### Usage

```bash
python producthunt_scraper.py
```

## Requirements

- Python 3.7+
- requests
- beautifulsoup4
- slack-sdk

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
