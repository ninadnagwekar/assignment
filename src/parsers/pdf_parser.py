"""
Parser for PDF invoice documents (simulated with text files for POC)
"""

import re
from typing import Dict, List, Any
from .base_parser import BaseParser


class PDFParser(BaseParser):
    """Parser for PDF invoices with tabular layout"""
    
    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        Parse PDF invoice (simulated with text file)
        
        Args:
            file_path: Path to the PDF file (or text file for POC)
            
        Returns:
            Dictionary containing extracted data
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        extracted = {}
        
        # Extract basic information
        extracted['order_id'] = self._extract_order_id(content)
        extracted['client_name'] = self._extract_client_name(content)
        extracted['order_date'] = self.parse_date(self._extract_order_date(content))
        extracted['delivery_date'] = self.parse_date(self._extract_delivery_date(content))
        extracted['currency'] = self.detect_currency(content)
        
        # Extract line items
        extracted['items'] = self._extract_line_items(content)
        
        # Extract total
        extracted['order_total'] = self._extract_total(content)
        
        # Extract special instructions
        extracted['special_instructions'] = self._extract_special_notes(content)
        
        # Calculate confidence
        extracted['confidence_score'] = self.calculate_confidence(extracted)
        
        return extracted
    
    def _extract_order_id(self, content: str) -> str:
        """Extract order/PO number from content"""
        patterns = [
            r'PURCHASE ORDER #([A-Z0-9\-]+)',
            r'PO[#\s]+([A-Z0-9\-]+)',
            r'Order[#\s]+([A-Z0-9\-]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "UNKNOWN"
    
    def _extract_client_name(self, content: str) -> str:
        """Extract client name from content"""
        # Look for company name patterns
        patterns = [
            r'PURCHASE ORDER.*?\n([A-Za-z\s]+(?:Solutions|Inc|LLC|Corp|Limited|Co))',
            r'^([A-Za-z\s]+(?:Solutions|Inc|LLC|Corp|Limited|Co))',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.MULTILINE | re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        # Fallback: first line that looks like a company name
        lines = content.split('\n')
        for line in lines[:5]:
            if any(suffix in line for suffix in ['Solutions', 'Inc', 'Corp', 'LLC', 'Limited', 'Co']):
                return line.strip()
        
        return "UNKNOWN"
    
    def _extract_order_date(self, content: str) -> str:
        """Extract order date from content"""
        patterns = [
            r'Date:\s*([^\n]+)',
            r'Order Date:\s*([^\n]+)',
            r'PO Date:\s*([^\n]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_delivery_date(self, content: str) -> str:
        """Extract delivery date from content"""
        patterns = [
            r'Delivery Required:\s*([^\n]+)',
            r'Needed By:\s*([^\n]+)',
            r'Need by:\s*([^\n]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_line_items(self, content: str) -> List[Dict[str, Any]]:
        """Extract line items from tabular data"""
        items = []
        
        # Look for table-like structure
        # Pattern: Code | Description | Qty | Price | Total
        pattern = r'([A-Z0-9\-]+)\s*\|\s*([^\|]+)\s*\|\s*(\d+)\s*\|\s*\$?([\d,\.]+)\s*\|\s*\$?([\d,\.]+)'
        
        matches = re.findall(pattern, content, re.IGNORECASE)
        
        for match in matches:
            code, desc, qty, unit_price, total = match
            
            item = {
                'product_code': code.strip(),
                'description': desc.strip(),
                'quantity': self.parse_quantity(qty),
                'unit_price': self.parse_price(unit_price),
                'total_price': self.parse_price(total)
            }
            items.append(item)
        
        return items
    
    def _extract_total(self, content: str) -> float:
        """Extract order total from content"""
        patterns = [
            r'TOTAL:\s*\$?([\d,\.]+)',
            r'Order Total:\s*\$?([\d,\.]+)',
            r'Grand Total:\s*\$?([\d,\.]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return self.parse_price(match.group(1))
        
        # Calculate from items if not found
        return None
    
    def _extract_special_notes(self, content: str) -> str:
        """Extract special instructions or notes"""
        patterns = [
            r'Special Notes:\s*([^\n]+)',
            r'Notes:\s*([^\n]+)',
            r'Instructions:\s*([^\n]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return ""
