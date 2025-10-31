import openai
import os
from typing import Dict, Any
import json

class OpenAIService:
    def __init__(self):
        """Initialize OpenAI service"""
        openai.api_key = os.getenv("OPENAI_API_KEY")
        self.client = openai.OpenAI(api_key=openai.api_key)
    
    async def generate_prep_kit(self, company: str, role: str, interview_type: str) -> Dict[str, Any]:
        """Generate personalized prep materials for an interview"""
        
        if interview_type == "technical":
            return await self._generate_technical_prep(company, role)
        elif interview_type == "behavioral":
            return await self._generate_behavioral_prep(company, role)
        elif interview_type == "system_design":
            return await self._generate_system_design_prep(company, role)
        else:
            return await self._generate_general_prep(company, role)
    
    async def _generate_technical_prep(self, company: str, role: str) -> Dict[str, Any]:
        """Generate technical interview prep materials"""
        
        # Generate coding questions
        coding_prompt = f"""
        Generate 10 coding interview questions for a {role} position at {company}.
        Include questions of varying difficulty levels (easy, medium, hard).
        Focus on algorithms, data structures, and problem-solving.
        Format as JSON with the following structure:
        {{
            "questions": [
                {{
                    "id": 1,
                    "title": "Question title",
                    "difficulty": "easy/medium/hard",
                    "description": "Problem description",
                    "hints": ["hint1", "hint2"],
                    "solution_approach": "Step-by-step approach",
                    "time_complexity": "O(n)",
                    "space_complexity": "O(1)"
                }}
            ]
        }}
        """
        
        coding_response = await self._call_openai(coding_prompt)
        
        # Generate company brief
        company_prompt = f"""
        Provide a brief about {company} for interview preparation:
        - Company culture and values
        - Technical stack and technologies used
        - Recent news or developments
        - What they look for in {role} candidates
        Keep it concise and interview-focused.
        """
        
        company_brief = await self._call_openai(company_prompt)
        
        # Generate study plan
        study_plan_prompt = f"""
        Create a 3-day study plan for a {role} technical interview at {company}:
        - Day 1: Focus areas and practice problems
        - Day 2: Focus areas and practice problems  
        - Day 3: Focus areas and practice problems
        Include specific topics, practice problems, and time allocations.
        """
        
        study_plan = await self._call_openai(study_plan_prompt)
        
        return {
            "question_set": json.loads(coding_response) if coding_response else {},
            "company_brief": company_brief,
            "study_plan": study_plan
        }
    
    async def _generate_behavioral_prep(self, company: str, role: str) -> Dict[str, Any]:
        """Generate behavioral interview prep materials"""
        
        # Generate behavioral questions
        behavioral_prompt = f"""
        Generate 8 behavioral interview questions for a {role} position at {company}.
        Use the STAR method (Situation, Task, Action, Result) format.
        Include questions about leadership, teamwork, problem-solving, and company-specific values.
        Format as JSON:
        {{
            "questions": [
                {{
                    "id": 1,
                    "question": "Tell me about a time when...",
                    "category": "leadership/teamwork/problem-solving",
                    "star_guidance": "Focus on the specific situation, your role, actions taken, and measurable results",
                    "example_answer": "Brief example of how to structure the answer"
                }}
            ]
        }}
        """
        
        behavioral_response = await self._call_openai(behavioral_prompt)
        
        # Generate company brief
        company_prompt = f"""
        Provide a brief about {company}'s culture and values for behavioral interview preparation:
        - Core company values
        - Leadership principles
        - What they look for in candidates
        - Recent company culture initiatives
        Keep it focused on behavioral interview preparation.
        """
        
        company_brief = await self._call_openai(company_prompt)
        
        # Generate study plan
        study_plan_prompt = f"""
        Create a 2-day study plan for a behavioral interview at {company}:
        - Day 1: Prepare STAR stories for common behavioral questions
        - Day 2: Practice and refine your stories
        Include specific preparation activities and time allocations.
        """
        
        study_plan = await self._call_openai(study_plan_prompt)
        
        return {
            "question_set": json.loads(behavioral_response) if behavioral_response else {},
            "company_brief": company_brief,
            "study_plan": study_plan
        }
    
    async def _generate_system_design_prep(self, company: str, role: str) -> Dict[str, Any]:
        """Generate system design interview prep materials"""
        
        # Generate system design questions
        system_design_prompt = f"""
        Generate 5 system design interview questions for a {role} position at {company}.
        Include questions of varying complexity (basic, intermediate, advanced).
        Focus on scalable systems, databases, caching, and distributed systems.
        Format as JSON:
        {{
            "questions": [
                {{
                    "id": 1,
                    "title": "Design a URL shortener",
                    "difficulty": "basic/intermediate/advanced",
                    "description": "Problem description and requirements",
                    "key_components": ["component1", "component2"],
                    "scalability_considerations": ["consideration1", "consideration2"],
                    "follow_up_questions": ["question1", "question2"]
                }}
            ]
        }}
        """
        
        system_design_response = await self._call_openai(system_design_prompt)
        
        # Generate company brief
        company_prompt = f"""
        Provide a brief about {company}'s technical architecture and systems for system design interview preparation:
        - Company's technical stack and infrastructure
        - Scale and traffic patterns
        - Key technical challenges they face
        - Technologies and tools they use
        Keep it focused on system design interview preparation.
        """
        
        company_brief = await self._call_openai(company_prompt)
        
        # Generate study plan
        study_plan_prompt = f"""
        Create a 4-day study plan for a system design interview at {company}:
        - Day 1: Core concepts and fundamentals
        - Day 2: Practice basic system design problems
        - Day 3: Practice intermediate system design problems
        - Day 4: Practice advanced system design problems
        Include specific topics, practice problems, and time allocations.
        """
        
        study_plan = await self._call_openai(study_plan_prompt)
        
        return {
            "question_set": json.loads(system_design_response) if system_design_response else {},
            "company_brief": company_brief,
            "study_plan": study_plan
        }
    
    async def _generate_general_prep(self, company: str, role: str) -> Dict[str, Any]:
        """Generate general interview prep materials"""
        
        # Generate general questions
        general_prompt = f"""
        Generate 6 general interview questions for a {role} position at {company}.
        Include a mix of technical, behavioral, and role-specific questions.
        Format as JSON:
        {{
            "questions": [
                {{
                    "id": 1,
                    "question": "Question text",
                    "category": "technical/behavioral/role-specific",
                    "guidance": "How to approach this question",
                    "example_points": ["point1", "point2"]
                }}
            ]
        }}
        """
        
        general_response = await self._call_openai(general_prompt)
        
        # Generate company brief
        company_prompt = f"""
        Provide a comprehensive brief about {company} for interview preparation:
        - Company overview and mission
        - Culture and values
        - Technical stack and technologies
        - Recent news and developments
        - What they look for in {role} candidates
        Keep it comprehensive but concise.
        """
        
        company_brief = await self._call_openai(company_prompt)
        
        # Generate study plan
        study_plan_prompt = f"""
        Create a 3-day study plan for a general interview at {company} for a {role} position:
        - Day 1: Research company and prepare general questions
        - Day 2: Practice technical and behavioral questions
        - Day 3: Final preparation and mock interview practice
        Include specific preparation activities and time allocations.
        """
        
        study_plan = await self._call_openai(study_plan_prompt)
        
        return {
            "question_set": json.loads(general_response) if general_response else {},
            "company_brief": company_brief,
            "study_plan": study_plan
        }
    
    async def _call_openai(self, prompt: str) -> str:
        """Make a call to OpenAI API"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert interview preparation coach. Provide helpful, accurate, and practical advice for interview preparation."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            print(f"Error calling OpenAI API: {e}")
            return ""
