#!/usr/bin/env python3
"""
Slack Channel Member Scraper - Extracts member information from Slack channels

Usage:
    python slack_member_scraper.py --token <SLACK_TOKEN> --channel <CHANNEL_ID>
    python slack_member_scraper.py --token <SLACK_TOKEN> --channel-name <CHANNEL_NAME>

Environment Variable:
    You can also set SLACK_TOKEN environment variable instead of using --token

Example:
    python slack_member_scraper.py --token xoxb-xxx --channel C01234567
    python slack_member_scraper.py --token xoxp-xxx --channel-name general
    SLACK_TOKEN=xoxb-xxx python slack_member_scraper.py --channel C01234567

Required Token Scopes:
    Bot Token (xoxb-):
        - channels:read (public channels)
        - groups:read (private channels)
        - users:read (user info)
        - users:read.email (optional, for email addresses)

    User Token (xoxp-):
        - channels:read
        - groups:read
        - users:read
        - users:read.email (optional)
"""

import os
import sys
import json
import argparse
import csv
import time
from typing import Dict, List, Optional, Any
from datetime import datetime

try:
    from slack_sdk import WebClient
    from slack_sdk.errors import SlackApiError
except ImportError:
    print("Please install the Slack SDK: pip install slack-sdk")
    print("Or run: pip install -r requirements.txt")
    sys.exit(1)


