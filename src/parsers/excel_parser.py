"""
Parser for Excel workbook documents (simulated with JSON for POC)
"""

import json
from typing import Dict, List, Any
from .base_parser import BaseParser


class ExcelParser(BaseParser):
    """Parser for Excel workbooks with multi-sheet structure"""
    
    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        Parse Excel workbook (simulated with JSON file for POC)
        
        Args:
            file_path: Path to the Excel file (or JSON file for POC)
            
        Returns:
            Dictionary containing extracted data
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        extracted = {}
        
        # Extract from Order_Info sheet
        if 'Order_Info' in data:
            order_info = data['Order_Info']
            extracted['order_id'] = self._extract_field(order_info, 'order_id')
            extracted['client_name'] = self._extract_field(order_info, 'client_name')
            extracted['order_date'] = self.parse_date(self._extract_field(order_info, 'order_date'))
            extracted['delivery_date'] = self.parse_date(self._extract_field(order_info, 'delivery_date'))
        
        # Extract line items from Line_Items sheet
        if 'Line_Items' in data:
            extracted['items'] = self._extract_line_items(data['Line_Items'])
        
        # Extract special instructions from Notes sheet
        if 'Notes' in data:
            notes_data = data['Notes']
            extracted['special_instructions'] = self._extract_notes(notes_data)
        
        # Calculate total and currency
        extracted['order_total'] = self._calculate_total(extracted.get('items', []))
        extracted['currency'] = 'USD'  # Default for Excel data
        
        # Calculate confidence
        extracted['confidence_score'] = self.calculate_confidence(extracted)
        
        return extracted
    
    def _extract_field(self, data: Dict, field_type: str) -> Any:
        """Extract field using fuzzy matching"""
        if not data:
            return None
        
        # Try exact match first
        if field_type in data:
            return data[field_type]
        
        # Try variations
        variations = self.field_mappings.get(field_type, [])
        for key in data.keys():
            normalized = self.normalize_field_name(key)
            if normalized == field_type:
                return data[key]
        
        return None
    
    def _extract_line_items(self, items_data: List[Dict]) -> List[Dict[str, Any]]:
        """Extract and normalize line items"""
        items = []
        
        for row in items_data:
            item = {
                'product_code': self._extract_field(row, 'product_code') or '',
                'description': self._extract_field(row, 'description') or '',
                'quantity': self.parse_quantity(str(self._extract_field(row, 'quantity') or 0)),
                'unit_price': self.parse_price(str(self._extract_field(row, 'unit_price') or 0)),
            }
            
            # Calculate total price
            if item['quantity'] and item['unit_price']:
                item['total_price'] = round(item['quantity'] * item['unit_price'], 2)
            else:
                item['total_price'] = 0.0
            
            items.append(item)
        
        return items
    
    def _extract_notes(self, notes_data: Dict) -> str:
        """Extract special instructions from notes"""
        notes = []
        
        if 'Special_Requirements' in notes_data:
            notes.append(notes_data['Special_Requirements'])
        
        if 'Delivery_Instructions' in notes_data:
            notes.append(notes_data['Delivery_Instructions'])
        
        return ' | '.join(notes) if notes else ''
    
    def _calculate_total(self, items: List[Dict]) -> float:
        """Calculate order total from items"""
        total = sum(item.get('total_price', 0) for item in items)
        return round(total, 2)
