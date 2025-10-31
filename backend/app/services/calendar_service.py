from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from app.schemas import DetectedInterview
from typing import List
import re
from datetime import datetime, timedelta

class CalendarService:
    def __init__(self, tokens: dict):
        """Initialize Calendar service with user tokens"""
        self.credentials = Credentials(
            token=tokens["access_token"],
            refresh_token=tokens["refresh_token"],
            token_uri="https://oauth2.googleapis.com/token",
            client_id=None,
            client_secret=None
        )
        self.service = build('calendar', 'v3', credentials=self.credentials)
    
    async def scan_for_interviews(self) -> List[DetectedInterview]:
        """Scan Google Calendar for interview events"""
        detected_interviews = []
        
        try:
            # Get events from the next 30 days
            now = datetime.utcnow()
            time_min = now.isoformat() + 'Z'
            time_max = (now + timedelta(days=30)).isoformat() + 'Z'
            
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            for event in events:
                interview = self._parse_event_for_interview(event)
                if interview:
                    detected_interviews.append(interview)
        
        except Exception as e:
            print(f"Error scanning Calendar: {e}")
        
        return detected_interviews
    
    def _parse_event_for_interview(self, event) -> DetectedInterview:
        """Parse calendar event for interview information"""
        summary = event.get('summary', '')
        description = event.get('description', '')
        location = event.get('location', '')
        
        # Check if this looks like an interview event
        if not self._is_interview_event(summary, description):
            return None
        
        # Extract interview details
        company = self._extract_company_from_event(summary, description)
        role = self._extract_role_from_event(summary, description)
        interview_type = self._classify_interview_type(summary, description)
        
        # Get event time
        start_time = event.get('start', {}).get('dateTime')
        if not start_time:
            start_time = event.get('start', {}).get('date')
        
        if start_time:
            interview_datetime = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
        else:
            interview_datetime = datetime.now() + timedelta(days=1)
        
        return DetectedInterview(
            company=company,
            role=role or "Software Engineer",
            interview_type=interview_type,
            interview_date_time=interview_datetime,
            location=location,
            source="calendar",
            confidence=self._calculate_confidence(summary, description)
        )
    
    def _is_interview_event(self, summary, description):
        """Check if event is interview-related"""
        interview_indicators = [
            'interview', 'technical', 'behavioral', 'phone screen',
            'recruiter', 'assessment', 'coding challenge', 'onsite',
            'virtual interview', 'zoom', 'teams', 'meet'
        ]
        
        text_to_check = f"{summary} {description}".lower()
        return any(indicator in text_to_check for indicator in interview_indicators)
    
    def _extract_company_from_event(self, summary, description):
        """Extract company name from event"""
        # Try to extract from summary first
        company_patterns = [
            r'([A-Z][a-z]+)\s+Interview',
            r'Interview\s+with\s+([A-Z][a-z]+)',
            r'([A-Z][a-z]+)\s+Technical',
            r'([A-Z][a-z]+)\s+Behavioral'
        ]
        
        for pattern in company_patterns:
            match = re.search(pattern, summary)
            if match:
                return match.group(1)
        
        # Try description
        for pattern in company_patterns:
            match = re.search(pattern, description)
            if match:
                return match.group(1)
        
        return "Unknown Company"
    
    def _extract_role_from_event(self, summary, description):
        """Extract job role from event"""
        role_patterns = [
            r'([A-Z][a-z]+\s+Engineer)',
            r'([A-Z][a-z]+\s+Developer)',
            r'([A-Z][a-z]+\s+Intern)',
            r'(Software\s+Engineer)',
            r'(Backend\s+Engineer)',
            r'(Frontend\s+Engineer)'
        ]
        
        text_to_check = f"{summary} {description}"
        for pattern in role_patterns:
            match = re.search(pattern, text_to_check)
            if match:
                return match.group(1)
        
        return None
    
    def _classify_interview_type(self, summary, description):
        """Classify the type of interview"""
        text_to_check = f"{summary} {description}".lower()
        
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
    
    def _calculate_confidence(self, summary, description):
        """Calculate confidence score for interview detection"""
        score = 0.0
        
        # Check summary for interview keywords
        interview_keywords = ['interview', 'technical', 'behavioral', 'phone screen']
        for keyword in interview_keywords:
            if keyword in summary.lower():
                score += 0.4
        
        # Check description for interview indicators
        description_indicators = ['interview', 'technical', 'behavioral', 'assessment']
        for indicator in description_indicators:
            if indicator in description.lower():
                score += 0.2
        
        return min(score, 1.0)
    
    async def suggest_prep_blocks(self, interview_date: datetime, interview_type: str) -> List[dict]:
        """Suggest prep blocks for an interview"""
        # Calculate suggested prep times
        prep_durations = {
            'recruiter_screen': 45,  # minutes
            'technical': 120,  # minutes
            'system_design': 120,  # minutes
            'behavioral': 60,  # minutes
            'general': 90  # minutes
        }
        
        duration_minutes = prep_durations.get(interview_type, 90)
        
        # Suggest prep blocks 1-7 days before interview
        suggestions = []
        for days_before in [1, 3, 5]:
            prep_date = interview_date - timedelta(days=days_before)
            
            # Suggest morning and afternoon slots
            morning_start = prep_date.replace(hour=9, minute=0, second=0, microsecond=0)
            afternoon_start = prep_date.replace(hour=14, minute=0, second=0, microsecond=0)
            
            for start_time in [morning_start, afternoon_start]:
                end_time = start_time + timedelta(minutes=duration_minutes)
                
                suggestions.append({
                    "start_time": start_time,
                    "end_time": end_time,
                    "duration_minutes": duration_minutes,
                    "days_before_interview": days_before
                })
        
        return suggestions
    
    async def create_prep_event(self, title: str, start_time: datetime, end_time: datetime, description: str) -> str:
        """Create a prep event in Google Calendar"""
        event = {
            'summary': title,
            'description': description,
            'start': {
                'dateTime': start_time.isoformat(),
                'timeZone': 'UTC',
            },
            'end': {
                'dateTime': end_time.isoformat(),
                'timeZone': 'UTC',
            },
            'reminders': {
                'useDefault': False,
                'overrides': [
                    {'method': 'email', 'minutes': 24 * 60},
                    {'method': 'popup', 'minutes': 10},
                ],
            },
        }
        
        try:
            created_event = self.service.events().insert(
                calendarId='primary',
                body=event
            ).execute()
            
            return created_event['id']
        
        except Exception as e:
            print(f"Error creating calendar event: {e}")
            return None