class SlackMemberScraper:
    """Scraper for extracting member information from Slack channels."""

    def __init__(self, token: str):
        """
        Initialize the Slack scraper.

        Args:
            token: Slack Bot Token (xoxb-) or User Token (xoxp-)
        """
        self.client = WebClient(token=token)
        self.token_type = "bot" if token.startswith("xoxb-") else "user"
        self._validate_token()

    def _validate_token(self):
        """Validate the token by making a test API call."""
        try:
            response = self.client.auth_test()
            self.team_name = response.get("team", "Unknown")
            self.bot_user_id = response.get("user_id", "")
            print(f"Authenticated to workspace: {self.team_name}")
        except SlackApiError as e:
            print(f"Error: Invalid token or authentication failed: {e.response['error']}")
            sys.exit(1)

    def find_channel_by_name(self, channel_name: str) -> Optional[str]:
        """
        Find a channel ID by its name.

        Args:
            channel_name: The name of the channel (without #)

        Returns:
            Channel ID if found, None otherwise
        """
        channel_name = channel_name.lstrip("#").lower()

        try:
            # Search public channels
            cursor = None
            while True:
                response = self.client.conversations_list(
                    types="public_channel,private_channel",
                    limit=200,
                    cursor=cursor
                )

                for channel in response.get("channels", []):
                    if channel.get("name", "").lower() == channel_name:
                        return channel.get("id")

                cursor = response.get("response_metadata", {}).get("next_cursor")
                if not cursor:
                    break

                time.sleep(0.5)  # Rate limiting

        except SlackApiError as e:
            print(f"Error searching for channel: {e.response['error']}")

        return None

    def get_channel_info(self, channel_id: str) -> Dict:
        """
        Get information about a channel.

        Args:
            channel_id: The Slack channel ID

        Returns:
            Dictionary containing channel information
        """
        try:
            response = self.client.conversations_info(channel=channel_id)
            channel = response.get("channel", {})
            return {
                "id": channel.get("id", ""),
                "name": channel.get("name", ""),
                "is_private": channel.get("is_private", False),
                "is_archived": channel.get("is_archived", False),
                "topic": channel.get("topic", {}).get("value", ""),
                "purpose": channel.get("purpose", {}).get("value", ""),
                "num_members": channel.get("num_members", 0),
                "created": datetime.fromtimestamp(
                    channel.get("created", 0)
                ).isoformat() if channel.get("created") else "",
            }
        except SlackApiError as e:
            print(f"Error getting channel info: {e.response['error']}")
            return {"id": channel_id, "error": e.response['error']}

    def get_channel_members(self, channel_id: str) -> List[str]:
        """
        Get all member IDs from a channel.

        Args:
            channel_id: The Slack channel ID

        Returns:
            List of user IDs
        """
        members = []
        cursor = None

        try:
            while True:
                response = self.client.conversations_members(
                    channel=channel_id,
                    limit=200,
                    cursor=cursor
                )

                members.extend(response.get("members", []))

                cursor = response.get("response_metadata", {}).get("next_cursor")
                if not cursor:
                    break

                time.sleep(0.5)  # Rate limiting

        except SlackApiError as e:
            print(f"Error getting channel members: {e.response['error']}")
            if "not_in_channel" in e.response['error']:
                print("Hint: The bot/user needs to be a member of the channel to list members.")
            elif "channel_not_found" in e.response['error']:
                print("Hint: Check the channel ID or ensure you have access to this channel.")

        return members

    def get_user_info(self, user_id: str) -> Dict:
        """
        Get detailed information about a user.

        Args:
            user_id: The Slack user ID

        Returns:
            Dictionary containing user information
        """
        try:
            response = self.client.users_info(user=user_id)
            user = response.get("user", {})
            profile = user.get("profile", {})

            return {
                "id": user.get("id", ""),
                "username": user.get("name", ""),
                "real_name": profile.get("real_name", user.get("real_name", "")),
                "display_name": profile.get("display_name", ""),
                "email": profile.get("email", ""),
                "title": profile.get("title", ""),
                "phone": profile.get("phone", ""),
                "status_text": profile.get("status_text", ""),
                "status_emoji": profile.get("status_emoji", ""),
                "timezone": user.get("tz", ""),
                "timezone_label": user.get("tz_label", ""),
                "is_admin": user.get("is_admin", False),
                "is_owner": user.get("is_owner", False),
                "is_bot": user.get("is_bot", False),
                "is_app_user": user.get("is_app_user", False),
                "is_restricted": user.get("is_restricted", False),
                "is_ultra_restricted": user.get("is_ultra_restricted", False),
                "updated": datetime.fromtimestamp(
                    user.get("updated", 0)
                ).isoformat() if user.get("updated") else "",
                "avatar_url": profile.get("image_192", profile.get("image_72", "")),
            }
        except SlackApiError as e:
            return {
                "id": user_id,
                "error": e.response['error']
            }

    def scrape_channel_members(
        self,
        channel_id: str,
        include_bots: bool = False,
        progress_callback: Optional[callable] = None
    ) -> Dict:
        """
        Scrape all member information from a Slack channel.

        Args:
            channel_id: The Slack channel ID
            include_bots: Whether to include bot users
            progress_callback: Optional callback for progress updates

        Returns:
            Dictionary containing channel info and member details
        """
        result = {
            "scraped_at": datetime.now().isoformat(),
            "workspace": self.team_name,
            "channel": {},
            "members": [],
            "summary": {
                "total_members": 0,
                "humans": 0,
                "bots": 0,
                "admins": 0,
                "owners": 0,
            }
        }

        # Get channel info
        print(f"Fetching channel information...")
        result["channel"] = self.get_channel_info(channel_id)

        if "error" in result["channel"]:
            return result

        print(f"Channel: #{result['channel'].get('name', channel_id)}")

        # Get member IDs
        print(f"Fetching member list...")
        member_ids = self.get_channel_members(channel_id)

        if not member_ids:
            print("No members found or unable to access channel members.")
            return result

        print(f"Found {len(member_ids)} members. Fetching detailed information...")

        # Get detailed info for each member
        for i, user_id in enumerate(member_ids):
            user_info = self.get_user_info(user_id)

            # Skip bots if not requested
            if not include_bots and (user_info.get("is_bot") or user_info.get("is_app_user")):
                result["summary"]["bots"] += 1
                continue

            result["members"].append(user_info)

            # Update summary
            if user_info.get("is_bot") or user_info.get("is_app_user"):
                result["summary"]["bots"] += 1
            else:
                result["summary"]["humans"] += 1

            if user_info.get("is_admin"):
                result["summary"]["admins"] += 1
            if user_info.get("is_owner"):
                result["summary"]["owners"] += 1

            # Progress update
            if progress_callback:
                progress_callback(i + 1, len(member_ids))
            elif (i + 1) % 10 == 0 or i + 1 == len(member_ids):
                print(f"  Processed {i + 1}/{len(member_ids)} members...")

            # Rate limiting - Slack allows ~50 requests per minute for user info
            time.sleep(0.3)

        result["summary"]["total_members"] = len(member_ids)

        return result

    def format_output(self, data: Dict) -> str:
        """Format the scraped data for display."""
        lines = [
            "=" * 70,
            "SLACK CHANNEL MEMBER SCRAPER RESULTS",
            "=" * 70,
            "",
            f"Workspace: {data.get('workspace', 'N/A')}",
            f"Scraped at: {data.get('scraped_at', 'N/A')}",
            "",
            "--- Channel Information ---",
            f"  Channel ID: {data['channel'].get('id', 'N/A')}",
            f"  Channel Name: #{data['channel'].get('name', 'N/A')}",
            f"  Is Private: {data['channel'].get('is_private', 'N/A')}",
            f"  Topic: {data['channel'].get('topic', 'N/A') or 'None'}",
            f"  Purpose: {data['channel'].get('purpose', 'N/A') or 'None'}",
            f"  Created: {data['channel'].get('created', 'N/A')}",
            "",
            "--- Summary ---",
            f"  Total Members: {data['summary'].get('total_members', 0)}",
            f"  Humans: {data['summary'].get('humans', 0)}",
            f"  Bots: {data['summary'].get('bots', 0)}",
            f"  Admins: {data['summary'].get('admins', 0)}",
            f"  Owners: {data['summary'].get('owners', 0)}",
            "",
            "--- Members ---",
        ]

        for i, member in enumerate(data.get("members", []), 1):
            if "error" in member:
                lines.append(f"\n  {i}. User ID: {member['id']} (Error: {member['error']})")
                continue

            lines.extend([
                f"\n  {i}. {member.get('real_name', 'N/A')}",
                f"     Username: @{member.get('username', 'N/A')}",
                f"     Display Name: {member.get('display_name', 'N/A') or 'N/A'}",
                f"     Email: {member.get('email', 'N/A') or 'N/A'}",
                f"     Title: {member.get('title', 'N/A') or 'N/A'}",
                f"     Timezone: {member.get('timezone_label', 'N/A') or 'N/A'}",
                f"     Admin: {member.get('is_admin', False)}",
                f"     Bot: {member.get('is_bot', False)}",
            ])

        lines.extend(["", "=" * 70])
        return "\n".join(lines)

    def export_to_csv(self, data: Dict, filename: str = "slack_members.csv"):
        """Export member data to CSV file."""
        members = data.get("members", [])

        if not members:
            print("No members to export.")
            return

        # Define CSV fields
        fieldnames = [
            "id", "username", "real_name", "display_name", "email",
            "title", "phone", "timezone", "timezone_label",
            "status_text", "status_emoji", "is_admin", "is_owner",
            "is_bot", "is_app_user", "is_restricted", "is_ultra_restricted",
            "updated", "avatar_url"
        ]

        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            for member in members:
                writer.writerow(member)

        print(f"Data exported to {filename}")

    def export_to_json(self, data: Dict, filename: str = "slack_members.json"):
        """Export data to JSON file."""
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(data, jsonfile, indent=2, ensure_ascii=False)

        print(f"Data exported to {filename}")


