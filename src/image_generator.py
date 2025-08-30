"""Image generation module for creating educational visuals and diagrams using AI models."""

import logging
import os
import base64
from typing import List, Dict, Any, Optional
import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import io
import random
from src.utils.config import Config
from src.utils.helpers import sanitize_filename

logger = logging.getLogger(__name__)

class ImageGenerator:
    """Generates educational images, diagrams, and visual content using AI models."""
    
    def __init__(self):
        """Initialize image generator."""
        self.output_dir = Config.IMAGES_DIR
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Default settings
        self.default_size = (800, 600)
        self.default_bg_color = (255, 255, 255)  # White
        self.default_text_color = (0, 0, 0)  # Black
        self.default_font_size = 24
        
        # Simple image generation settings
        self.colors = [
            (255, 99, 132), (54, 162, 235), (255, 205, 86), (75, 192, 192),
            (153, 102, 255), (255, 159, 64), (199, 199, 199), (83, 102, 147)
        ]
        logger.info("Initialized simple PIL-based image generator")
    
    def create_mind_map(self, central_topic: str, branches: Dict[str, List[str]], 
                       title: str = None) -> str:
        """Create a mind map visualization.
        
        Args:
            central_topic: Central topic/concept
            branches: Dictionary of main branches and their sub-topics
            title: Optional title for the mind map
            
        Returns:
            Path to generated image file
        """
        try:
            # Create larger canvas for mind map
            width, height = 1200, 800
            img = Image.new('RGB', (width, height), self.default_bg_color)
            draw = ImageDraw.Draw(img)
            
            # Try to load a font
            try:
                font_large = ImageFont.truetype("arial.ttf", 32)
                font_medium = ImageFont.truetype("arial.ttf", 24)
                font_small = ImageFont.truetype("arial.ttf", 18)
            except:
                font_large = ImageFont.load_default()
                font_medium = ImageFont.load_default()
                font_small = ImageFont.load_default()
            
            # Center coordinates
            center_x, center_y = width // 2, height // 2
            
            # Draw title if provided
            if title:
                title_bbox = draw.textbbox((0, 0), title, font=font_large)
                title_width = title_bbox[2] - title_bbox[0]
                draw.text((center_x - title_width // 2, 30), title, 
                         fill=self.default_text_color, font=font_large)
            
            # Draw central topic
            central_bbox = draw.textbbox((0, 0), central_topic, font=font_large)
            central_width = central_bbox[2] - central_bbox[0]
            central_height = central_bbox[3] - central_bbox[1]
            
            # Central topic background
            padding = 20
            draw.ellipse([
                center_x - central_width // 2 - padding,
                center_y - central_height // 2 - padding,
                center_x + central_width // 2 + padding,
                center_y + central_height // 2 + padding
            ], fill=(173, 216, 230), outline=(0, 0, 139), width=3)  # Light blue
            
            draw.text((center_x - central_width // 2, center_y - central_height // 2), 
                     central_topic, fill=self.default_text_color, font=font_large)
            
            # Draw branches
            branch_colors = [
                (255, 182, 193),  # Light pink
                (144, 238, 144),  # Light green
                (255, 218, 185),  # Peach
                (221, 160, 221),  # Plum
                (255, 255, 224),  # Light yellow
                (176, 196, 222),  # Light steel blue
            ]
            
            num_branches = len(branches)
            if num_branches == 0:
                return self._save_image(img, "mind_map")
            
            import math
            angle_step = 2 * math.pi / num_branches
            radius = 200
            
            for i, (branch_name, sub_topics) in enumerate(branches.items()):
                angle = i * angle_step
                branch_x = center_x + int(radius * math.cos(angle))
                branch_y = center_y + int(radius * math.sin(angle))
                
                # Draw line from center to branch
                draw.line([(center_x, center_y), (branch_x, branch_y)], 
                         fill=(100, 100, 100), width=3)
                
                # Draw branch
                branch_bbox = draw.textbbox((0, 0), branch_name, font=font_medium)
                branch_width = branch_bbox[2] - branch_bbox[0]
                branch_height = branch_bbox[3] - branch_bbox[1]
                
                color = branch_colors[i % len(branch_colors)]
                draw.rectangle([
                    branch_x - branch_width // 2 - 10,
                    branch_y - branch_height // 2 - 10,
                    branch_x + branch_width // 2 + 10,
                    branch_y + branch_height // 2 + 10
                ], fill=color, outline=(0, 0, 0), width=2)
                
                draw.text((branch_x - branch_width // 2, branch_y - branch_height // 2), 
                         branch_name, fill=self.default_text_color, font=font_medium)
                
                # Draw sub-topics
                sub_radius = 80
                num_subs = len(sub_topics)
                if num_subs > 0:
                    sub_angle_step = math.pi / (num_subs + 1)
                    
                    for j, sub_topic in enumerate(sub_topics[:4]):  # Limit to 4 sub-topics
                        sub_angle = angle + (j - num_subs/2 + 0.5) * sub_angle_step * 0.5
                        sub_x = branch_x + int(sub_radius * math.cos(sub_angle))
                        sub_y = branch_y + int(sub_radius * math.sin(sub_angle))
                        
                        # Draw line from branch to sub-topic
                        draw.line([(branch_x, branch_y), (sub_x, sub_y)], 
                                 fill=(150, 150, 150), width=2)
                        
                        # Draw sub-topic
                        sub_bbox = draw.textbbox((0, 0), sub_topic, font=font_small)
                        sub_width = sub_bbox[2] - sub_bbox[0]
                        sub_height = sub_bbox[3] - sub_bbox[1]
                        
                        draw.ellipse([
                            sub_x - sub_width // 2 - 8,
                            sub_y - sub_height // 2 - 8,
                            sub_x + sub_width // 2 + 8,
                            sub_y + sub_height // 2 + 8
                        ], fill=(255, 255, 255), outline=(100, 100, 100), width=1)
                        
                        draw.text((sub_x - sub_width // 2, sub_y - sub_height // 2), 
                                 sub_topic, fill=self.default_text_color, font=font_small)
            
            return self._save_image(img, "mind_map")
            
        except Exception as e:
            logger.error(f"Error creating mind map: {str(e)}")
            raise
    
    def create_flowchart(self, steps: List[Dict[str, Any]], title: str = None) -> str:
        """Create a flowchart diagram.
        
        Args:
            steps: List of step dictionaries with 'text', 'type' (start, process, decision, end)
            title: Optional title
            
        Returns:
            Path to generated image file
        """
        try:
            # Calculate canvas size based on number of steps
            width = 800
            height = max(600, len(steps) * 120 + 200)
            
            img = Image.new('RGB', (width, height), self.default_bg_color)
            draw = ImageDraw.Draw(img)
            
            # Load fonts
            try:
                font_large = ImageFont.truetype("arial.ttf", 28)
                font_medium = ImageFont.truetype("arial.ttf", 20)
            except:
                font_large = ImageFont.load_default()
                font_medium = ImageFont.load_default()
            
            # Draw title
            y_offset = 30
            if title:
                title_bbox = draw.textbbox((0, 0), title, font=font_large)
                title_width = title_bbox[2] - title_bbox[0]
                draw.text((width // 2 - title_width // 2, y_offset), title, 
                         fill=self.default_text_color, font=font_large)
                y_offset += 60
            
            # Draw steps
            step_height = 80
            step_width = 300
            center_x = width // 2
            
            for i, step in enumerate(steps):
                step_text = step.get('text', f'Step {i+1}')
                step_type = step.get('type', 'process')
                
                y = y_offset + i * 120
                
                # Choose shape and color based on type
                if step_type == 'start':
                    color = (144, 238, 144)  # Light green
                    self._draw_rounded_rectangle(draw, center_x - step_width//2, y, 
                                               step_width, step_height, color)
                elif step_type == 'end':
                    color = (255, 182, 193)  # Light pink
                    self._draw_rounded_rectangle(draw, center_x - step_width//2, y, 
                                               step_width, step_height, color)
                elif step_type == 'decision':
                    color = (255, 218, 185)  # Peach
                    self._draw_diamond(draw, center_x, y + step_height//2, 
                                     step_width//2, step_height//2, color)
                else:  # process
                    color = (173, 216, 230)  # Light blue
                    draw.rectangle([center_x - step_width//2, y, 
                                  center_x + step_width//2, y + step_height], 
                                 fill=color, outline=(0, 0, 0), width=2)
                
                # Draw text
                text_lines = self._wrap_text(step_text, step_width - 20, font_medium, draw)
                text_height = len(text_lines) * 25
                text_y = y + (step_height - text_height) // 2
                
                for j, line in enumerate(text_lines):
                    line_bbox = draw.textbbox((0, 0), line, font=font_medium)
                    line_width = line_bbox[2] - line_bbox[0]
                    draw.text((center_x - line_width // 2, text_y + j * 25), 
                             line, fill=self.default_text_color, font=font_medium)
                
                # Draw arrow to next step
                if i < len(steps) - 1:
                    arrow_y = y + step_height + 10
                    self._draw_arrow(draw, center_x, arrow_y, center_x, arrow_y + 30)
            
            return self._save_image(img, "flowchart")
            
        except Exception as e:
            logger.error(f"Error creating flowchart: {str(e)}")
            raise
    
    def create_concept_diagram(self, concepts: List[Dict[str, Any]], 
                             connections: List[Dict[str, Any]] = None, 
                             title: str = None) -> str:
        """Create a concept relationship diagram.
        
        Args:
            concepts: List of concept dictionaries with 'name', 'description'
            connections: List of connection dictionaries with 'from', 'to', 'label'
            title: Optional title
            
        Returns:
            Path to generated image file
        """
        try:
            width, height = 1000, 700
            img = Image.new('RGB', (width, height), self.default_bg_color)
            draw = ImageDraw.Draw(img)
            
            # Load fonts
            try:
                font_large = ImageFont.truetype("arial.ttf", 24)
                font_medium = ImageFont.truetype("arial.ttf", 18)
                font_small = ImageFont.truetype("arial.ttf", 14)
            except:
                font_large = ImageFont.load_default()
                font_medium = ImageFont.load_default()
                font_small = ImageFont.load_default()
            
            # Draw title
            y_offset = 30
            if title:
                title_bbox = draw.textbbox((0, 0), title, font=font_large)
                title_width = title_bbox[2] - title_bbox[0]
                draw.text((width // 2 - title_width // 2, y_offset), title, 
                         fill=self.default_text_color, font=font_large)
                y_offset += 50
            
            # Position concepts in a grid or circle
            concept_positions = {}
            num_concepts = len(concepts)
            
            if num_concepts <= 6:
                # Arrange in circle
                import math
                center_x, center_y = width // 2, (height + y_offset) // 2
                radius = min(width, height) // 3
                
                for i, concept in enumerate(concepts):
                    angle = 2 * math.pi * i / num_concepts
                    x = center_x + int(radius * math.cos(angle))
                    y = center_y + int(radius * math.sin(angle))
                    concept_positions[concept['name']] = (x, y)
            else:
                # Arrange in grid
                cols = int(math.ceil(math.sqrt(num_concepts)))
                rows = int(math.ceil(num_concepts / cols))
                
                for i, concept in enumerate(concepts):
                    col = i % cols
                    row = i // cols
                    x = (width // (cols + 1)) * (col + 1)
                    y = y_offset + (height - y_offset) // (rows + 1) * (row + 1)
                    concept_positions[concept['name']] = (x, y)
            
            # Draw connections first (so they appear behind concepts)
            if connections:
                for conn in connections:
                    from_name = conn.get('from')
                    to_name = conn.get('to')
                    label = conn.get('label', '')
                    
                    if from_name in concept_positions and to_name in concept_positions:
                        from_pos = concept_positions[from_name]
                        to_pos = concept_positions[to_name]
                        
                        # Draw connection line
                        draw.line([from_pos, to_pos], fill=(100, 100, 100), width=2)
                        
                        # Draw arrow
                        self._draw_arrow_head(draw, from_pos, to_pos)
                        
                        # Draw label
                        if label:
                            mid_x = (from_pos[0] + to_pos[0]) // 2
                            mid_y = (from_pos[1] + to_pos[1]) // 2
                            
                            label_bbox = draw.textbbox((0, 0), label, font=font_small)
                            label_width = label_bbox[2] - label_bbox[0]
                            label_height = label_bbox[3] - label_bbox[1]
                            
                            # Background for label
                            draw.rectangle([
                                mid_x - label_width // 2 - 3,
                                mid_y - label_height // 2 - 3,
                                mid_x + label_width // 2 + 3,
                                mid_y + label_height // 2 + 3
                            ], fill=(255, 255, 255), outline=(100, 100, 100))
                            
                            draw.text((mid_x - label_width // 2, mid_y - label_height // 2), 
                                     label, fill=self.default_text_color, font=font_small)
            
            # Draw concepts
            colors = [
                (173, 216, 230),  # Light blue
                (144, 238, 144),  # Light green
                (255, 182, 193),  # Light pink
                (255, 218, 185),  # Peach
                (221, 160, 221),  # Plum
                (255, 255, 224),  # Light yellow
            ]
            
            for i, concept in enumerate(concepts):
                name = concept.get('name', f'Concept {i+1}')
                description = concept.get('description', '')
                
                if name not in concept_positions:
                    continue
                
                x, y = concept_positions[name]
                color = colors[i % len(colors)]
                
                # Calculate text size
                name_bbox = draw.textbbox((0, 0), name, font=font_medium)
                name_width = name_bbox[2] - name_bbox[0]
                name_height = name_bbox[3] - name_bbox[1]
                
                # Draw concept box
                box_width = max(name_width + 20, 120)
                box_height = name_height + 20
                
                if description:
                    desc_lines = self._wrap_text(description, box_width - 10, font_small, draw)
                    box_height += len(desc_lines) * 16 + 10
                
                draw.ellipse([
                    x - box_width // 2,
                    y - box_height // 2,
                    x + box_width // 2,
                    y + box_height // 2
                ], fill=color, outline=(0, 0, 0), width=2)
                
                # Draw concept name
                draw.text((x - name_width // 2, y - box_height // 2 + 10), 
                         name, fill=self.default_text_color, font=font_medium)
                
                # Draw description
                if description:
                    desc_lines = self._wrap_text(description, box_width - 10, font_small, draw)
                    desc_y = y - box_height // 2 + name_height + 20
                    
                    for j, line in enumerate(desc_lines):
                        line_bbox = draw.textbbox((0, 0), line, font=font_small)
                        line_width = line_bbox[2] - line_bbox[0]
                        draw.text((x - line_width // 2, desc_y + j * 16), 
                                 line, fill=self.default_text_color, font=font_small)
            
            return self._save_image(img, "concept_diagram")
            
        except Exception as e:
            logger.error(f"Error creating concept diagram: {str(e)}")
            raise
    
    def create_timeline(self, events: List[Dict[str, Any]], title: str = None) -> str:
        """Create a timeline visualization.
        
        Args:
            events: List of event dictionaries with 'date', 'title', 'description'
            title: Optional title
            
        Returns:
            Path to generated image file
        """
        try:
            width = 1000
            height = max(400, len(events) * 100 + 200)
            
            img = Image.new('RGB', (width, height), self.default_bg_color)
            draw = ImageDraw.Draw(img)
            
            # Load fonts
            try:
                font_large = ImageFont.truetype("arial.ttf", 24)
                font_medium = ImageFont.truetype("arial.ttf", 18)
                font_small = ImageFont.truetype("arial.ttf", 14)
            except:
                font_large = ImageFont.load_default()
                font_medium = ImageFont.load_default()
                font_small = ImageFont.load_default()
            
            # Draw title
            y_offset = 30
            if title:
                title_bbox = draw.textbbox((0, 0), title, font=font_large)
                title_width = title_bbox[2] - title_bbox[0]
                draw.text((width // 2 - title_width // 2, y_offset), title, 
                         fill=self.default_text_color, font=font_large)
                y_offset += 60
            
            # Draw timeline line
            timeline_x = 150
            timeline_start_y = y_offset + 50
            timeline_end_y = height - 50
            
            draw.line([(timeline_x, timeline_start_y), (timeline_x, timeline_end_y)], 
                     fill=(0, 0, 0), width=4)
            
            # Draw events
            event_spacing = (timeline_end_y - timeline_start_y) / max(len(events), 1)
            
            for i, event in enumerate(events):
                event_y = timeline_start_y + i * event_spacing
                
                # Draw event marker
                draw.ellipse([
                    timeline_x - 8, event_y - 8,
                    timeline_x + 8, event_y + 8
                ], fill=(255, 0, 0), outline=(0, 0, 0), width=2)
                
                # Draw event content
                event_date = event.get('date', '')
                event_title = event.get('title', f'Event {i+1}')
                event_desc = event.get('description', '')
                
                # Alternate sides
                if i % 2 == 0:
                    # Right side
                    text_x = timeline_x + 30
                    max_width = width - text_x - 30
                else:
                    # Left side
                    max_width = timeline_x - 30
                    text_x = 30
                
                # Draw date
                if event_date:
                    draw.text((text_x, event_y - 30), event_date, 
                             fill=(100, 100, 100), font=font_small)
                
                # Draw title
                title_lines = self._wrap_text(event_title, max_width, font_medium, draw)
                for j, line in enumerate(title_lines):
                    draw.text((text_x, event_y - 10 + j * 20), line, 
                             fill=self.default_text_color, font=font_medium)
                
                # Draw description
                if event_desc:
                    desc_lines = self._wrap_text(event_desc, max_width, font_small, draw)
                    desc_y = event_y + len(title_lines) * 20
                    
                    for j, line in enumerate(desc_lines[:3]):  # Limit to 3 lines
                        draw.text((text_x, desc_y + j * 16), line, 
                                 fill=(80, 80, 80), font=font_small)
                
                # Draw connecting line
                if i % 2 == 0:
                    draw.line([(timeline_x + 8, event_y), (text_x - 5, event_y)], 
                             fill=(150, 150, 150), width=2)
                else:
                    draw.line([(timeline_x - 8, event_y), (text_x + max_width + 5, event_y)], 
                             fill=(150, 150, 150), width=2)
            
            return self._save_image(img, "timeline")
            
        except Exception as e:
            logger.error(f"Error creating timeline: {str(e)}")
            raise
    
    def _draw_rounded_rectangle(self, draw, x, y, width, height, color):
        """Draw a rounded rectangle."""
        radius = 10
        draw.rectangle([x + radius, y, x + width - radius, y + height], fill=color)
        draw.rectangle([x, y + radius, x + width, y + height - radius], fill=color)
        
        # Corners
        draw.pieslice([x, y, x + 2*radius, y + 2*radius], 180, 270, fill=color)
        draw.pieslice([x + width - 2*radius, y, x + width, y + 2*radius], 270, 360, fill=color)
        draw.pieslice([x, y + height - 2*radius, x + 2*radius, y + height], 90, 180, fill=color)
        draw.pieslice([x + width - 2*radius, y + height - 2*radius, x + width, y + height], 0, 90, fill=color)
        
        # Border
        draw.arc([x, y, x + 2*radius, y + 2*radius], 180, 270, fill=(0, 0, 0), width=2)
        draw.arc([x + width - 2*radius, y, x + width, y + 2*radius], 270, 360, fill=(0, 0, 0), width=2)
        draw.arc([x, y + height - 2*radius, x + 2*radius, y + height], 90, 180, fill=(0, 0, 0), width=2)
        draw.arc([x + width - 2*radius, y + height - 2*radius, x + width, y + height], 0, 90, fill=(0, 0, 0), width=2)
        
        draw.line([(x + radius, y), (x + width - radius, y)], fill=(0, 0, 0), width=2)
        draw.line([(x + radius, y + height), (x + width - radius, y + height)], fill=(0, 0, 0), width=2)
        draw.line([(x, y + radius), (x, y + height - radius)], fill=(0, 0, 0), width=2)
        draw.line([(x + width, y + radius), (x + width, y + height - radius)], fill=(0, 0, 0), width=2)
    
    def _draw_diamond(self, draw, center_x, center_y, width, height, color):
        """Draw a diamond shape."""
        points = [
            (center_x, center_y - height),  # Top
            (center_x + width, center_y),   # Right
            (center_x, center_y + height),  # Bottom
            (center_x - width, center_y)    # Left
        ]
        draw.polygon(points, fill=color, outline=(0, 0, 0), width=2)
    
    def _draw_arrow(self, draw, x1, y1, x2, y2):
        """Draw an arrow."""
        # Draw line
        draw.line([(x1, y1), (x2, y2)], fill=(0, 0, 0), width=3)
        
        # Draw arrowhead
        import math
        angle = math.atan2(y2 - y1, x2 - x1)
        arrow_length = 15
        arrow_angle = math.pi / 6
        
        # Arrowhead points
        x3 = x2 - arrow_length * math.cos(angle - arrow_angle)
        y3 = y2 - arrow_length * math.sin(angle - arrow_angle)
        x4 = x2 - arrow_length * math.cos(angle + arrow_angle)
        y4 = y2 - arrow_length * math.sin(angle + arrow_angle)
        
        draw.polygon([(x2, y2), (x3, y3), (x4, y4)], fill=(0, 0, 0))
    
    def _draw_arrow_head(self, draw, from_pos, to_pos):
        """Draw just the arrowhead."""
        import math
        x1, y1 = from_pos
        x2, y2 = to_pos
        
        angle = math.atan2(y2 - y1, x2 - x1)
        arrow_length = 10
        arrow_angle = math.pi / 6
        
        x3 = x2 - arrow_length * math.cos(angle - arrow_angle)
        y3 = y2 - arrow_length * math.sin(angle - arrow_angle)
        x4 = x2 - arrow_length * math.cos(angle + arrow_angle)
        y4 = y2 - arrow_length * math.sin(angle + arrow_angle)
        
        draw.polygon([(x2, y2), (x3, y3), (x4, y4)], fill=(100, 100, 100))
    
    def _wrap_text(self, text, max_width, font, draw):
        """Wrap text to fit within max_width."""
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            bbox = draw.textbbox((0, 0), test_line, font=font)
            width = bbox[2] - bbox[0]
            
            if width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    lines.append(word)  # Word is too long, add anyway
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    
    def _save_image(self, img, prefix):
        """Save image and return file path."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{prefix}_{timestamp}.png"
        filepath = os.path.join(self.output_dir, filename)
        
        img.save(filepath, "PNG")
        logger.info(f"Saved image: {filepath}")
        return filepath
    
    def get_image_as_base64(self, image_path: str) -> str:
        """Convert image to base64 string for display.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Base64 encoded image string
        """
        try:
            with open(image_path, "rb") as img_file:
                return base64.b64encode(img_file.read()).decode()
        except Exception as e:
            logger.error(f"Error converting image to base64: {str(e)}")
            return ""
    
    def create_simple_chart(self, data: Dict[str, float], chart_type: str = "bar", 
                           title: str = None) -> str:
        """Create a simple chart visualization.
        
        Args:
            data: Dictionary of labels and values
            chart_type: Type of chart (bar, pie)
            title: Optional title
            
        Returns:
            Path to generated image file
        """
        try:
            width, height = 800, 600
            img = Image.new('RGB', (width, height), self.default_bg_color)
            draw = ImageDraw.Draw(img)
            
            # Load font
            try:
                font_large = ImageFont.truetype("arial.ttf", 24)
                font_medium = ImageFont.truetype("arial.ttf", 18)
            except:
                font_large = ImageFont.load_default()
                font_medium = ImageFont.load_default()
            
            # Draw title
            y_offset = 30
            if title:
                title_bbox = draw.textbbox((0, 0), title, font=font_large)
                title_width = title_bbox[2] - title_bbox[0]
                draw.text((width // 2 - title_width // 2, y_offset), title, 
                         fill=self.default_text_color, font=font_large)
                y_offset += 60
            
            if chart_type == "bar":
                self._draw_bar_chart(draw, data, width, height, y_offset, font_medium)
            elif chart_type == "pie":
                self._draw_pie_chart(draw, data, width, height, y_offset, font_medium)
            
            return self._save_image(img, f"{chart_type}_chart")
            
        except Exception as e:
            logger.error(f"Error creating chart: {str(e)}")
            raise
    
    def _draw_bar_chart(self, draw, data, width, height, y_offset, font):
        """Draw a bar chart."""
        if not data:
            return
        
        chart_area = {
            'left': 80,
            'right': width - 50,
            'top': y_offset + 50,
            'bottom': height - 100
        }
        
        max_value = max(data.values()) if data.values() else 1
        bar_width = (chart_area['right'] - chart_area['left']) / len(data)
        
        colors = [
            (173, 216, 230), (144, 238, 144), (255, 182, 193),
            (255, 218, 185), (221, 160, 221), (255, 255, 224)
        ]
        
        for i, (label, value) in enumerate(data.items()):
            x = chart_area['left'] + i * bar_width
            bar_height = (value / max_value) * (chart_area['bottom'] - chart_area['top'])
            y = chart_area['bottom'] - bar_height
            
            color = colors[i % len(colors)]
            
            # Draw bar
            draw.rectangle([x + 5, y, x + bar_width - 5, chart_area['bottom']], 
                         fill=color, outline=(0, 0, 0), width=1)
            
            # Draw value on top of bar
            value_text = str(value)
            value_bbox = draw.textbbox((0, 0), value_text, font=font)
            value_width = value_bbox[2] - value_bbox[0]
            draw.text((x + bar_width // 2 - value_width // 2, y - 25), 
                     value_text, fill=self.default_text_color, font=font)
            
            # Draw label
            label_lines = self._wrap_text(label, bar_width - 10, font, draw)
            for j, line in enumerate(label_lines[:2]):
                line_bbox = draw.textbbox((0, 0), line, font=font)
                line_width = line_bbox[2] - line_bbox[0]
                draw.text((x + bar_width // 2 - line_width // 2, 
                          chart_area['bottom'] + 10 + j * 20), 
                         line, fill=self.default_text_color, font=font)
        
        # Draw axes
        draw.line([(chart_area['left'], chart_area['bottom']), 
                  (chart_area['right'], chart_area['bottom'])], 
                 fill=(0, 0, 0), width=2)  # X-axis
        draw.line([(chart_area['left'], chart_area['top']), 
                  (chart_area['left'], chart_area['bottom'])], 
                 fill=(0, 0, 0), width=2)  # Y-axis
    
    def _draw_pie_chart(self, draw, data, width, height, y_offset, font):
        """Draw a pie chart."""
        if not data:
            return
        
        center_x = width // 2
        center_y = (height + y_offset) // 2
        radius = min(width, height - y_offset) // 4
        
        total = sum(data.values())
        if total == 0:
            return
        
        colors = [
            (173, 216, 230), (144, 238, 144), (255, 182, 193),
            (255, 218, 185), (221, 160, 221), (255, 255, 224)
        ]
        
        start_angle = 0
        
        for i, (label, value) in enumerate(data.items()):
            angle = (value / total) * 360
            end_angle = start_angle + angle
            
            color = colors[i % len(colors)]
            
            # Draw pie slice
            draw.pieslice([center_x - radius, center_y - radius, 
                          center_x + radius, center_y + radius], 
                         start_angle, end_angle, fill=color, outline=(0, 0, 0), width=2)
            
            # Draw label
            mid_angle = math.radians((start_angle + end_angle) / 2)
            label_radius = radius + 30
            label_x = center_x + label_radius * math.cos(mid_angle)
            label_y = center_y + label_radius * math.sin(mid_angle)
            
            label_text = f"{label}\n{value} ({value/total*100:.1f}%)"
            label_lines = label_text.split('\n')
            
            for j, line in enumerate(label_lines):
                line_bbox = draw.textbbox((0, 0), line, font=font)
                line_width = line_bbox[2] - line_bbox[0]
                draw.text((label_x - line_width // 2, label_y - 10 + j * 20), 
                         line, fill=self.default_text_color, font=font)
            
            start_angle = end_angle
    

    
    def generate_ai_image(self, prompt: str, negative_prompt: str = "", 
                         width: int = 512, height: int = 512, 
                         num_inference_steps: int = 20, 
                         guidance_scale: float = 7.5,
                         seed: Optional[int] = None) -> Dict[str, Any]:
        """Generate a simple placeholder image based on text prompt.
        
        Args:
            prompt: Text description of the image to generate
            negative_prompt: What to avoid in the image (ignored)
            width: Image width in pixels
            height: Image height in pixels
            num_inference_steps: Number of denoising steps (ignored)
            guidance_scale: How closely to follow the prompt (ignored)
            seed: Random seed for reproducibility
            
        Returns:
            Dictionary containing image path and metadata
        """
        try:
            # Set random seed if provided
            if seed is not None:
                random.seed(seed)
            
            # Create simple placeholder image
            image = Image.new('RGB', (width, height), color=random.choice(self.colors))
            draw = ImageDraw.Draw(image)
            
            # Add prompt text to image
            try:
                font = ImageFont.truetype("arial.ttf", 20)
            except:
                font = ImageFont.load_default()
            
            # Wrap text to fit image
            words = prompt.split()
            lines = []
            current_line = ""
            
            for word in words:
                test_line = current_line + " " + word if current_line else word
                bbox = draw.textbbox((0, 0), test_line, font=font)
                if bbox[2] - bbox[0] <= width - 40:  # 20px margin on each side
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line)
                    current_line = word
            
            if current_line:
                lines.append(current_line)
            
            # Draw text centered
            y_offset = (height - len(lines) * 25) // 2
            for i, line in enumerate(lines):
                bbox = draw.textbbox((0, 0), line, font=font)
                text_width = bbox[2] - bbox[0]
                x = (width - text_width) // 2
                y = y_offset + i * 25
                draw.text((x, y), line, fill=(255, 255, 255), font=font)
            
            # Save image
            filename = sanitize_filename(f"placeholder_{len(os.listdir(self.output_dir)) + 1}.png")
            image_path = os.path.join(self.output_dir, filename)
            image.save(image_path)
            
            return {
                'success': True,
                'image_path': image_path,
                'prompt': prompt,
                'width': width,
                'height': height,
                'seed': seed
            }
            
        except Exception as e:
            logger.error(f"Error generating placeholder image: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'image_path': None
            }
    
    def generate_educational_image(self, topic: str, style: str = "educational") -> Dict[str, Any]:
        """Generate an educational image for a given topic using AI.
        
        Args:
            topic: Educational topic or concept
            style: Style of the image (educational, diagram, illustration)
            
        Returns:
            Dictionary containing image path and metadata
        """
        try:
            # Create educational prompt
            if style == "diagram":
                prompt = f"A clear, simple diagram illustrating {topic}, educational style, clean lines, labeled components, white background"
                negative_prompt = "cluttered, complex, dark, photorealistic, people"
            elif style == "illustration":
                prompt = f"A colorful educational illustration of {topic}, cartoon style, friendly, clear, simple, bright colors"
                negative_prompt = "dark, scary, complex, realistic, cluttered"
            else:
                prompt = f"An educational image showing {topic}, clear, simple, informative, bright lighting, clean design"
                negative_prompt = "dark, cluttered, complex, scary, inappropriate"
            
            return self.generate_ai_image(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=512,
                height=512,
                num_inference_steps=25,
                guidance_scale=8.0
            )
            
        except Exception as e:
            logger.error(f"Error generating educational image: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'image_path': None
            }
    
    def generate_concept_visualization(self, concept: str, subject: str = "general") -> Dict[str, Any]:
        """Generate a visualization for an abstract concept using AI.
        
        Args:
            concept: Abstract concept to visualize
            subject: Subject area (math, science, history, etc.)
            
        Returns:
            Dictionary containing image path and metadata
        """
        try:
            # Create concept-specific prompts
            subject_styles = {
                "math": "mathematical, geometric, clean lines, symbols, graphs, charts",
                "science": "scientific, laboratory, molecules, atoms, diagrams, educational",
                "history": "historical, timeline, maps, artifacts, educational illustration",
                "literature": "books, writing, literary, artistic, creative, educational",
                "general": "educational, clear, simple, informative, bright"
            }
            
            style = subject_styles.get(subject.lower(), subject_styles["general"])
            prompt = f"A visual representation of {concept} in {subject}, {style}, educational purpose, clear and understandable"
            negative_prompt = "dark, scary, inappropriate, cluttered, confusing, complex"
            
            return self.generate_ai_image(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=512,
                height=512,
                num_inference_steps=30,
                guidance_scale=9.0
            )
            
        except Exception as e:
            logger.error(f"Error generating concept visualization: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'image_path': None
            }