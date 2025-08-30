"""Notes management module for saving, organizing and searching notes."""

import logging
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
import streamlit as st
from src.utils.config import Config
from src.utils.helpers import sanitize_filename, get_file_hash

logger = logging.getLogger(__name__)

class NotesManager:
    """Manages user notes with save, search, and organization features."""
    
    def __init__(self):
        """Initialize notes manager."""
        self.notes_dir = Config.NOTES_DIR
        self.notes_file = os.path.join(self.notes_dir, "notes.json")
        self.tags_file = os.path.join(self.notes_dir, "tags.json")
        
        # Ensure notes directory exists
        os.makedirs(self.notes_dir, exist_ok=True)
        
        # Initialize files if they don't exist
        self._initialize_files()
    
    def _initialize_files(self):
        """Initialize notes and tags files if they don't exist."""
        if not os.path.exists(self.notes_file):
            self._save_notes([])
        
        if not os.path.exists(self.tags_file):
            self._save_tags({})
    
    def create_note(self, title: str, content: str, tags: List[str] = None, 
                   source_file: str = None, source_page: int = None,
                   category: str = "general", priority: str = "medium", 
                   is_favorite: bool = False) -> str:
        """Create a new note.
        
        Args:
            title: Note title
            content: Note content
            tags: List of tags
            source_file: Source document file
            source_page: Source page number
            
        Returns:
            Created note dictionary
        """
        try:
            notes = self._load_notes()
            
            # Generate unique ID
            note_id = self._generate_note_id()
            
            # Create note
            note = {
                'id': note_id,
                'title': title.strip(),
                'content': content.strip(),
                'tags': tags or [],
                'source_file': source_file,
                'source_page': source_page,
                'category': category,
                'priority': priority,
                'is_favorite': is_favorite,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            
            # Add to notes list
            notes.append(note)
            
            # Save notes
            self._save_notes(notes)
            
            # Update tags
            self._update_tags(tags or [])
            
            logger.info(f"Created note: {note_id}")
            return note_id
            
        except Exception as e:
            logger.error(f"Error creating note: {str(e)}")
            raise
    
    def update_note(self, note_id: str, title: str = None, content: str = None, 
                   tags: List[str] = None) -> Optional[Dict[str, Any]]:
        """Update an existing note.
        
        Args:
            note_id: Note ID to update
            title: New title (optional)
            content: New content (optional)
            tags: New tags (optional)
            
        Returns:
            Updated note or None if not found
        """
        try:
            notes = self._load_notes()
            
            # Find note
            note_index = None
            for i, note in enumerate(notes):
                if note['id'] == note_id:
                    note_index = i
                    break
            
            if note_index is None:
                logger.warning(f"Note not found: {note_id}")
                return None
            
            # Update note
            note = notes[note_index]
            if title is not None:
                note['title'] = title.strip()
            if content is not None:
                note['content'] = content.strip()
            if tags is not None:
                note['tags'] = tags
                self._update_tags(tags)
            
            note['updated_at'] = datetime.now().isoformat()
            
            # Save notes
            self._save_notes(notes)
            
            logger.info(f"Updated note: {note_id}")
            return note
            
        except Exception as e:
            logger.error(f"Error updating note: {str(e)}")
            raise
    
    def delete_note(self, note_id: str) -> bool:
        """Delete a note.
        
        Args:
            note_id: Note ID to delete
            
        Returns:
            True if deleted, False if not found
        """
        try:
            notes = self._load_notes()
            
            # Find and remove note
            original_length = len(notes)
            notes = [note for note in notes if note['id'] != note_id]
            
            if len(notes) == original_length:
                logger.warning(f"Note not found for deletion: {note_id}")
                return False
            
            # Save notes
            self._save_notes(notes)
            
            logger.info(f"Deleted note: {note_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting note: {str(e)}")
            raise
    
    def get_note(self, note_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific note by ID.
        
        Args:
            note_id: Note ID
            
        Returns:
            Note dictionary or None if not found
        """
        try:
            notes = self._load_notes()
            
            for note in notes:
                if note['id'] == note_id:
                    return note
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting note: {str(e)}")
            return None
    
    def get_all_notes(self, sort_by: str = 'updated_at', reverse: bool = True) -> List[Dict[str, Any]]:
        """Get all notes.
        
        Args:
            sort_by: Field to sort by
            reverse: Sort in reverse order
            
        Returns:
            List of notes
        """
        try:
            notes = self._load_notes()
            
            # Sort notes
            if sort_by in ['created_at', 'updated_at']:
                notes.sort(key=lambda x: x.get(sort_by, ''), reverse=reverse)
            elif sort_by == 'title':
                notes.sort(key=lambda x: x.get('title', '').lower(), reverse=reverse)
            
            return notes
            
        except Exception as e:
            logger.error(f"Error getting all notes: {str(e)}")
            return []
    
    def search_notes(self, query: str, search_in: List[str] = None) -> List[Dict[str, Any]]:
        """Search notes by query.
        
        Args:
            query: Search query
            search_in: Fields to search in ['title', 'content', 'tags']
            
        Returns:
            List of matching notes
        """
        try:
            if not query.strip():
                return self.get_all_notes()
            
            notes = self._load_notes()
            search_in = search_in or ['title', 'content', 'tags']
            query_lower = query.lower()
            
            matching_notes = []
            
            for note in notes:
                match = False
                
                # Search in title
                if 'title' in search_in and query_lower in note.get('title', '').lower():
                    match = True
                
                # Search in content
                if 'content' in search_in and query_lower in note.get('content', '').lower():
                    match = True
                
                # Search in tags
                if 'tags' in search_in:
                    for tag in note.get('tags', []):
                        if query_lower in tag.lower():
                            match = True
                            break
                
                if match:
                    matching_notes.append(note)
            
            return matching_notes
            
        except Exception as e:
            logger.error(f"Error searching notes: {str(e)}")
            return []
    
    def get_notes_by_tag(self, tag: str) -> List[Dict[str, Any]]:
        """Get notes by tag.
        
        Args:
            tag: Tag to filter by
            
        Returns:
            List of notes with the tag
        """
        try:
            notes = self._load_notes()
            
            tagged_notes = []
            for note in notes:
                if tag.lower() in [t.lower() for t in note.get('tags', [])]:
                    tagged_notes.append(note)
            
            return tagged_notes
            
        except Exception as e:
            logger.error(f"Error getting notes by tag: {str(e)}")
            return []
    
    def get_notes_by_source(self, source_file: str) -> List[Dict[str, Any]]:
        """Get notes by source file.
        
        Args:
            source_file: Source file name
            
        Returns:
            List of notes from the source
        """
        try:
            notes = self._load_notes()
            
            source_notes = []
            for note in notes:
                if note.get('source_file') == source_file:
                    source_notes.append(note)
            
            return source_notes
            
        except Exception as e:
            logger.error(f"Error getting notes by source: {str(e)}")
            return []
    
    def get_notes(self, category: str = None, priority: str = None, 
                 favorites_only: bool = False, tag: str = None,
                 sort_by: str = 'updated_at', reverse: bool = True) -> List[Dict[str, Any]]:
        """Get notes with optional filtering.
        
        Args:
            category: Filter by category
            priority: Filter by priority
            favorites_only: Show only favorite notes
            tag: Filter by tag
            sort_by: Field to sort by
            reverse: Sort in reverse order
            
        Returns:
            List of filtered notes
        """
        try:
            notes = self._load_notes()
            
            # Apply filters
            filtered_notes = []
            for note in notes:
                # Category filter
                if category and note.get('category', '').lower() != category.lower():
                    continue
                
                # Priority filter
                if priority and note.get('priority', '').lower() != priority.lower():
                    continue
                
                # Favorites filter
                if favorites_only and not note.get('is_favorite', False):
                    continue
                
                # Tag filter
                if tag and tag.lower() not in [t.lower() for t in note.get('tags', [])]:
                    continue
                
                filtered_notes.append(note)
            
            # Sort notes
            if sort_by in ['created_at', 'updated_at']:
                filtered_notes.sort(key=lambda x: x.get(sort_by, ''), reverse=reverse)
            elif sort_by == 'title':
                filtered_notes.sort(key=lambda x: x.get('title', '').lower(), reverse=reverse)
            elif sort_by == 'priority':
                priority_order = {'high': 3, 'medium': 2, 'low': 1}
                filtered_notes.sort(key=lambda x: priority_order.get(x.get('priority', '').lower(), 0), reverse=reverse)
            
            return filtered_notes
            
        except Exception as e:
            logger.error(f"Error getting filtered notes: {str(e)}")
            return []
    
    def toggle_favorite(self, note_id: str) -> Optional[bool]:
        """Toggle favorite status of a note.
        
        Args:
            note_id: Note ID
            
        Returns:
            New favorite status or None if note not found
        """
        try:
            notes = self._load_notes()
            
            for note in notes:
                if note['id'] == note_id:
                    note['favorite'] = not note.get('favorite', False)
                    note['updated_at'] = datetime.now().isoformat()
                    self._save_notes(notes)
                    return note['favorite']
            
            return None
            
        except Exception as e:
            logger.error(f"Error toggling favorite: {str(e)}")
            return None
    
    def get_favorite_notes(self) -> List[Dict[str, Any]]:
        """Get all favorite notes.
        
        Returns:
            List of favorite notes
        """
        try:
            notes = self._load_notes()
            return [note for note in notes if note.get('favorite', False)]
            
        except Exception as e:
            logger.error(f"Error getting favorite notes: {str(e)}")
            return []
    
    def get_all_tags(self) -> List[str]:
        """Get all available tags.
        
        Returns:
            List of tags sorted by usage count
        """
        try:
            tags_data = self._load_tags()
            
            # Sort by usage count (descending)
            sorted_tags = sorted(tags_data.items(), key=lambda x: x[1], reverse=True)
            return [tag for tag, count in sorted_tags]
            
        except Exception as e:
            logger.error(f"Error getting tags: {str(e)}")
            return []
    
    def export_notes(self, format_type: str = 'json') -> str:
        """Export notes to different formats.
        
        Args:
            format_type: Export format ('json', 'txt', 'md')
            
        Returns:
            Exported content as string
        """
        try:
            notes = self._load_notes()
            
            if format_type == 'json':
                return json.dumps(notes, indent=2, ensure_ascii=False)
            
            elif format_type == 'txt':
                content = "StudyMate Notes Export\n" + "=" * 30 + "\n\n"
                
                for note in notes:
                    content += f"Title: {note.get('title', 'Untitled')}\n"
                    content += f"Created: {note.get('created_at', '')}\n"
                    content += f"Tags: {', '.join(note.get('tags', []))}\n"
                    content += f"Content:\n{note.get('content', '')}\n"
                    content += "-" * 50 + "\n\n"
                
                return content
            
            elif format_type == 'md':
                content = "# StudyMate Notes Export\n\n"
                
                for note in notes:
                    content += f"## {note.get('title', 'Untitled')}\n\n"
                    content += f"**Created:** {note.get('created_at', '')}\n\n"
                    
                    if note.get('tags'):
                        content += f"**Tags:** {', '.join(note.get('tags', []))}\n\n"
                    
                    content += f"{note.get('content', '')}\n\n"
                    content += "---\n\n"
                
                return content
            
            else:
                raise ValueError(f"Unsupported export format: {format_type}")
                
        except Exception as e:
            logger.error(f"Error exporting notes: {str(e)}")
            raise
    
    def import_notes(self, content: str, format_type: str = 'json') -> int:
        """Import notes from different formats.
        
        Args:
            content: Content to import
            format_type: Import format ('json')
            
        Returns:
            Number of notes imported
        """
        try:
            if format_type == 'json':
                imported_notes = json.loads(content)
                
                if not isinstance(imported_notes, list):
                    raise ValueError("Invalid JSON format: expected list of notes")
                
                existing_notes = self._load_notes()
                imported_count = 0
                
                for note_data in imported_notes:
                    # Validate note structure
                    if not isinstance(note_data, dict) or 'title' not in note_data:
                        continue
                    
                    # Generate new ID to avoid conflicts
                    note_data['id'] = self._generate_note_id()
                    note_data['created_at'] = datetime.now().isoformat()
                    note_data['updated_at'] = datetime.now().isoformat()
                    
                    existing_notes.append(note_data)
                    imported_count += 1
                    
                    # Update tags
                    if note_data.get('tags'):
                        self._update_tags(note_data['tags'])
                
                self._save_notes(existing_notes)
                return imported_count
            
            else:
                raise ValueError(f"Unsupported import format: {format_type}")
                
        except Exception as e:
            logger.error(f"Error importing notes: {str(e)}")
            raise
    
    def get_notes_statistics(self) -> Dict[str, Any]:
        """Get notes statistics.
        
        Returns:
            Statistics dictionary
        """
        try:
            notes = self._load_notes()
            tags_data = self._load_tags()
            
            # Calculate statistics
            total_notes = len(notes)
            favorite_notes = len([n for n in notes if n.get('favorite', False)])
            total_tags = len(tags_data)
            
            # Recent activity (last 7 days)
            from datetime import datetime, timedelta
            week_ago = datetime.now() - timedelta(days=7)
            recent_notes = 0
            
            for note in notes:
                try:
                    created_date = datetime.fromisoformat(note.get('created_at', ''))
                    if created_date >= week_ago:
                        recent_notes += 1
                except:
                    pass
            
            # Most used tags
            top_tags = sorted(tags_data.items(), key=lambda x: x[1], reverse=True)[:5]
            
            stats = {
                'total_notes': total_notes,
                'favorite_notes': favorite_notes,
                'total_tags': total_tags,
                'recent_notes': recent_notes,
                'top_tags': top_tags,
                'average_note_length': sum(len(n.get('content', '')) for n in notes) / total_notes if total_notes > 0 else 0
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting statistics: {str(e)}")
            return {}
    
    def _load_notes(self) -> List[Dict[str, Any]]:
        """Load notes from file."""
        try:
            with open(self.notes_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_notes(self, notes: List[Dict[str, Any]]):
        """Save notes to file."""
        with open(self.notes_file, 'w', encoding='utf-8') as f:
            json.dump(notes, f, indent=2, ensure_ascii=False)
    
    def _load_tags(self) -> Dict[str, int]:
        """Load tags from file."""
        try:
            with open(self.tags_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def _save_tags(self, tags: Dict[str, int]):
        """Save tags to file."""
        with open(self.tags_file, 'w', encoding='utf-8') as f:
            json.dump(tags, f, indent=2, ensure_ascii=False)
    
    def _update_tags(self, tags: List[str]):
        """Update tag usage counts."""
        tags_data = self._load_tags()
        
        for tag in tags:
            tag = tag.strip().lower()
            if tag:
                tags_data[tag] = tags_data.get(tag, 0) + 1
        
        self._save_tags(tags_data)
    
    def _generate_note_id(self) -> str:
        """Generate unique note ID."""
        import uuid
        return str(uuid.uuid4())[:8]