def main():
    parser = argparse.ArgumentParser(
        description='Scrape member information from Slack channels',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --token xoxb-xxx --channel C01234567
  %(prog)s --token xoxp-xxx --channel-name general
  %(prog)s --channel C01234567 --csv --json  # Uses SLACK_TOKEN env var

Required Token Scopes:
  - channels:read (for public channels)
  - groups:read (for private channels)
  - users:read (for user information)
  - users:read.email (optional, for email addresses)
        """
    )

    parser.add_argument(
        '--token', '-t',
        default=os.environ.get('SLACK_TOKEN'),
        help='Slack Bot Token (xoxb-) or User Token (xoxp-). Can also use SLACK_TOKEN env var.'
    )
    parser.add_argument(
        '--channel', '-c',
        help='Slack channel ID (e.g., C01234567)'
    )
    parser.add_argument(
        '--channel-name', '-n',
        help='Slack channel name (e.g., general). Will search for the channel ID.'
    )
    parser.add_argument(
        '--include-bots',
        action='store_true',
        help='Include bot users in the output'
    )
    parser.add_argument(
        '--csv',
        action='store_true',
        help='Export results to CSV file'
    )
    parser.add_argument(
        '--json',
        action='store_true',
        help='Export results to JSON file'
    )
    parser.add_argument(
        '--output', '-o',
        default='slack_members',
        help='Output filename (without extension)'
    )
    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress detailed output, only show summary'
    )

    args = parser.parse_args()

    # Validate token
    if not args.token:
        print("Error: Slack token is required.")
        print("Provide via --token argument or SLACK_TOKEN environment variable.")
        print("\nTo get a token:")
        print("1. Go to https://api.slack.com/apps")
        print("2. Create a new app or select existing one")
        print("3. Add required OAuth scopes (channels:read, groups:read, users:read)")
        print("4. Install the app to your workspace")
        print("5. Copy the Bot Token (xoxb-) or User Token (xoxp-)")
        return 1

    # Validate channel
    if not args.channel and not args.channel_name:
        print("Error: Either --channel or --channel-name is required.")
        return 1

    # Initialize scraper
    scraper = SlackMemberScraper(args.token)

    # Find channel ID if name provided
    channel_id = args.channel
    if args.channel_name:
        print(f"Searching for channel: #{args.channel_name}")
        channel_id = scraper.find_channel_by_name(args.channel_name)
        if not channel_id:
            print(f"Error: Channel '#{args.channel_name}' not found.")
            print("Make sure the bot/user has access to this channel.")
            return 1
        print(f"Found channel ID: {channel_id}")

    # Scrape channel members
    data = scraper.scrape_channel_members(
        channel_id=channel_id,
        include_bots=args.include_bots
    )

    # Display results
    if not args.quiet:
        print(scraper.format_output(data))
    else:
        print(f"\nScraped {len(data.get('members', []))} members from #{data['channel'].get('name', channel_id)}")

    # Export if requested
    if args.csv:
        scraper.export_to_csv(data, f"{args.output}.csv")

    if args.json:
        scraper.export_to_json(data, f"{args.output}.json")

    # Default to JSON export if no format specified
    if not args.csv and not args.json:
        scraper.export_to_json(data, f"{args.output}.json")
        print(f"\nTip: Use --csv to export to CSV format")

    return 0


if __name__ == '__main__':
    sys.exit(main())
