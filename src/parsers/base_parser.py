"""
Base parser class defining the interface for all document parsers
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
import re
from datetime import datetime
from dateutil import parser as date_parser
from config import FIELD_MAPPINGS, DATE_FORMATS, CURRENCY_SYMBOLS, DEFAULT_CURRENCY


class BaseParser(ABC):
    """Abstract base class for document parsers"""
    
    def __init__(self):
        self.field_mappings = FIELD_MAPPINGS
        self.date_formats = DATE_FORMATS
        self.currency_symbols = CURRENCY_SYMBOLS
        self.default_currency = DEFAULT_CURRENCY
        
    @abstractmethod
    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a document and extract structured data
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Dictionary containing extracted data
        """
        pass
    
    def normalize_field_name(self, field_name: str) -> Optional[str]:
        """
        Normalize a field name to standard schema field
        
        Args:
            field_name: Original field name from document
            
        Returns:
            Standardized field name or None if no match
        """
        field_name_lower = field_name.lower().strip().replace('_', ' ')
        
        for standard_name, variations in self.field_mappings.items():
            if field_name_lower in [v.lower() for v in variations]:
                return standard_name
        
        return None
    
    def parse_date(self, date_string: str) -> Optional[str]:
        """
        Parse date string to YYYY-MM-DD format
        
        Args:
            date_string: Date string in various formats
            
        Returns:
            Date in YYYY-MM-DD format or None
        """
        if not date_string:
            return None
            
        # Clean the date string
        date_string = str(date_string).strip()
        
        # Try explicit formats first
        for fmt in self.date_formats:
            try:
                dt = datetime.strptime(date_string, fmt)
                return dt.strftime('%Y-%m-%d')
            except (ValueError, TypeError):
                continue
        
        # Try fuzzy parsing
        try:
            dt = date_parser.parse(date_string, fuzzy=True)
            return dt.strftime('%Y-%m-%d')
        except (ValueError, TypeError):
            return None
    
    def parse_price(self, price_string: str) -> Optional[float]:
        """
        Parse price string to float
        
        Args:
            price_string: Price string (e.g., "$1,234.56", "1234.56")
            
        Returns:
            Float value or None
        """
        if not price_string:
            return None
        
        # Convert to string and clean
        price_str = str(price_string).strip()
        
        # Remove currency symbols and whitespace
        for symbol in self.currency_symbols.keys():
            price_str = price_str.replace(symbol, '')
        
        # Remove commas and other formatting
        price_str = price_str.replace(',', '').replace(' ', '')
        
        # Extract number using regex
        match = re.search(r'[\d\.]+', price_str)
        if match:
            try:
                return float(match.group())
            except ValueError:
                return None
        
        return None
    
    def parse_quantity(self, qty_string: str) -> Optional[int]:
        """
        Parse quantity string to integer
        
        Args:
            qty_string: Quantity string (e.g., "50", "50 pcs", "50 units")
            
        Returns:
            Integer value or None
        """
        if not qty_string:
            return None
        
        qty_str = str(qty_string).strip()
        
        # Extract number using regex
        match = re.search(r'\d+', qty_str)
        if match:
            try:
                return int(match.group())
            except ValueError:
                return None
        
        return None
    
    def detect_currency(self, text: str) -> str:
        """
        Detect currency from text
        
        Args:
            text: Text containing currency symbol
            
        Returns:
            Currency code (e.g., "USD")
        """
        for symbol, code in self.currency_symbols.items():
            if symbol in text:
                return code
        
        return self.default_currency
    
    def extract_text_patterns(self, text: str, pattern: str) -> Optional[str]:
        """
        Extract text using regex pattern
        
        Args:
            text: Source text
            pattern: Regex pattern
            
        Returns:
            Matched text or None
        """
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            return match.group(1).strip() if match.groups() else match.group(0).strip()
        return None
    
    def calculate_confidence(self, extracted_data: Dict[str, Any]) -> float:
        """
        Calculate confidence score for extracted data
        
        Args:
            extracted_data: Dictionary of extracted fields
            
        Returns:
            Confidence score between 0 and 1
        """
        required_fields = ['order_id', 'client_name', 'order_date', 'items']
        optional_fields = ['delivery_date', 'special_instructions']
        
        total_score = 0.0
        max_score = 0.0
        
        # Check required fields (higher weight)
        for field in required_fields:
            max_score += 1.0
            if field in extracted_data and extracted_data[field]:
                if field == 'items' and len(extracted_data[field]) > 0:
                    total_score += 1.0
                elif field != 'items':
                    total_score += 1.0
        
        # Check optional fields (lower weight)
        for field in optional_fields:
            max_score += 0.5
            if field in extracted_data and extracted_data[field]:
                total_score += 0.5
        
        # Check item completeness
        if 'items' in extracted_data and extracted_data['items']:
            item_fields = ['product_code', 'description', 'quantity', 'unit_price']
            for item in extracted_data['items']:
                item_score = sum(1 for f in item_fields if f in item and item[f])
                total_score += (item_score / len(item_fields)) * 0.5
                max_score += 0.5
        
        return round(total_score / max_score, 2) if max_score > 0 else 0.0
