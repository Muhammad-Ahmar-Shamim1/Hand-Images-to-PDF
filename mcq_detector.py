"""
MCQ Detection Module for PDF OCR Extraction System.

This module provides functionality to detect and structure Multiple Choice Questions
from extracted text, identifying questions, options, and answer keys.
"""

import re
import logging
from typing import List, Dict, Optional

from config import Config

logger = logging.getLogger(__name__)


class MCQ:
    """Class representing a Multiple Choice Question."""
    
    def __init__(self, question_num: int, question_text: str):
        """
        Initialize MCQ object.
        
        Args:
            question_num: Question number
            question_text: Question text content
        """
        self.question_num = question_num
        self.question_text = question_text
        self.options = []
        self.answer = None
    
    def add_option(self, option_letter: str, option_text: str):
        """Add an option to the question."""
        self.options.append((option_letter, option_text))
    
    def set_answer(self, answer: str):
        """Set the correct answer."""
        self.answer = answer
    
    def __str__(self):
        """String representation of MCQ."""
        result = f"\nQ{self.question_num}. {self.question_text}\n"
        
        for letter, text in self.options:
            result += f"   {letter}) {text}\n"
        
        if self.answer:
            result += f"   Answer: {self.answer}\n"
        
        return result


class MCQDetector:
    """Detector for identifying and structuring MCQs from text."""
    
    def __init__(self):
        """Initialize MCQ detector with patterns from config."""
        self.question_patterns = [re.compile(pattern) for pattern in Config.MCQ_QUESTION_PATTERNS]
        self.option_patterns = [re.compile(pattern) for pattern in Config.MCQ_OPTION_PATTERNS]
        self.answer_pattern = re.compile(r'(?:Answer|Ans|Correct)\s*:?\s*([A-Ea-e])', re.IGNORECASE)
    
    def is_question_line(self, line: str) -> Optional[int]:
        """
        Check if line is a question and extract question number.
        
        Args:
            line: Text line to check
            
        Returns:
            Question number if line is a question, None otherwise
        """
        for pattern in self.question_patterns:
            match = pattern.search(line)
            if match:
                # Extract question number
                num_match = re.search(r'\d+', line)
                if num_match:
                    return int(num_match.group())
                return 1  # Default to 1 if no number found
        return None
    
    def is_option_line(self, line: str) -> Optional[str]:
        """
        Check if line is an option and extract option letter.
        
        Args:
            line: Text line to check
            
        Returns:
            Option letter if line is an option, None otherwise
        """
        for pattern in self.option_patterns:
            match = pattern.search(line)
            if match:
                # Extract option letter
                letter_match = re.search(r'[A-Ea-e]', line)
                if letter_match:
                    return letter_match.group().upper()
        return None
    
    def extract_answer(self, line: str) -> Optional[str]:
        """
        Extract answer from line if present.
        
        Args:
            line: Text line to check
            
        Returns:
            Answer letter if found, None otherwise
        """
        match = self.answer_pattern.search(line)
        if match:
            return match.group(1).upper()
        return None
    
    def detect_mcqs(self, text: str) -> List[MCQ]:
        """
        Detect and structure MCQs from text.
        
        Args:
            text: Extracted text content
            
        Returns:
            List of MCQ objects
        """
        if not Config.DETECT_MCQS:
            return []
        
        lines = text.split('\n')
        mcqs = []
        current_mcq = None
        current_question_text = []
        current_option_text = []
        current_option_letter = None
        
        logger.info("Starting MCQ detection")
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if this is a new question
            question_num = self.is_question_line(line)
            if question_num is not None:
                # Save previous MCQ if exists
                if current_mcq is not None:
                    # Add last option if exists
                    if current_option_letter and current_option_text:
                        current_mcq.add_option(current_option_letter, ' '.join(current_option_text))
                    mcqs.append(current_mcq)
                
                # Start new MCQ
                # Extract question text (remove question number prefix)
                question_text = re.sub(r'^\s*(?:Q\.?\s*\d+|Question\s+\d+|\d+[\).])\s*', '', line)
                current_mcq = MCQ(question_num, question_text)
                current_question_text = [question_text] if question_text else []
                current_option_text = []
                current_option_letter = None
                continue
            
            # Check if this is an option
            option_letter = self.is_option_line(line)
            if option_letter is not None and current_mcq is not None:
                # Save previous option if exists
                if current_option_letter and current_option_text:
                    current_mcq.add_option(current_option_letter, ' '.join(current_option_text))
                
                # Start new option
                # Extract option text (remove option letter prefix)
                option_text = re.sub(r'^\s*(?:\([A-Ea-e]\)|[A-Ea-e][\).\]:])\s*', '', line)
                current_option_letter = option_letter
                current_option_text = [option_text] if option_text else []
                continue
            
            # Check if this is an answer line
            answer = self.extract_answer(line)
            if answer and current_mcq is not None:
                current_mcq.set_answer(answer)
                continue
            
            # Otherwise, this is continuation of current question or option
            if current_option_letter:
                # Continuation of option text
                current_option_text.append(line)
            elif current_mcq is not None:
                # Continuation of question text
                current_question_text.append(line)
                current_mcq.question_text = ' '.join(current_question_text)
        
        # Save last MCQ if exists
        if current_mcq is not None:
            if current_option_letter and current_option_text:
                current_mcq.add_option(current_option_letter, ' '.join(current_option_text))
            mcqs.append(current_mcq)
        
        logger.info(f"Detected {len(mcqs)} MCQs")
        return mcqs
    
    def format_mcqs(self, mcqs: List[MCQ]) -> str:
        """
        Format MCQs as structured text.
        
        Args:
            mcqs: List of MCQ objects
            
        Returns:
            Formatted MCQ text
        """
        if not mcqs:
            return ""
        
        result = "\n" + "=" * 60 + "\n"
        result += "MULTIPLE CHOICE QUESTIONS\n"
        result += "=" * 60 + "\n"
        
        for mcq in mcqs:
            result += str(mcq)
        
        return result
    
    def remove_mcqs_from_text(self, text: str, mcqs: List[MCQ]) -> str:
        """
        Remove MCQ sections from original text to avoid duplication.
        
        Args:
            text: Original text
            mcqs: List of detected MCQs
            
        Returns:
            Text with MCQ sections removed
        """
        if not mcqs:
            return text
        
        lines = text.split('\n')
        filtered_lines = []
        in_mcq_section = False
        
        for line in lines:
            # Check if this line starts a question
            if self.is_question_line(line) is not None:
                in_mcq_section = True
                continue
            
            # Check if this line is an option
            if self.is_option_line(line) is not None:
                in_mcq_section = True
                continue
            
            # Check if this is an answer line
            if self.extract_answer(line) is not None:
                in_mcq_section = True
                continue
            
            # If we're in MCQ section and hit a blank line, might be end of MCQ
            if in_mcq_section and not line.strip():
                in_mcq_section = False
                continue
            
            # If not in MCQ section, keep the line
            if not in_mcq_section:
                filtered_lines.append(line)
        
        return '\n'.join(filtered_lines)
