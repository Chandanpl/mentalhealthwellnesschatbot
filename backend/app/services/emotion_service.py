import re
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json
from ..utils.helpers import validate_emotion_type, calculate_mood_trend

class EmotionService:
    def __init__(self):
        self.emotion_keywords = {
            'happy': {
                'keywords': ['happy', 'joy', 'excited', 'great', 'wonderful', 'amazing', 'fantastic', 'delighted', 'cheerful', 'elated'],
                'intensity': ['very', 'extremely', 'incredibly', 'super', 'really']
            },
            'sad': {
                'keywords': ['sad', 'depressed', 'down', 'upset', 'crying', 'hurt', 'lonely', 'melancholy', 'gloomy', 'blue'],
                'intensity': ['very', 'extremely', 'deeply', 'really', 'so']
            },
            'angry': {
                'keywords': ['angry', 'mad', 'furious', 'irritated', 'annoyed', 'frustrated', 'rage', 'livid', 'enraged'],
                'intensity': ['very', 'extremely', 'incredibly', 'really', 'so']
            },
            'anxious': {
                'keywords': ['anxious', 'worried', 'nervous', 'stressed', 'panic', 'scared', 'fearful', 'uneasy', 'tense'],
                'intensity': ['very', 'extremely', 'really', 'so', 'quite']
            },
            'calm': {
                'keywords': ['calm', 'peaceful', 'relaxed', 'serene', 'content', 'tranquil', 'zen', 'composed'],
                'intensity': ['very', 'extremely', 'perfectly', 'completely', 'totally']
            },
            'excited': {
                'keywords': ['excited', 'thrilled', 'pumped', 'energized', 'enthusiastic', 'eager', 'animated'],
                'intensity': ['very', 'extremely', 'super', 'really', 'so']
            },
            'frustrated': {
                'keywords': ['frustrated', 'annoyed', 'irritated', 'bothered', 'aggravated', 'exasperated'],
                'intensity': ['very', 'extremely', 'really', 'so', 'quite']
            },
            'peaceful': {
                'keywords': ['peaceful', 'serene', 'tranquil', 'calm', 'quiet', 'still', 'gentle'],
                'intensity': ['very', 'perfectly', 'completely', 'totally', 'deeply']
            },
            'worried': {
                'keywords': ['worried', 'concerned', 'anxious', 'uneasy', 'troubled', 'apprehensive'],
                'intensity': ['very', 'really', 'quite', 'extremely', 'deeply']
            },
            'content': {
                'keywords': ['content', 'satisfied', 'pleased', 'happy', 'fulfilled', 'gratified'],
                'intensity': ['very', 'quite', 'perfectly', 'completely', 'truly']
            },
            'neutral': {
                'keywords': ['okay', 'fine', 'alright', 'normal', 'average', 'meh', 'whatever'],
                'intensity': ['pretty', 'quite', 'fairly', 'somewhat', 'kind of']
            }
        }
    
    async def analyze_emotion_from_text(self, text: str) -> Dict[str, Any]:
        """
        Analyze emotion from text input using keyword matching and sentiment analysis
        """
        try:
            if not text or not text.strip():
                return {
                    'primary_emotion': 'neutral',
                    'emotion_scores': {'neutral': 1.0},
                    'confidence': 0.0,
                    'intensity': 'low',
                    'keywords_found': []
                }
            
            text_lower = text.lower()
            emotion_scores = {}
            keywords_found = []
            
            # Calculate scores for each emotion
            for emotion, data in self.emotion_keywords.items():
                score = 0
                emotion_keywords_found = []
                
                for keyword in data['keywords']:
                    if keyword in text_lower:
                        # Base score for keyword match
                        base_score = 1.0
                        
                        # Check for intensity modifiers
                        for intensity_word in data['intensity']:
                            if intensity_word in text_lower:
                                base_score *= 1.5  # Boost score for intensity
                                break
                        
                        score += base_score
                        emotion_keywords_found.append(keyword)
                
                if score > 0:
                    emotion_scores[emotion] = score
                    keywords_found.extend(emotion_keywords_found)
            
            # If no emotions detected, default to neutral
            if not emotion_scores:
                emotion_scores['neutral'] = 0.5
            
            # Normalize scores
            total_score = sum(emotion_scores.values())
            normalized_scores = {emotion: score/total_score for emotion, score in emotion_scores.items()}
            
            # Determine primary emotion
            primary_emotion = max(normalized_scores, key=normalized_scores.get)
            confidence = normalized_scores[primary_emotion]
            
            # Determine intensity
            intensity = self._determine_intensity(confidence, text_lower)
            
            return {
                'primary_emotion': primary_emotion,
                'emotion_scores': normalized_scores,
                'confidence': round(confidence, 3),
                'intensity': intensity,
                'keywords_found': list(set(keywords_found)),
                'text_length': len(text),
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'primary_emotion': 'neutral',
                'emotion_scores': {'neutral': 1.0},
                'confidence': 0.0,
                'intensity': 'low',
                'keywords_found': [],
                'error': str(e),
                'analysis_timestamp': datetime.now().isoformat()
            }
    
    def _determine_intensity(self, confidence: float, text: str) -> str:
        """Determine emotion intensity based on confidence and text content"""
        intensity_indicators = {
            'very_high': ['extremely', 'incredibly', 'overwhelmingly', 'intensely'],
            'high': ['very', 'really', 'quite', 'pretty'],
            'medium': ['somewhat', 'kind of', 'a bit', 'slightly'],
            'low': ['a little', 'barely', 'hardly', 'not very']
        }
        
        # Check for intensity indicators in text
        for intensity, indicators in intensity_indicators.items():
            if any(indicator in text for indicator in indicators):
                return intensity
        
        # Determine intensity based on confidence score
        if confidence >= 0.8:
            return 'very_high'
        elif confidence >= 0.6:
            return 'high'
        elif confidence >= 0.4:
            return 'medium'
        else:
            return 'low'
    
    async def get_emotion_recommendations(self, emotion: str, intensity: str = 'medium') -> Dict[str, Any]:
        """
        Get recommendations based on detected emotion and intensity
        """
        recommendations = {
            'happy': {
                'low': ['Keep up the positive energy!', 'Consider sharing your joy with others.'],
                'medium': ['This is great! Maybe try some creative activities.', 'Consider journaling about what made you happy.'],
                'high': ['Wonderful! Channel this energy into something productive.', 'Share your happiness with friends and family.'],
                'very_high': ['Amazing! Use this positive energy to help others.', 'Consider starting a gratitude practice.']
            },
            'sad': {
                'low': ['It\'s okay to feel down sometimes.', 'Try some gentle self-care activities.'],
                'medium': ['Consider talking to someone you trust.', 'Try some light exercise or fresh air.'],
                'high': ['Please reach out to a friend or family member.', 'Consider professional support if this persists.'],
                'very_high': ['Please seek professional help immediately.', 'Contact a mental health professional or crisis line.']
            },
            'anxious': {
                'low': ['Try some deep breathing exercises.', 'Consider mindfulness or meditation.'],
                'medium': ['Practice grounding techniques.', 'Try progressive muscle relaxation.'],
                'high': ['Focus on your breathing and present moment.', 'Consider talking to a mental health professional.'],
                'very_high': ['Use immediate coping strategies like 4-7-8 breathing.', 'Seek professional help if anxiety is overwhelming.']
            },
            'angry': {
                'low': ['Take a few deep breaths.', 'Try to identify what triggered this feeling.'],
                'medium': ['Step away from the situation if possible.', 'Try some physical activity to release tension.'],
                'high': ['Use healthy coping strategies like exercise.', 'Consider talking to someone about what\'s bothering you.'],
                'very_high': ['Remove yourself from the situation immediately.', 'Use anger management techniques or seek help.']
            },
            'calm': {
                'low': ['Enjoy this peaceful moment.', 'Consider what helped you feel calm.'],
                'medium': ['This is a good state to be in.', 'Maybe try some gentle activities.'],
                'high': ['Perfect! Use this calm energy wisely.', 'Consider meditation or reflection.'],
                'very_high': ['Excellent! This is ideal for decision-making.', 'Consider helping others find their calm too.']
            }
        }
        
        # Default recommendations for other emotions
        default_recommendations = [
            'Take some time to reflect on your feelings.',
            'Consider what might be causing these emotions.',
            'Try some self-care activities.',
            'Remember that all emotions are valid and temporary.'
        ]
        
        emotion_recs = recommendations.get(emotion, {})
        intensity_recs = emotion_recs.get(intensity, default_recommendations)
        
        return {
            'emotion': emotion,
            'intensity': intensity,
            'recommendations': intensity_recs,
            'coping_strategies': self._get_coping_strategies(emotion),
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_coping_strategies(self, emotion: str) -> List[str]:
        """Get specific coping strategies for each emotion"""
        strategies = {
            'sad': [
                'Practice self-compassion',
                'Connect with supportive people',
                'Engage in activities you enjoy',
                'Get adequate sleep and nutrition'
            ],
            'anxious': [
                'Deep breathing exercises',
                'Progressive muscle relaxation',
                'Mindfulness meditation',
                'Grounding techniques (5-4-3-2-1)'
            ],
            'angry': [
                'Take a timeout',
                'Physical exercise',
                'Express feelings constructively',
                'Practice relaxation techniques'
            ],
            'happy': [
                'Share your joy with others',
                'Engage in creative activities',
                'Practice gratitude',
                'Help others feel good too'
            ],
            'calm': [
                'Maintain this peaceful state',
                'Practice mindfulness',
                'Engage in gentle activities',
                'Reflect on what brought you peace'
            ]
        }
        
        return strategies.get(emotion, [
            'Practice mindfulness',
            'Engage in self-care',
            'Connect with others',
            'Seek professional support if needed'
        ])
    
    async def track_emotion_trends(self, user_id: str, emotion_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze emotion trends over time for a user
        """
        try:
            if not emotion_data:
                return {
                    'trend_analysis': 'insufficient_data',
                    'recommendations': ['Start tracking your emotions regularly'],
                    'summary': 'No emotion data available for analysis'
                }
            
            # Extract emotion scores over time
            emotion_timeline = []
            for data in emotion_data:
                if 'emotion_scores' in data:
                    emotion_timeline.append(data['emotion_scores'])
            
            if len(emotion_timeline) < 2:
                return {
                    'trend_analysis': 'insufficient_data',
                    'recommendations': ['Continue tracking emotions for better insights'],
                    'summary': 'Need more data points for trend analysis'
                }
            
            # Calculate trends for each emotion
            emotion_trends = {}
            for emotion in self.emotion_keywords.keys():
                scores = [entry.get(emotion, 0) for entry in emotion_timeline]
                if any(scores):
                    trend = calculate_mood_trend(scores)
                    emotion_trends[emotion] = trend
            
            # Overall trend analysis
            recent_emotions = emotion_timeline[-3:] if len(emotion_timeline) >= 3 else emotion_timeline
            dominant_recent_emotion = max(
                recent_emotions[-1].items(), 
                key=lambda x: x[1]
            )[0] if recent_emotions else 'neutral'
            
            return {
                'trend_analysis': 'completed',
                'emotion_trends': emotion_trends,
                'dominant_recent_emotion': dominant_recent_emotion,
                'data_points': len(emotion_timeline),
                'recommendations': self._generate_trend_recommendations(emotion_trends),
                'summary': f'Analyzed {len(emotion_timeline)} emotion entries',
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'trend_analysis': 'error',
                'error': str(e),
                'recommendations': ['Unable to analyze trends at this time'],
                'summary': 'Error in trend analysis'
            }
    
    def _generate_trend_recommendations(self, emotion_trends: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on emotion trends"""
        recommendations = []
        
        # Check for concerning trends
        if emotion_trends.get('sad', {}).get('trend') == 'declining':
            recommendations.append('Consider reaching out for support - your mood seems to be declining')
        
        if emotion_trends.get('anxious', {}).get('trend') == 'declining':
            recommendations.append('Your anxiety levels seem to be increasing - consider stress management techniques')
        
        if emotion_trends.get('happy', {}).get('trend') == 'improving':
            recommendations.append('Great! Your happiness levels are improving - keep up the positive practices')
        
        if not recommendations:
            recommendations.append('Continue monitoring your emotions and practicing self-care')
        
        return recommendations

# Create global instance
emotion_service = EmotionService()
