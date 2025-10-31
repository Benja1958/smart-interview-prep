from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from app.schemas import DetectedInterview
from typing import List
import re
from datetime import datetime
import base64

class GmailService:
    def __init__(self, tokens: dict):
        """Initialize Gmail service with user tokens"""
        self.credentials = Credentials(
            token=tokens["access_token"],
            refresh_token=tokens["refresh_token"],
            token_uri="https://oauth2.googleapis.com/token",
            client_id=None,  # Will be set by the credentials
            client_secret=None
        )
        self.service = build('gmail', 'v1', credentials=self.credentials)
    
    async def scan_for_interviews(self) -> List[DetectedInterview]:
        """Scan Gmail for interview-related emails"""
        detected_interviews = []
        
        try:
            # Search for interview-related emails
            query = self._build_search_query()
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=50
            ).execute()
            
            messages = results.get('messages', [])
            
            for message in messages:
                msg = self.service.users().messages().get(
                    userId='me',
                    id=message['id']
                ).execute()
                
                interview = self._parse_email_for_interview(msg)
                if interview:
                    detected_interviews.append(interview)
        
        except Exception as e:
            print(f"Error scanning Gmail: {e}")
        
        return detected_interviews
    
    def _build_search_query(self) -> str:
        """Build Gmail search query for interview emails"""
        interview_keywords = [
            "interview",
            "technical interview",
            "behavioral interview",
            "phone screen",
            "recruiter call",
            "assessment",
            "coding challenge",
            "onsite",
            "virtual interview"
        ]
        
        recruiter_domains = [
            "@lever.co",
            "@greenhouse.io",
            "@ashbyhq.com",
            "@workday.com",
            "@bamboohr.com"
        ]
        
        # Build OR query for keywords
        keyword_query = " OR ".join([f'"{keyword}"' for keyword in interview_keywords])
        
        # Build OR query for domains
        domain_query = " OR ".join([f"from:{domain}" for domain in recruiter_domains])
        
        # Combine with recent date filter
        return f"({keyword_query}) OR ({domain_query}) newer_than:30d"
    
    def _parse_email_for_interview(self, message) -> DetectedInterview:
        """Parse email message for interview information"""
        headers = message['payload'].get('headers', [])
        
        # Extract basic info
        subject = self._get_header(headers, 'Subject', '')
        sender = self._get_header(headers, 'From', '')
        date_str = self._get_header(headers, 'Date', '')
        
        # Get email body
        body = self._extract_email_body(message['payload'])
        
        # Check if this looks like an interview email
        if not self._is_interview_email(subject, sender, body):
            return None
        
        # Extract interview details
        company = self._extract_company(sender, subject, body)
        role = self._extract_role(subject, body)
        interview_type = self._classify_interview_type(subject, body)
        interview_datetime = self._extract_datetime(subject, body, date_str)
        location = self._extract_location(body)
        
        if not company or not interview_datetime:
            return None
        
        return DetectedInterview(
            company=company,
            role=role or "Software Engineer",
            interview_type=interview_type,
            interview_date_time=interview_datetime,
            location=location,
            source="gmail",
            confidence=self._calculate_confidence(subject, sender, body)
        )
    
    def _get_header(self, headers, name, default=''):
        """Get header value by name"""
        for header in headers:
            if header['name'].lower() == name.lower():
                return header['value']
        return default
    
    def _extract_email_body(self, payload):
        """Extract email body text"""
        body = ""
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body']['data']
                    body += base64.urlsafe_b64decode(data).decode('utf-8')
                elif part['mimeType'] == 'text/html':
                    # For HTML emails, we'd need to strip HTML tags
                    data = part['body']['data']
                    body += base64.urlsafe_b64decode(data).decode('utf-8')
        else:
            if payload['mimeType'] == 'text/plain':
                data = payload['body']['data']
                body = base64.urlsafe_b64decode(data).decode('utf-8')
        
        return body
    
    def _is_interview_email(self, subject, sender, body):
        """Check if email is interview-related"""
        interview_indicators = [
            'interview', 'technical', 'behavioral', 'phone screen',
            'recruiter', 'assessment', 'coding challenge', 'onsite',
            'virtual interview', 'zoom', 'teams', 'meet'
        ]
        
        text_to_check = f"{subject} {body}".lower()
        return any(indicator in text_to_check for indicator in interview_indicators)
    
    def _extract_company(self, sender, subject, body):
        """Extract company name from email"""
        # Try to extract from sender domain
        if '@' in sender:
            domain = sender.split('@')[1]
            # Remove common email providers
            if domain not in ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com']:
                return domain.split('.')[0].title()
        
        # Try to extract from subject or body
        company_patterns = [
            r'at\s+([A-Z][a-z]+)',
            r'with\s+([A-Z][a-z]+)',
            r'([A-Z][a-z]+)\s+interview'
        ]
        
        for pattern in company_patterns:
            match = re.search(pattern, f"{subject} {body}")
            if match:
                return match.group(1)
        
        return "Unknown Company"
    
    def _extract_role(self, subject, body):
        """Extract job role from email"""
        role_patterns = [
            r'([A-Z][a-z]+\s+Engineer)',
            r'([A-Z][a-z]+\s+Developer)',
            r'([A-Z][a-z]+\s+Intern)',
            r'(Software\s+Engineer)',
            r'(Backend\s+Engineer)',
            r'(Frontend\s+Engineer)'
        ]
        
        text_to_check = f"{subject} {body}"
        for pattern in role_patterns:
            match = re.search(pattern, text_to_check)
            if match:
                return match.group(1)
        
        return None
    
    def _classify_interview_type(self, subject, body):
        """Classify the type of interview"""
        text_to_check = f"{subject} {body}".lower()
        
        if 'technical' in text_to_check or 'coding' in text_to_check:
            return 'technical'
        elif 'behavioral' in text_to_check or 'culture' in text_to_check:
            return 'behavioral'
        elif 'system design' in text_to_check or 'architecture' in text_to_check:
            return 'system_design'
        elif 'recruiter' in text_to_check or 'phone screen' in text_to_check:
            return 'recruiter_screen'
        else:
            return 'general'
    
    def _extract_datetime(self, subject, body, date_str):
        """Extract interview date and time"""
        # This is a simplified implementation
        # In a real app, you'd use a more sophisticated date parser
        import dateutil.parser
        
        try:
            # Try to parse the email date first
            return dateutil.parser.parse(date_str)
        except:
            # Look for date patterns in subject/body
            date_patterns = [
                r'(\d{1,2}/\d{1,2}/\d{4})',
                r'(\d{4}-\d{2}-\d{2})',
                r'(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)'
            ]
            
            for pattern in date_patterns:
                match = re.search(pattern, f"{subject} {body}")
                if match:
                    try:
                        return dateutil.parser.parse(match.group(1))
                    except:
                        continue
            
            # Default to tomorrow if no date found
            from datetime import datetime, timedelta
            return datetime.now() + timedelta(days=1)
    
    def _extract_location(self, body):
        """Extract meeting location/link"""
        # Look for meeting links
        link_patterns = [
            r'(https://meet\.google\.com/[a-z0-9-]+)',
            r'(https://zoom\.us/j/[0-9]+)',
            r'(https://teams\.microsoft\.com/[a-z0-9-]+)'
        ]
        
        for pattern in link_patterns:
            match = re.search(pattern, body)
            if match:
                return match.group(1)
        
        return None
    
    def _calculate_confidence(self, subject, sender, body):
        """Calculate confidence score for interview detection"""
        score = 0.0
        
        # Check subject for interview keywords
        interview_keywords = ['interview', 'technical', 'behavioral', 'phone screen']
        for keyword in interview_keywords:
            if keyword in subject.lower():
                score += 0.3
        
        # Check sender domain
        recruiter_domains = ['lever.co', 'greenhouse.io', 'ashbyhq.com']
        if any(domain in sender for domain in recruiter_domains):
            score += 0.4
        
        # Check body for interview indicators
        body_indicators = ['interview', 'technical', 'behavioral', 'assessment']
        for indicator in body_indicators:
            if indicator in body.lower():
                score += 0.1
        
        return min(score, 1.0)
