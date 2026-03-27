"""
Gmail Watcher Module

Monitors Gmail for new unread emails and creates action files in the Needs_Action folder.
Uses Gmail API for accessing emails.

Setup Instructions:
1. Go to Google Cloud Console: https://console.cloud.google.com/
2. Create a new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download credentials.json to the credentials/ folder
6. First run will open browser for authentication
"""

import os
import base64
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Handle both package import and direct script execution
try:
    from .base_watcher import BaseWatcher, create_markdown_content
except ImportError:
    from base_watcher import BaseWatcher, create_markdown_content

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']


class GmailWatcher(BaseWatcher):
    """
    Watches Gmail for new unread and important emails.
    Creates markdown action files for Qwen Code to process.
    """
    
    def __init__(self, vault_path: str, credentials_path: str = None, check_interval: int = 120):
        """
        Initialize Gmail Watcher.
        
        Args:
            vault_path: Path to Obsidian vault
            credentials_path: Path to Gmail credentials JSON (default: credentials/gmail_credentials.json)
            check_interval: Seconds between checks (default: 120)
        """
        super().__init__(vault_path, check_interval)
        
        # Set credentials path
        if credentials_path is None:
            credentials_path = Path(__file__).parent.parent / 'credentials' / 'gmail_credentials.json'
        self.credentials_path = Path(credentials_path)
        self.token_path = Path(__file__).parent.parent / 'credentials' / 'token.json'
        
        # Ensure credentials folder exists
        self.credentials_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Gmail service
        self.service = None
        self.label_id_map = {}
        
        # Keywords that indicate urgent emails
        self.urgent_keywords = ['urgent', 'asap', 'invoice', 'payment', 'emergency', 'deadline']
        
    def authenticate(self) -> Optional[Credentials]:
        """
        Authenticate with Gmail API.
        
        Returns:
            Credentials object or None if authentication fails
        """
        creds = None
        
        # Load token if exists
        if self.token_path.exists():
            creds = Credentials.from_authorized_user_file(self.token_path, SCOPES)
        
        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    self.logger.error(f'Token refresh failed: {e}')
                    creds = None
            
            if not creds:
                if not self.credentials_path.exists():
                    self.logger.error(
                        f'Credentials file not found: {self.credentials_path}\n'
                        'Please download credentials.json from Google Cloud Console and place it in credentials/ folder'
                    )
                    return None
                
                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                    
                    # Save token for future use
                    self.token_path.write_text(creds.to_json())
                    self.logger.info('Authentication successful, token saved')
                    
                except Exception as e:
                    self.logger.error(f'Authentication failed: {e}')
                    return None
        
        return creds
    
    def initialize_service(self) -> bool:
        """
        Initialize Gmail API service.
        
        Returns:
            True if successful, False otherwise
        """
        creds = self.authenticate()
        if not creds:
            return False
        
        try:
            self.service = build('gmail', 'v1', credentials=creds)
            
            # Build label map
            labels = self.service.users().labels().list(userId='me').execute()
            self.label_id_map = {label['id']: label['name'] for label in labels['labels']}
            
            self.logger.info('Gmail service initialized')
            return True
            
        except Exception as e:
            self.logger.error(f'Failed to initialize Gmail service: {e}')
            return False
    
    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check Gmail for new unread emails.
        
        Returns:
            List of email dictionaries to process
        """
        if not self.service:
            if not self.initialize_service():
                return []
        
        try:
            # Search for unread emails
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=10
            ).execute()
            
            messages = results.get('messages', [])
            new_emails = []
            
            for msg in messages:
                if msg['id'] not in self.processed_ids:
                    email_data = self._fetch_email_details(msg['id'])
                    if email_data:
                        new_emails.append(email_data)
                        self.processed_ids.add(msg['id'])
                        
                        # Limit processed IDs to prevent memory growth
                        if len(self.processed_ids) > 1000:
                            self.processed_ids = set(list(self.processed_ids)[-500:])
            
            return new_emails
            
        except HttpError as e:
            if e.resp.status == 401:
                self.logger.warning('Authentication expired, re-authenticating')
                self.service = None
            else:
                self.logger.error(f'Gmail API error: {e}')
            return []
        except Exception as e:
            self.logger.error(f'Error checking Gmail: {e}')
            return []
    
    def _fetch_email_details(self, message_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch full email details.
        
        Args:
            message_id: Gmail message ID
            
        Returns:
            Dictionary with email data or None
        """
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()
            
            # Extract headers
            headers = message['payload'].get('headers', [])
            email_data = {
                'id': message_id,
                'thread_id': message['threadId'],
                'from': '',
                'to': '',
                'subject': '',
                'date': '',
                'snippet': message.get('snippet', ''),
                'body': '',
                'attachments': [],
                'labels': [],
                'is_urgent': False
            }
            
            for header in headers:
                name = header['name'].lower()
                value = header['value']
                
                if name == 'from':
                    email_data['from'] = value
                elif name == 'to':
                    email_data['to'] = value
                elif name == 'subject':
                    email_data['subject'] = value
                    # Check for urgent keywords
                    if any(kw in value.lower() for kw in self.urgent_keywords):
                        email_data['is_urgent'] = True
                elif name == 'date':
                    email_data['date'] = value
            
            # Get labels
            label_ids = message.get('labelIds', [])
            email_data['labels'] = [self.label_id_map.get(lid, lid) for lid in label_ids]
            
            # Extract body
            email_data['body'] = self._extract_body(message['payload'])
            
            # Check for attachments
            email_data['attachments'] = self._check_attachments(message['payload'])
            
            return email_data
            
        except Exception as e:
            self.logger.error(f'Error fetching email {message_id}: {e}')
            return None
    
    def _extract_body(self, payload: Dict) -> str:
        """
        Extract email body from payload.
        
        Args:
            payload: Email payload dictionary
            
        Returns:
            Email body text
        """
        body = ''
        
        # Check for multipart
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                        break
        elif 'body' in payload:
            if 'data' in payload['body']:
                body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8')
        
        return body[:5000]  # Limit body length
    
    def _check_attachments(self, payload: Dict) -> List[Dict]:
        """
        Check for attachments in email.
        
        Args:
            payload: Email payload dictionary
            
        Returns:
            List of attachment info dictionaries
        """
        attachments = []
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['filename'] and part['body'].get('attachmentId'):
                    attachments.append({
                        'filename': part['filename'],
                        'mime_type': part['mimeType'],
                        'attachment_id': part['body']['attachmentId'],
                        'size': part['body'].get('size', 0)
                    })
        
        return attachments
    
    def create_action_file(self, item: Dict[str, Any]) -> Optional[Path]:
        """
        Create markdown action file for email.
        
        Args:
            item: Email data dictionary
            
        Returns:
            Path to created file or None
        """
        try:
            # Determine priority
            priority = 'high' if item['is_urgent'] else 'normal'
            if 'IMPORTANT' in item['labels']:
                priority = 'high'
            
            # Create frontmatter
            frontmatter = {
                'type': 'email',
                'from': item['from'],
                'subject': item['subject'],
                'received': datetime.now().isoformat(),
                'priority': priority,
                'status': 'pending',
                'gmail_id': item['id'],
                'thread_id': item['thread_id'],
                'is_urgent': item['is_urgent'],
                'has_attachments': len(item['attachments']) > 0
            }
            
            # Create body
            body = f"""## Email Content

**From:** {item['from']}  
**To:** {item['to']}  
**Subject:** {item['subject']}  
**Date:** {item['date']}  
**Priority:** {priority.upper()}

---

{item['body'][:2000] if item['body'] else '*No text content*'}

"""
            
            # Add attachment info
            if item['attachments']:
                body += "\n## Attachments\n\n"
                for att in item['attachments']:
                    body += f"- 📎 {att['filename']} ({att['size']} bytes)\n"
            
            # Add suggested actions
            body += "\n## Suggested Actions\n\n"
            body += "- [ ] Read and understand email\n"
            
            if item['is_urgent']:
                body += "- [ ] **URGENT**: Respond within 1 hour\n"
            else:
                body += "- [ ] Respond within 24 hours\n"
            
            if item['attachments']:
                body += "- [ ] Review attachments\n"
            
            body += "- [ ] Take necessary action\n"
            body += "- [ ] Mark as processed\n"
            
            # Generate filename
            filename = self.generate_filename('EMAIL', f"{item['id']}_{item['subject'][:30]}")
            filepath = self.needs_action / filename
            
            # Write file
            content = create_markdown_content(frontmatter, body)
            filepath.write_text(content, encoding='utf-8')
            
            self.logger.info(f"Created action file for email from {item['from']}")
            return filepath
            
        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            return None


def main():
    """Main entry point for running Gmail Watcher standalone."""
    import sys
    
    # Default vault path
    vault_path = Path(__file__).parent.parent
    
    # Allow override from command line
    if len(sys.argv) > 1:
        vault_path = Path(sys.argv[1])
    
    print(f"📧 Gmail Watcher starting...")
    print(f"Vault: {vault_path}")
    print(f"Press Ctrl+C to stop\n")
    
    watcher = GmailWatcher(str(vault_path), check_interval=120)
    
    try:
        watcher.run()
    except KeyboardInterrupt:
        print("\n👋 Gmail Watcher stopped")


if __name__ == '__main__':
    main()
