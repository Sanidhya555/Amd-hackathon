from typing import List, Dict
from pydantic import BaseModel
import json

class Insight(BaseModel):
    category: str
    theme: str
    quote: str
    priority: str
    sentiment: str

class AnalysisResult(BaseModel):
    insights: List[Insight]
    key_themes: List[str]
    summary: str

def analyze_with_gpt4o(transcript: str) -> AnalysisResult:
    """
    Real NLP analysis using GPT-4o
    """
    try:
        from openai import OpenAI
        from app.config import settings
        
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        prompt = f"""Analyze this interview transcript and extract insights:

{transcript}

Return a JSON object with:
1. "insights": array of objects with category, theme, quote, priority, sentiment
2. "key_themes": array of 3-5 main themes
3. "summary": 2-3 sentence summary

Categories: pain_point, feature_request, workflow
Priority: high, medium, low
Sentiment: positive, negative, neutral"""

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a product manager analyzing user interviews."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.3
        )
        
        result = json.loads(response.choices[0].message.content)
        return AnalysisResult(**result)
    
    except Exception as e:
        print(f"GPT-4o analysis failed: {e}")
        return mock_analyze(transcript)

def mock_analyze(transcript: str) -> AnalysisResult:
    """
    Mock analysis for hackathon demo
    """
    return AnalysisResult(
        insights=[
            Insight(
                category="pain_point",
                theme="Manual data entry is time-consuming",
                quote="It takes about 10 hours per week just to update data manually",
                priority="high",
                sentiment="negative"
            ),
            Insight(
                category="feature_request",
                theme="Automated Salesforce integration",
                quote="If we had automated data sync with Salesforce, that would be amazing",
                priority="high",
                sentiment="positive"
            ),
            Insight(
                category="feature_request",
                theme="Real-time dashboards",
                quote="Real-time dashboards would help us make faster decisions",
                priority="medium",
                sentiment="positive"
            ),
            Insight(
                category="pain_point",
                theme="Poor team collaboration",
                quote="Our team struggles with collaboration. We're using email to share updates",
                priority="high",
                sentiment="negative"
            ),
            Insight(
                category="workflow",
                theme="Budget constraints",
                quote="We have about $50k annually for new tools",
                priority="medium",
                sentiment="neutral"
            )
        ],
        key_themes=[
            "Data automation needs",
            "Team collaboration challenges",
            "Real-time visibility requirements",
            "Budget considerations"
        ],
        summary="User needs automated data synchronization with Salesforce to reduce 10 hours/week of manual work. Team collaboration via email is inefficient. Budget is $50k/year with 6-month ROI requirement."
    )

def generate_prd(insights: List[Insight], themes: List[str], summary: str) -> str:
    """
    Generate PRD from insights
    """
    
    pain_points = [i for i in insights if i.category == "pain_point"]
    features = [i for i in insights if i.category == "feature_request"]
    
    prd = f"""# Product Requirements Document

## 1. Executive Summary

{summary}

## 2. Problem Statement

### Key Pain Points

"""
    
    for i, pain in enumerate(pain_points, 1):
        prd += f"{i}. **{pain.theme}**\n"
        prd += f"   - \"{pain.quote}\"\n"
        prd += f"   - Priority: {pain.priority.upper()}\n\n"
    
    prd += """
## 3. Proposed Solution

### Overview

Build an integrated platform that automates data workflows and enables real-time team collaboration.

### Key Features

"""
    
    for i, feature in enumerate(features, 1):
        prd += f"#### Feature {i}: {feature.theme}\n"
        prd += f"**Description:** {feature.quote}\n"
        prd += f"**Priority:** {feature.priority.upper()}\n\n"
    
    prd += """
## 4. User Stories

"""
    
    for i, feature in enumerate(features, 1):
        prd += f"**US-{i:03d}**: As a user, I want {feature.theme.lower()}, so that I can improve my workflow.\n"
        prd += f"- **Priority:** {feature.priority.upper()}\n"
        prd += f"- **Acceptance Criteria:**\n"
        prd += f"  - [ ] Feature is accessible from main dashboard\n"
        prd += f"  - [ ] User can complete task in < 3 clicks\n"
        prd += f"  - [ ] Success confirmation is shown\n\n"
    
    prd += """
## 5. Success Metrics

- Adoption Rate: 80% of users try the feature within 30 days
- Time Saved: 50% reduction in manual data entry time
- User Satisfaction: NPS score > 50
- ROI: Achieve positive ROI within 6 months

## 6. Key Themes

"""
    
    for theme in themes:
        prd += f"- {theme}\n"
    
    prd += """
## 7. Next Steps

1. Validate technical feasibility
2. Create detailed designs
3. Estimate development effort
4. Prioritize MVP features
"""
    
    return prd

def analyze(transcript: str) -> AnalysisResult:
    """Main analysis function"""
    # For hackathon, use mock by default
    # Change to analyze_with_gpt4o if you have API key
    return mock_analyze(transcript)