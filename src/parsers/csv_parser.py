"""
Parser for CSV files with varying column structures
"""

import csv
from typing import Dict, List, Any
from collections import defaultdict
from .base_parser import BaseParser


class CSVParser(BaseParser):
    """Parser for CSV files with flexible column mapping"""
    
    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        Parse CSV file with automatic column mapping
        
        Args:
            file_path: Path to the CSV file
            
        Returns:
            Dictionary containing extracted data
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        if not rows:
            return self._empty_result()
        
        # Group rows by order ID
        orders = self._group_by_order(rows)
        
        # For POC, process the first order
        first_order_id = list(orders.keys())[0] if orders else None
        if not first_order_id:
            return self._empty_result()
        
        order_rows = orders[first_order_id]
        
        extracted = {}
        
        # Extract order-level information from first row
        first_row = order_rows[0]
        extracted['order_id'] = self._extract_field(first_row, 'order_id')
        extracted['client_name'] = self._extract_field(first_row, 'client_name')
        extracted['order_date'] = self.parse_date(self._extract_field(first_row, 'order_date'))
        extracted['delivery_date'] = self.parse_date(self._extract_field(first_row, 'delivery_date'))
        extracted['currency'] = self.detect_currency(str(first_row))
        
        # Extract line items from all rows
        extracted['items'] = self._extract_line_items(order_rows)
        
        # Calculate total
        extracted['order_total'] = self._calculate_total(extracted['items'])
        
        # Extract special instructions
        extracted['special_instructions'] = self._extract_notes(first_row)
        
        # Calculate confidence
        extracted['confidence_score'] = self.calculate_confidence(extracted)
        
        return extracted
    
    def _extract_field(self, row: Dict, field_type: str) -> Any:
        """Extract field using fuzzy column matching"""
        # Try exact match first
        if field_type in row:
            return row[field_type]
        
        # Try variations
        variations = self.field_mappings.get(field_type, [])
        for col_name in row.keys():
            normalized = self.normalize_field_name(col_name)
            if normalized == field_type:
                return row[col_name]
        
        return None
    
    def _group_by_order(self, rows: List[Dict]) -> Dict[str, List[Dict]]:
        """Group CSV rows by order ID"""
        orders = defaultdict(list)
        
        for row in rows:
            order_id = self._extract_field(row, 'order_id')
            if order_id:
                orders[order_id].append(row)
        
        return orders
    
    def _extract_line_items(self, rows: List[Dict]) -> List[Dict[str, Any]]:
        """Extract line items from CSV rows"""
        items = []
        
        for row in rows:
            product_code = self._extract_field(row, 'product_code')
            description = self._extract_field(row, 'description')
            quantity = self._extract_field(row, 'quantity')
            unit_price = self._extract_field(row, 'unit_price')
            
            qty_int = self.parse_quantity(str(quantity)) if quantity else 0
            price_float = self.parse_price(str(unit_price)) if unit_price else 0.0
            
            item = {
                'product_code': product_code or '',
                'description': description or '',
                'quantity': qty_int,
                'unit_price': price_float,
                'total_price': round(qty_int * price_float, 2) if qty_int and price_float else 0.0
            }
            items.append(item)
        
        return items
    
    def _calculate_total(self, items: List[Dict]) -> float:
        """Calculate order total from items"""
        total = sum(item.get('total_price', 0) for item in items)
        return round(total, 2)
    
    def _extract_notes(self, row: Dict) -> str:
        """Extract special instructions from notes column"""
        notes = self._extract_field(row, 'special_instructions')
        return notes.strip() if notes else ''
    
    def _empty_result(self) -> Dict[str, Any]:
        """Return empty result structure"""
        return {
            'order_id': 'UNKNOWN',
            'client_name': 'UNKNOWN',
            'order_date': None,
            'delivery_date': None,
            'items': [],
            'order_total': 0.0,
            'currency': 'USD',
            'special_instructions': '',
            'confidence_score': 0.0
        }
