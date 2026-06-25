import os
import logging
from typing import List, Dict
from config import Config

try:
    import openai
except ImportError:
    openai = None

logger = logging.getLogger(__name__)

AI_PROVIDER = os.getenv('AI_PROVIDER', 'openai')


class AIService:
    def __init__(self):
        self.provider = AI_PROVIDER
        self.openai_key = os.getenv('OPENAI_API_KEY')
        self.gemini_key = os.getenv('GEMINI_API_KEY')
        if self.provider == 'openai' and openai:
            openai.api_key = self.openai_key

    def sentiment_analysis(self, text: str) -> Dict[str, object]:
        if not text:
            return {'label': 'Neutral', 'confidence': 0.0}
        try:
            if self.provider == 'openai' and openai:
                prompt = (
                    'Analyze the sentiment of the following customer feedback. '
                    'Return only the sentiment label (Positive, Neutral, Negative) and confidence score as a JSON object. '\
                    f'\n\nFeedback: "{text}"'
                )
                response = openai.ChatCompletion.create(
                    model='gpt-4o-mini',
                    messages=[{'role': 'user', 'content': prompt}],
                    temperature=0.2,
                    max_tokens=60,
                )
                content = response.choices[0].message.content.strip()
                if 'Positive' in content:
                    label = 'Positive'
                elif 'Negative' in content:
                    label = 'Negative'
                else:
                    label = 'Neutral'
                confidence = 0.85
                return {'label': label, 'confidence': confidence}
            return {'label': 'Neutral', 'confidence': 0.5}
        except Exception as exc:
            logger.exception('AI sentiment analysis failed')
            return {'label': 'Neutral', 'confidence': 0.0}

    def summarize_feedback(self, text: str) -> str:
        if not text:
            return ''
        try:
            if self.provider == 'openai' and openai:
                prompt = (
                    'Summarize the following customer feedback into one or two concise sentences: '\
                    f'\n\nFeedback: "{text}"'
                )
                response = openai.ChatCompletion.create(
                    model='gpt-4o-mini',
                    messages=[{'role': 'user', 'content': prompt}],
                    temperature=0.4,
                    max_tokens=80,
                )
                return response.choices[0].message.content.strip()
            return text[:250]
        except Exception:
            logger.exception('AI summary generation failed')
            return text[:250]

    def extract_common_issues(self, feedback_texts: List[str]) -> List[Dict[str, object]]:
        if not feedback_texts:
            return []
        try:
            combined = '\n'.join(feedback_texts[:20])
            if self.provider == 'openai' and openai:
                prompt = (
                    'Extract recurring customer issues or themes from the following feedback entries. '
                    'Return a bullet list of concise issue phrases.'
                    f'\n\n{combined}'
                )
                response = openai.ChatCompletion.create(
                    model='gpt-4o-mini',
                    messages=[{'role': 'user', 'content': prompt}],
                    temperature=0.3,
                    max_tokens=120,
                )
                issues = [line.strip('- ').strip() for line in response.choices[0].message.content.splitlines() if line.strip()]
                return [{'issue_text': issue, 'frequency': 0} for issue in issues if issue]
            return []
        except Exception:
            logger.exception('AI issue extraction failed')
            return []

    def generate_suggestions(self, issues: List[str]) -> List[str]:
        if not issues:
            return []
        try:
            if self.provider == 'openai' and openai:
                prompt = (
                    'Given these customer issues, generate 3 to 5 actionable improvement suggestions for the business: '\
                    f'{issues}'
                )
                response = openai.ChatCompletion.create(
                    model='gpt-4o-mini',
                    messages=[{'role': 'user', 'content': prompt}],
                    temperature=0.5,
                    max_tokens=150,
                )
                return [line.strip('- ').strip() for line in response.choices[0].message.content.splitlines() if line.strip()]
            return [f'Review issue: {issue}' for issue in issues[:5]]
        except Exception:
            logger.exception('AI suggestion generation failed')
            return []

    def monthly_insight_report(self, feedback_texts: List[str], month: int, year: int) -> str:
        if not feedback_texts:
            return f'No feedback found for {month}/{year}.'
        try:
            summary_input = '\n'.join(feedback_texts[:20])
            if self.provider == 'openai' and openai:
                prompt = (
                    'Write a short executive summary of the customer feedback for the month. '
                    'Include overall sentiment trend, top issues, improvement suggestions, and anonymized quotes. '\
                    f'\n\n{summary_input}'
                )
                response = openai.ChatCompletion.create(
                    model='gpt-4o-mini',
                    messages=[{'role': 'user', 'content': prompt}],
                    temperature=0.4,
                    max_tokens=220,
                )
                return response.choices[0].message.content.strip()
            return 'Monthly insight report placeholder.'
        except Exception:
            logger.exception('Monthly insight report generation failed')
            return 'Unable to generate report at this time.'


def get_ai_service():
    return AIService()
