"""
Parser for Word documents with mixed formatting (simulated with text files for POC)
"""

import re
from typing import Dict, List, Any
from .base_parser import BaseParser


class WordParser(BaseParser):
    """Parser for Word documents with mixed text and table content"""
    
    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        Parse Word document (simulated with text file for POC)
        
        Args:
            file_path: Path to the Word file (or text file for POC)
            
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
        
        # Extract line items from free-form text
        extracted['items'] = self._extract_line_items(content)
        
        # Calculate total
        extracted['order_total'] = self._calculate_total(extracted['items'])
        
        # Extract special instructions
        extracted['special_instructions'] = self._extract_special_instructions(content)
        
        # Calculate confidence
        extracted['confidence_score'] = self.calculate_confidence(extracted)
        
        return extracted
    
    def _extract_order_id(self, content: str) -> str:
        """Extract order number from content"""
        patterns = [
            r'Order Number:\s*([A-Z0-9\-]+)',
            r'Order #:\s*([A-Z0-9\-]+)',
            r'Order Request.*?([A-Z0-9]{2,3}-\d{6}-[A-Z])',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "UNKNOWN"
    
    def _extract_client_name(self, content: str) -> str:
        """Extract client name from header"""
        # Look for company name in header
        patterns = [
            r'Order Request - ([A-Za-z\s]+)',
            r'^([A-Za-z\s]+(?:Distributors|Inc|LLC|Corp|Limited))',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.MULTILINE)
            if match:
                return match.group(1).strip()
        
        return "UNKNOWN"
    
    def _extract_order_date(self, content: str) -> str:
        """Extract order date - often implicit in Word docs"""
        # Word docs often have order ID with date embedded
        match = re.search(r'([0-9]{6})', content)
        if match:
            date_str = match.group(1)
            # Try to parse as YYMMDD or MMDDYY
            return f"20{date_str[:2]}-{date_str[2:4]}-{date_str[4:6]}"
        
        return None
    
    def _extract_delivery_date(self, content: str) -> str:
        """Extract delivery date from content"""
        patterns = [
            r'need.*?by\s+([A-Za-z]+\s+\d+,\s+\d{4})',
            r'by\s+([A-Za-z]+\s+\d+,\s+\d{4})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_line_items(self, content: str) -> List[Dict[str, Any]]:
        """Extract line items from free-form product descriptions"""
        items = []
        
        # Pattern for product entries with name, quantity, and price
        # Product Name: ... \n Quantity Needed: ... \n Expected Price: ...
        pattern = r'Product Name:\s*([^\n]+).*?Quantity Needed:\s*(\d+)\s*([^\n]*).*?(?:Expected )?Price:\s*\$?([\d,\.]+)\s*(?:per\s+)?([^\n]*)'
        
        matches = re.findall(pattern, content, re.IGNORECASE | re.DOTALL)
        
        for match in matches:
            product_name = match[0].strip()
            quantity = match[1].strip()
            unit = match[2].strip() if len(match) > 2 else ''
            price = match[3].strip()
            
            qty_int = self.parse_quantity(quantity)
            unit_price = self.parse_price(price)
            
            # Generate simple product code from name
            code = ''.join([word[:2].upper() for word in product_name.split()[:3]])
            
            item = {
                'product_code': code,
                'description': product_name,
                'quantity': qty_int,
                'unit_price': unit_price,
                'total_price': round(qty_int * unit_price, 2) if qty_int and unit_price else 0.0
            }
            items.append(item)
        
        return items
    
    def _calculate_total(self, items: List[Dict]) -> float:
        """Calculate order total from items"""
        total = sum(item.get('total_price', 0) for item in items)
        return round(total, 2)
    
    def _extract_special_instructions(self, content: str) -> str:
        """Extract special instructions from content"""
        instructions = []
        
        # Look for "Please note:" section
        match = re.search(r'Please note:\s*([^\n]+)', content, re.IGNORECASE)
        if match:
            instructions.append(match.group(1).strip())
        
        # Look for delivery instructions
        match = re.search(r'Delivery.*?([^\n]+(?:before|by|at).*)', content, re.IGNORECASE)
        if match:
            instructions.append(match.group(0).strip())
        
        return ' | '.join(instructions) if instructions else ''
