"""
Data transformation engine to standardize extracted data
"""

from typing import Dict, List, Any, Optional
from datetime import datetime


class DataTransformer:
    """Transform extracted data to standardized JSON schema"""
    
    def transform(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform extracted data to standard schema
        
        Args:
            extracted_data: Raw extracted data from parser
            
        Returns:
            Standardized JSON object
        """
        transformed = {
            'order_id': self._clean_string(extracted_data.get('order_id', 'UNKNOWN')),
            'client_name': self._clean_string(extracted_data.get('client_name', 'UNKNOWN')),
            'order_date': self._format_date(extracted_data.get('order_date')),
            'delivery_date': self._format_date(extracted_data.get('delivery_date')),
            'items': self._transform_items(extracted_data.get('items', [])),
            'order_total': self._format_price(extracted_data.get('order_total', 0)),
            'currency': extracted_data.get('currency', 'USD'),
            'special_instructions': self._clean_string(extracted_data.get('special_instructions', '')),
            'confidence_score': round(extracted_data.get('confidence_score', 0.0), 2)
        }
        
        # Recalculate order total if missing
        if not transformed['order_total'] and transformed['items']:
            transformed['order_total'] = sum(
                item.get('total_price', 0) for item in transformed['items']
            )
            transformed['order_total'] = round(transformed['order_total'], 2)
        
        return transformed
    
    def _transform_items(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Transform line items to standard format"""
        transformed_items = []
        
        for item in items:
            transformed_item = {
                'product_code': self._clean_string(item.get('product_code', '')),
                'description': self._clean_string(item.get('description', '')),
                'quantity': int(item.get('quantity', 0)),
                'unit_price': self._format_price(item.get('unit_price', 0)),
                'total_price': self._format_price(item.get('total_price', 0))
            }
            
            # Calculate total_price if missing
            if not transformed_item['total_price']:
                transformed_item['total_price'] = round(
                    transformed_item['quantity'] * transformed_item['unit_price'], 2
                )
            
            transformed_items.append(transformed_item)
        
        return transformed_items
    
    def _clean_string(self, value: Any) -> str:
        """Clean and normalize string values"""
        if value is None:
            return ''
        
        return str(value).strip()
    
    def _format_date(self, date_value: Any) -> Optional[str]:
        """Format date to YYYY-MM-DD"""
        if not date_value:
            return None
        
        # Already in correct format
        if isinstance(date_value, str) and len(date_value) == 10 and date_value.count('-') == 2:
            return date_value
        
        return str(date_value)
    
    def _format_price(self, value: Any) -> float:
        """Format price to 2 decimal places"""
        if value is None:
            return 0.0
        
        try:
            return round(float(value), 2)
        except (ValueError, TypeError):
            return 0.0
    
    def enrich_data(self, transformed_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enrich transformed data with additional metadata
        
        Args:
            transformed_data: Standardized data
            
        Returns:
            Enriched data with metadata
        """
        enriched = transformed_data.copy()
        
        # Add processing metadata
        enriched['_metadata'] = {
            'processed_at': datetime.utcnow().isoformat(),
            'schema_version': '1.0',
            'requires_review': transformed_data['confidence_score'] < 0.7,
            'item_count': len(transformed_data['items']),
            'data_quality': self._assess_quality(transformed_data)
        }
        
        return enriched
    
    def _assess_quality(self, data: Dict[str, Any]) -> str:
        """Assess overall data quality"""
        score = data.get('confidence_score', 0)
        
        if score >= 0.9:
            return 'excellent'
        elif score >= 0.7:
            return 'good'
        elif score >= 0.5:
            return 'fair'
        else:
            return 'poor'
