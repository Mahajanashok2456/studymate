"""Progress tracking module for monitoring learning progress and generating insights."""

import logging
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import streamlit as st
from src.utils.config import Config

logger = logging.getLogger(__name__)

class ProgressTracker:
    """Tracks user learning progress across different activities."""
    
    def __init__(self):
        """Initialize progress tracker."""
        self.progress_dir = Config.PROGRESS_DIR
        self.sessions_file = os.path.join(self.progress_dir, "sessions.json")
        self.activities_file = os.path.join(self.progress_dir, "activities.json")
        self.goals_file = os.path.join(self.progress_dir, "goals.json")
        
        # Ensure progress directory exists
        os.makedirs(self.progress_dir, exist_ok=True)
        
        # Initialize files
        self._initialize_files()
    
    def _initialize_files(self):
        """Initialize progress tracking files."""
        if not os.path.exists(self.sessions_file):
            self._save_sessions([])
        
        if not os.path.exists(self.activities_file):
            self._save_activities([])
        
        if not os.path.exists(self.goals_file):
            self._save_goals([])
    
    def start_session(self, activity_type: str, document_name: str = None) -> str:
        """Start a new learning session.
        
        Args:
            activity_type: Type of activity (qa, quiz, flashcards, notes, etc.)
            document_name: Name of document being studied
            
        Returns:
            Session ID
        """
        try:
            sessions = self._load_sessions()
            
            session_id = self._generate_session_id()
            session = {
                'id': session_id,
                'activity_type': activity_type,
                'document_name': document_name,
                'start_time': datetime.now().isoformat(),
                'end_time': None,
                'duration_minutes': 0,
                'interactions': 0,
                'questions_asked': 0,
                'questions_answered': 0,
                'quiz_scores': [],
                'flashcards_reviewed': 0,
                'notes_created': 0,
                'active': True
            }
            
            sessions.append(session)
            self._save_sessions(sessions)
            
            logger.info(f"Started session: {session_id} for {activity_type}")
            return session_id
            
        except Exception as e:
            logger.error(f"Error starting session: {str(e)}")
            raise
    
    def end_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """End a learning session.
        
        Args:
            session_id: Session ID to end
            
        Returns:
            Updated session data or None if not found
        """
        try:
            sessions = self._load_sessions()
            
            for session in sessions:
                if session['id'] == session_id and session.get('active', False):
                    end_time = datetime.now()
                    start_time = datetime.fromisoformat(session['start_time'])
                    
                    session['end_time'] = end_time.isoformat()
                    session['duration_minutes'] = (end_time - start_time).total_seconds() / 60
                    session['active'] = False
                    
                    self._save_sessions(sessions)
                    
                    # Record activity
                    self._record_activity(session)
                    
                    logger.info(f"Ended session: {session_id}")
                    return session
            
            logger.warning(f"Active session not found: {session_id}")
            return None
            
        except Exception as e:
            logger.error(f"Error ending session: {str(e)}")
            raise
    
    def update_session(self, session_id: str, **updates) -> Optional[Dict[str, Any]]:
        """Update session data.
        
        Args:
            session_id: Session ID to update
            **updates: Fields to update
            
        Returns:
            Updated session or None if not found
        """
        try:
            sessions = self._load_sessions()
            
            for session in sessions:
                if session['id'] == session_id:
                    # Update allowed fields
                    allowed_fields = [
                        'interactions', 'questions_asked', 'questions_answered',
                        'flashcards_reviewed', 'notes_created'
                    ]
                    
                    for field, value in updates.items():
                        if field in allowed_fields:
                            if field in ['interactions', 'questions_asked', 'questions_answered',
                                       'flashcards_reviewed', 'notes_created']:
                                session[field] = session.get(field, 0) + value
                            else:
                                session[field] = value
                    
                    self._save_sessions(sessions)
                    return session
            
            return None
            
        except Exception as e:
            logger.error(f"Error updating session: {str(e)}")
            return None
    
    def add_quiz_score(self, session_id: str, score: float, quiz_type: str = None) -> bool:
        """Add quiz score to session.
        
        Args:
            session_id: Session ID
            score: Quiz score (0-100)
            quiz_type: Type of quiz
            
        Returns:
            True if added successfully
        """
        try:
            sessions = self._load_sessions()
            
            for session in sessions:
                if session['id'] == session_id:
                    quiz_data = {
                        'score': score,
                        'type': quiz_type,
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    if 'quiz_scores' not in session:
                        session['quiz_scores'] = []
                    
                    session['quiz_scores'].append(quiz_data)
                    self._save_sessions(sessions)
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error adding quiz score: {str(e)}")
            return False
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data.
        
        Args:
            session_id: Session ID
            
        Returns:
            Session data or None if not found
        """
        try:
            sessions = self._load_sessions()
            
            for session in sessions:
                if session['id'] == session_id:
                    return session
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting session: {str(e)}")
            return None
    
    def get_recent_sessions(self, days: int = 7, activity_type: str = None) -> List[Dict[str, Any]]:
        """Get recent sessions.
        
        Args:
            days: Number of days to look back
            activity_type: Filter by activity type
            
        Returns:
            List of recent sessions
        """
        try:
            sessions = self._load_sessions()
            cutoff_date = datetime.now() - timedelta(days=days)
            
            recent_sessions = []
            for session in sessions:
                try:
                    session_date = datetime.fromisoformat(session['start_time'])
                    if session_date >= cutoff_date:
                        if activity_type is None or session.get('activity_type') == activity_type:
                            recent_sessions.append(session)
                except:
                    continue
            
            # Sort by start time (newest first)
            recent_sessions.sort(key=lambda x: x['start_time'], reverse=True)
            return recent_sessions
            
        except Exception as e:
            logger.error(f"Error getting recent sessions: {str(e)}")
            return []
    
    def get_daily_stats(self) -> Dict[str, Any]:
        """Get today's statistics.
        
        Returns:
            Dictionary containing today's stats
        """
        try:
            sessions = self._load_sessions()
            today = datetime.now().date()
            
            today_sessions = []
            for session in sessions:
                try:
                    session_date = datetime.fromisoformat(session['start_time']).date()
                    if session_date == today:
                        today_sessions.append(session)
                except:
                    continue
            
            total_time = sum(s.get('duration_minutes', 0) for s in today_sessions)
            
            return {
                'study_time': total_time,
                'sessions': len(today_sessions),
                'questions_asked': sum(s.get('questions_asked', 0) for s in today_sessions),
                'flashcards_reviewed': sum(s.get('flashcards_reviewed', 0) for s in today_sessions)
            }
            
        except Exception as e:
            logger.error(f"Error getting daily stats: {str(e)}")
            return {'study_time': 0, 'sessions': 0, 'questions_asked': 0, 'flashcards_reviewed': 0}
    
    def get_achievements(self) -> List[Dict[str, Any]]:
        """Get user achievements based on their progress.
        
        Returns:
            List of achievement dictionaries
        """
        try:
            sessions = self._load_sessions()
            achievements = []
            
            # Calculate basic stats
            total_sessions = len(sessions)
            total_time = sum(s.get('duration_minutes', 0) for s in sessions)
            
            # Session milestones
            if total_sessions >= 1:
                achievements.append({
                    'title': '🎯 First Steps',
                    'description': 'Completed your first study session',
                    'earned': True,
                    'date': sessions[0].get('start_time', '') if sessions else ''
                })
            
            if total_sessions >= 10:
                achievements.append({
                    'title': '📚 Dedicated Learner',
                    'description': 'Completed 10 study sessions',
                    'earned': True,
                    'date': ''
                })
            
            if total_sessions >= 50:
                achievements.append({
                    'title': '🏆 Study Champion',
                    'description': 'Completed 50 study sessions',
                    'earned': True,
                    'date': ''
                })
            
            # Time milestones
            if total_time >= 60:  # 1 hour
                achievements.append({
                    'title': '⏰ Time Keeper',
                    'description': 'Studied for over 1 hour total',
                    'earned': True,
                    'date': ''
                })
            
            if total_time >= 600:  # 10 hours
                achievements.append({
                    'title': '🎓 Knowledge Seeker',
                    'description': 'Studied for over 10 hours total',
                    'earned': True,
                    'date': ''
                })
            
            return achievements
            
        except Exception as e:
            logger.error(f"Error getting achievements: {str(e)}")
            return []
    
    def get_daily_progress(self, days: int = 30) -> Dict[str, Any]:
        """Get daily progress data.
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Daily progress data
        """
        try:
            sessions = self._load_sessions()
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=days-1)
            
            # Initialize daily data
            daily_data = {}
            current_date = start_date
            while current_date <= end_date:
                daily_data[current_date.isoformat()] = {
                    'date': current_date.isoformat(),
                    'sessions': 0,
                    'total_time': 0,
                    'questions_asked': 0,
                    'quiz_scores': [],
                    'activities': set()
                }
                current_date += timedelta(days=1)
            
            # Process sessions
            for session in sessions:
                try:
                    session_date = datetime.fromisoformat(session['start_time']).date()
                    if start_date <= session_date <= end_date:
                        date_key = session_date.isoformat()
                        
                        daily_data[date_key]['sessions'] += 1
                        daily_data[date_key]['total_time'] += session.get('duration_minutes', 0)
                        daily_data[date_key]['questions_asked'] += session.get('questions_asked', 0)
                        daily_data[date_key]['activities'].add(session.get('activity_type', 'unknown'))
                        
                        # Add quiz scores
                        for quiz in session.get('quiz_scores', []):
                            daily_data[date_key]['quiz_scores'].append(quiz['score'])
                except:
                    continue
            
            # Convert sets to lists for JSON serialization
            for date_data in daily_data.values():
                date_data['activities'] = list(date_data['activities'])
                date_data['avg_quiz_score'] = (
                    sum(date_data['quiz_scores']) / len(date_data['quiz_scores'])
                    if date_data['quiz_scores'] else 0
                )
            
            return {
                'daily_data': list(daily_data.values()),
                'summary': self._calculate_progress_summary(daily_data)
            }
            
        except Exception as e:
            logger.error(f"Error getting daily progress: {str(e)}")
            return {'daily_data': [], 'summary': {}}
    
    def get_overall_stats(self) -> Dict[str, Any]:
        """Get overall statistics for the progress interface.
        
        Returns:
            Dictionary containing overall statistics
        """
        try:
            sessions = self._load_sessions()
            activities = self._load_activities()
            goals = self._load_goals()
            
            # Calculate basic stats
            total_sessions = len(sessions)
            total_time = sum(s.get('duration_minutes', 0) for s in sessions)
            total_questions = sum(s.get('questions_asked', 0) for s in sessions)
            total_flashcards = sum(s.get('flashcards_reviewed', 0) for s in sessions)
            
            # Calculate quiz stats
            all_quiz_scores = []
            for session in sessions:
                for quiz in session.get('quiz_scores', []):
                    all_quiz_scores.append(quiz.get('score', 0))
            
            avg_quiz_score = sum(all_quiz_scores) / len(all_quiz_scores) if all_quiz_scores else 0
            
            # Calculate learning streak
            learning_streak = self._calculate_learning_streak(sessions)
            
            # Get recent activity
            recent_sessions = self.get_recent_sessions(days=7)
            
            return {
                'total_sessions': total_sessions,
                'total_time_minutes': total_time,
                'total_questions_asked': total_questions,
                'total_flashcards_reviewed': total_flashcards,
                'average_quiz_score': round(avg_quiz_score, 1),
                'total_quizzes_taken': len(all_quiz_scores),
                'learning_streak_days': learning_streak,
                'recent_sessions_count': len(recent_sessions),
                'active_goals': len([g for g in goals if not g.get('completed', False)]),
                'completed_goals': len([g for g in goals if g.get('completed', False)])
            }
            
        except Exception as e:
            logger.error(f"Error getting overall stats: {str(e)}")
            return {
                'total_sessions': 0,
                'total_time_minutes': 0,
                'total_questions_asked': 0,
                'total_flashcards_reviewed': 0,
                'average_quiz_score': 0,
                'total_quizzes_taken': 0,
                'learning_streak_days': 0,
                'recent_sessions_count': 0,
                'active_goals': 0,
                'completed_goals': 0
            }
    
    def _calculate_learning_streak(self, sessions: List[Dict[str, Any]]) -> int:
        """Calculate current learning streak in days."""
        try:
            if not sessions:
                return 0
            
            # Get unique dates with sessions
            session_dates = set()
            for session in sessions:
                try:
                    session_date = datetime.fromisoformat(session['start_time']).date()
                    session_dates.add(session_date)
                except:
                    continue
            
            if not session_dates:
                return 0
            
            # Sort dates
            sorted_dates = sorted(session_dates, reverse=True)
            
            # Calculate streak from today backwards
            today = datetime.now().date()
            streak = 0
            
            for i, date in enumerate(sorted_dates):
                expected_date = today - timedelta(days=i)
                if date == expected_date:
                    streak += 1
                else:
                    break
            
            return streak
            
        except Exception as e:
            logger.error(f"Error calculating learning streak: {str(e)}")
            return 0
    
    def get_weekly_progress(self) -> Dict[str, Any]:
        """Get weekly progress data for the last 4 weeks.
        
        Returns:
            Weekly progress data
        """
        try:
            sessions = self._load_sessions()
            end_date = datetime.now().date()
            start_date = end_date - timedelta(weeks=4)
            
            # Initialize weekly data
            weekly_data = {}
            current_week_start = start_date
            
            while current_week_start <= end_date:
                week_end = min(current_week_start + timedelta(days=6), end_date)
                week_key = f"{current_week_start.isoformat()}_to_{week_end.isoformat()}"
                
                weekly_data[week_key] = {
                    'week_start': current_week_start.isoformat(),
                    'week_end': week_end.isoformat(),
                    'sessions': 0,
                    'total_time': 0,
                    'questions_asked': 0,
                    'quiz_scores': [],
                    'activities': set(),
                    'documents_studied': set()
                }
                
                current_week_start += timedelta(weeks=1)
            
            # Process sessions
            for session in sessions:
                try:
                    session_date = datetime.fromisoformat(session['start_time']).date()
                    if start_date <= session_date <= end_date:
                        # Find the appropriate week
                        for week_key, week_data in weekly_data.items():
                            week_start = datetime.fromisoformat(week_data['week_start']).date()
                            week_end = datetime.fromisoformat(week_data['week_end']).date()
                            
                            if week_start <= session_date <= week_end:
                                week_data['sessions'] += 1
                                week_data['total_time'] += session.get('duration_minutes', 0)
                                week_data['questions_asked'] += session.get('questions_asked', 0)
                                week_data['activities'].add(session.get('activity_type', 'unknown'))
                                
                                if session.get('document_name'):
                                    week_data['documents_studied'].add(session['document_name'])
                                
                                # Add quiz scores
                                for quiz in session.get('quiz_scores', []):
                                    week_data['quiz_scores'].append(quiz['score'])
                                break
                except:
                    continue
            
            # Convert sets to lists and calculate averages
            for week_data in weekly_data.values():
                week_data['activities'] = list(week_data['activities'])
                week_data['documents_studied'] = list(week_data['documents_studied'])
                week_data['avg_quiz_score'] = (
                    sum(week_data['quiz_scores']) / len(week_data['quiz_scores'])
                    if week_data['quiz_scores'] else 0
                )
                week_data['avg_session_time'] = (
                    week_data['total_time'] / week_data['sessions']
                    if week_data['sessions'] > 0 else 0
                )
            
            return {
                'weekly_data': list(weekly_data.values()),
                'summary': self._calculate_weekly_summary(weekly_data)
            }
            
        except Exception as e:
            logger.error(f"Error getting weekly progress: {str(e)}")
            return {'weekly_data': [], 'summary': {}}
    
    def _calculate_weekly_summary(self, weekly_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate summary statistics for weekly data."""
        try:
            weeks = list(weekly_data.values())
            if not weeks:
                return {}
            
            total_sessions = sum(w['sessions'] for w in weeks)
            total_time = sum(w['total_time'] for w in weeks)
            total_questions = sum(w['questions_asked'] for w in weeks)
            
            all_quiz_scores = []
            for week in weeks:
                all_quiz_scores.extend(week['quiz_scores'])
            
            avg_quiz_score = sum(all_quiz_scores) / len(all_quiz_scores) if all_quiz_scores else 0
            
            # Calculate trends
            recent_weeks = weeks[-2:] if len(weeks) >= 2 else weeks
            session_trend = 'stable'
            if len(recent_weeks) == 2:
                if recent_weeks[1]['sessions'] > recent_weeks[0]['sessions']:
                    session_trend = 'increasing'
                elif recent_weeks[1]['sessions'] < recent_weeks[0]['sessions']:
                    session_trend = 'decreasing'
            
            return {
                'total_sessions': total_sessions,
                'total_time_minutes': total_time,
                'total_questions_asked': total_questions,
                'average_quiz_score': round(avg_quiz_score, 1),
                'session_trend': session_trend,
                'most_active_week': max(weeks, key=lambda w: w['sessions'])['week_start'] if weeks else None,
                'avg_sessions_per_week': total_sessions / len(weeks) if weeks else 0
            }
            
        except Exception as e:
            logger.error(f"Error calculating weekly summary: {str(e)}")
            return {}
            
        except Exception as e:
            logger.error(f"Error getting daily progress: {str(e)}")
            return {'daily_data': [], 'summary': {}}
    
    def get_learning_insights(self) -> Dict[str, Any]:
        """Generate learning insights and recommendations.
        
        Returns:
            Insights and recommendations
        """
        try:
            sessions = self._load_sessions()
            activities = self._load_activities()
            
            # Calculate insights
            insights = {
                'total_study_time': sum(s.get('duration_minutes', 0) for s in sessions),
                'total_sessions': len(sessions),
                'avg_session_duration': 0,
                'most_active_time': self._get_most_active_time(sessions),
                'preferred_activities': self._get_preferred_activities(sessions),
                'learning_streak': self._calculate_learning_streak(sessions),
                'quiz_performance': self._analyze_quiz_performance(sessions),
                'recommendations': []
            }
            
            if sessions:
                insights['avg_session_duration'] = insights['total_study_time'] / len(sessions)
            
            # Generate recommendations
            insights['recommendations'] = self._generate_recommendations(insights, sessions)
            
            return insights
            
        except Exception as e:
            logger.error(f"Error generating insights: {str(e)}")
            return {}
    
    def set_learning_goal(self, goal_type: str, target_value: float, 
                         target_date: str = None, description: str = None) -> str:
        """Set a learning goal.
        
        Args:
            goal_type: Type of goal (study_time, quiz_score, sessions, etc.)
            target_value: Target value to achieve
            target_date: Target date (optional)
            description: Goal description
            
        Returns:
            Goal ID
        """
        try:
            goals = self._load_goals()
            
            goal_id = self._generate_goal_id()
            goal = {
                'id': goal_id,
                'type': goal_type,
                'target_value': target_value,
                'target_date': target_date,
                'description': description or f"{goal_type.replace('_', ' ').title()} Goal",
                'created_at': datetime.now().isoformat(),
                'completed': False,
                'progress': 0.0
            }
            
            goals.append(goal)
            self._save_goals(goals)
            
            logger.info(f"Created goal: {goal_id}")
            return goal_id
            
        except Exception as e:
            logger.error(f"Error setting goal: {str(e)}")
            raise
    
    def update_goal_progress(self) -> List[Dict[str, Any]]:
        """Update progress for all active goals.
        
        Returns:
            List of updated goals
        """
        try:
            goals = self._load_goals()
            sessions = self._load_sessions()
            updated_goals = []
            
            for goal in goals:
                if goal.get('completed', False):
                    continue
                
                # Calculate current progress based on goal type
                current_value = self._calculate_goal_progress(goal, sessions)
                target_value = goal.get('target_value', 1)
                
                goal['progress'] = min(current_value / target_value, 1.0) if target_value > 0 else 0
                
                # Check if goal is completed
                if goal['progress'] >= 1.0:
                    goal['completed'] = True
                    goal['completed_at'] = datetime.now().isoformat()
                
                updated_goals.append(goal)
            
            self._save_goals(goals)
            return updated_goals
            
        except Exception as e:
            logger.error(f"Error updating goal progress: {str(e)}")
            return []
    
    def get_goals(self, active_only: bool = False) -> List[Dict[str, Any]]:
        """Get learning goals.
        
        Args:
            active_only: Return only active (incomplete) goals
            
        Returns:
            List of goals
        """
        try:
            goals = self._load_goals()
            
            if active_only:
                goals = [g for g in goals if not g.get('completed', False)]
            
            return goals
            
        except Exception as e:
            logger.error(f"Error getting goals: {str(e)}")
            return []
    
    def _record_activity(self, session: Dict[str, Any]):
        """Record activity for analytics."""
        try:
            activities = self._load_activities()
            
            activity = {
                'session_id': session['id'],
                'activity_type': session['activity_type'],
                'document_name': session.get('document_name'),
                'duration_minutes': session.get('duration_minutes', 0),
                'date': datetime.fromisoformat(session['start_time']).date().isoformat(),
                'interactions': session.get('interactions', 0),
                'questions_asked': session.get('questions_asked', 0),
                'quiz_scores': session.get('quiz_scores', [])
            }
            
            activities.append(activity)
            self._save_activities(activities)
            
        except Exception as e:
            logger.error(f"Error recording activity: {str(e)}")
    
    def _calculate_progress_summary(self, daily_data: Dict) -> Dict[str, Any]:
        """Calculate progress summary from daily data."""
        try:
            total_sessions = sum(day['sessions'] for day in daily_data.values())
            total_time = sum(day['total_time'] for day in daily_data.values())
            total_questions = sum(day['questions_asked'] for day in daily_data.values())
            
            all_scores = []
            for day in daily_data.values():
                all_scores.extend(day['quiz_scores'])
            
            avg_score = sum(all_scores) / len(all_scores) if all_scores else 0
            
            return {
                'total_sessions': total_sessions,
                'total_time_minutes': total_time,
                'total_questions': total_questions,
                'average_quiz_score': avg_score,
                'active_days': len([d for d in daily_data.values() if d['sessions'] > 0])
            }
            
        except Exception as e:
            logger.error(f"Error calculating summary: {str(e)}")
            return {}
    
    def _get_most_active_time(self, sessions: List[Dict[str, Any]]) -> str:
        """Determine most active time of day."""
        try:
            hour_counts = {}
            
            for session in sessions:
                try:
                    start_time = datetime.fromisoformat(session['start_time'])
                    hour = start_time.hour
                    hour_counts[hour] = hour_counts.get(hour, 0) + 1
                except:
                    continue
            
            if not hour_counts:
                return "No data"
            
            most_active_hour = max(hour_counts, key=hour_counts.get)
            
            if 6 <= most_active_hour < 12:
                return "Morning (6AM-12PM)"
            elif 12 <= most_active_hour < 18:
                return "Afternoon (12PM-6PM)"
            elif 18 <= most_active_hour < 22:
                return "Evening (6PM-10PM)"
            else:
                return "Night (10PM-6AM)"
                
        except Exception as e:
            logger.error(f"Error getting most active time: {str(e)}")
            return "Unknown"
    
    def _get_preferred_activities(self, sessions: List[Dict[str, Any]]) -> List[str]:
        """Get preferred activities by frequency."""
        try:
            activity_counts = {}
            
            for session in sessions:
                activity = session.get('activity_type', 'unknown')
                activity_counts[activity] = activity_counts.get(activity, 0) + 1
            
            # Sort by frequency
            sorted_activities = sorted(activity_counts.items(), key=lambda x: x[1], reverse=True)
            return [activity for activity, count in sorted_activities[:3]]
            
        except Exception as e:
            logger.error(f"Error getting preferred activities: {str(e)}")
            return []
    
    def _calculate_learning_streak(self, sessions: List[Dict[str, Any]]) -> int:
        """Calculate current learning streak in days."""
        try:
            if not sessions:
                return 0
            
            # Get unique study dates
            study_dates = set()
            for session in sessions:
                try:
                    date = datetime.fromisoformat(session['start_time']).date()
                    study_dates.add(date)
                except:
                    continue
            
            if not study_dates:
                return 0
            
            # Sort dates
            sorted_dates = sorted(study_dates, reverse=True)
            
            # Calculate streak
            streak = 0
            current_date = datetime.now().date()
            
            for date in sorted_dates:
                if date == current_date or date == current_date - timedelta(days=streak):
                    streak += 1
                    current_date = date
                else:
                    break
            
            return streak
            
        except Exception as e:
            logger.error(f"Error calculating streak: {str(e)}")
            return 0
    
    def _analyze_quiz_performance(self, sessions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze quiz performance trends."""
        try:
            all_scores = []
            recent_scores = []
            cutoff_date = datetime.now() - timedelta(days=7)
            
            for session in sessions:
                for quiz in session.get('quiz_scores', []):
                    score = quiz.get('score', 0)
                    all_scores.append(score)
                    
                    try:
                        quiz_date = datetime.fromisoformat(quiz.get('timestamp', session['start_time']))
                        if quiz_date >= cutoff_date:
                            recent_scores.append(score)
                    except:
                        continue
            
            performance = {
                'total_quizzes': len(all_scores),
                'average_score': sum(all_scores) / len(all_scores) if all_scores else 0,
                'recent_average': sum(recent_scores) / len(recent_scores) if recent_scores else 0,
                'best_score': max(all_scores) if all_scores else 0,
                'improvement_trend': 'stable'
            }
            
            # Calculate trend
            if len(all_scores) >= 5:
                early_avg = sum(all_scores[:len(all_scores)//2]) / (len(all_scores)//2)
                late_avg = sum(all_scores[len(all_scores)//2:]) / (len(all_scores) - len(all_scores)//2)
                
                if late_avg > early_avg + 5:
                    performance['improvement_trend'] = 'improving'
                elif late_avg < early_avg - 5:
                    performance['improvement_trend'] = 'declining'
            
            return performance
            
        except Exception as e:
            logger.error(f"Error analyzing quiz performance: {str(e)}")
            return {}
    
    def _generate_recommendations(self, insights: Dict[str, Any], sessions: List[Dict[str, Any]]) -> List[str]:
        """Generate personalized recommendations."""
        recommendations = []
        
        try:
            # Study time recommendations
            avg_duration = insights.get('avg_session_duration', 0)
            if avg_duration < 15:
                recommendations.append("Try to study for at least 15-20 minutes per session for better retention.")
            elif avg_duration > 60:
                recommendations.append("Consider taking breaks during long study sessions to maintain focus.")
            
            # Consistency recommendations
            streak = insights.get('learning_streak', 0)
            if streak < 3:
                recommendations.append("Try to study consistently every day to build a learning habit.")
            elif streak >= 7:
                recommendations.append("Great job maintaining your learning streak! Keep it up!")
            
            # Quiz performance recommendations
            quiz_perf = insights.get('quiz_performance', {})
            avg_score = quiz_perf.get('average_score', 0)
            
            if avg_score < 60:
                recommendations.append("Focus on reviewing material before taking quizzes to improve scores.")
            elif avg_score >= 80:
                recommendations.append("Excellent quiz performance! Consider challenging yourself with harder material.")
            
            # Activity diversity recommendations
            preferred_activities = insights.get('preferred_activities', [])
            if len(preferred_activities) < 2:
                recommendations.append("Try different study methods like flashcards, quizzes, and note-taking for better learning.")
            
            # Default recommendation if none generated
            if not recommendations:
                recommendations.append("Keep up the great work! Regular study sessions lead to better learning outcomes.")
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {str(e)}")
            recommendations = ["Continue your learning journey with regular study sessions."]
        
        return recommendations
    
    def _calculate_goal_progress(self, goal: Dict[str, Any], sessions: List[Dict[str, Any]]) -> float:
        """Calculate current progress for a goal."""
        try:
            goal_type = goal.get('type', '')
            
            if goal_type == 'study_time':
                return sum(s.get('duration_minutes', 0) for s in sessions)
            elif goal_type == 'sessions':
                return len(sessions)
            elif goal_type == 'quiz_score':
                all_scores = []
                for session in sessions:
                    for quiz in session.get('quiz_scores', []):
                        all_scores.append(quiz.get('score', 0))
                return sum(all_scores) / len(all_scores) if all_scores else 0
            elif goal_type == 'questions_asked':
                return sum(s.get('questions_asked', 0) for s in sessions)
            else:
                return 0
                
        except Exception as e:
            logger.error(f"Error calculating goal progress: {str(e)}")
            return 0
    
    def _load_sessions(self) -> List[Dict[str, Any]]:
        """Load sessions from file."""
        try:
            with open(self.sessions_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_sessions(self, sessions: List[Dict[str, Any]]):
        """Save sessions to file."""
        with open(self.sessions_file, 'w', encoding='utf-8') as f:
            json.dump(sessions, f, indent=2, ensure_ascii=False)
    
    def _load_activities(self) -> List[Dict[str, Any]]:
        """Load activities from file."""
        try:
            with open(self.activities_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_activities(self, activities: List[Dict[str, Any]]):
        """Save activities to file."""
        with open(self.activities_file, 'w', encoding='utf-8') as f:
            json.dump(activities, f, indent=2, ensure_ascii=False)
    
    def _load_goals(self) -> List[Dict[str, Any]]:
        """Load goals from file."""
        try:
            with open(self.goals_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_goals(self, goals: List[Dict[str, Any]]):
        """Save goals to file."""
        with open(self.goals_file, 'w', encoding='utf-8') as f:
            json.dump(goals, f, indent=2, ensure_ascii=False)
    
    def _generate_session_id(self) -> str:
        """Generate unique session ID."""
        import uuid
        return f"session_{str(uuid.uuid4())[:8]}"
    
    def _generate_goal_id(self) -> str:
        """Generate unique goal ID."""
        import uuid
        return f"goal_{str(uuid.uuid4())[:8]}"