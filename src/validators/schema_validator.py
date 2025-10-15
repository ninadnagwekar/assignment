"""
JSON schema validation for standardized output
"""

from typing import Dict, List, Any, Tuple
from jsonschema import validate, ValidationError, Draft7Validator


class SchemaValidator:
    """Validate output against target JSON schema"""
    
    def __init__(self):
        self.schema = {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "required": ["order_id", "client_name", "order_date", "items", "order_total", "currency", "confidence_score"],
            "properties": {
                "order_id": {
                    "type": "string",
                    "minLength": 1
                },
                "client_name": {
                    "type": "string",
                    "minLength": 1
                },
                "order_date": {
                    "type": ["string", "null"],
                    "pattern": "^\\d{4}-\\d{2}-\\d{2}$|^$",
                    "description": "Date in YYYY-MM-DD format"
                },
                "delivery_date": {
                    "type": ["string", "null"],
                    "pattern": "^\\d{4}-\\d{2}-\\d{2}$|^$",
                    "description": "Date in YYYY-MM-DD format"
                },
                "items": {
                    "type": "array",
                    "minItems": 0,
                    "items": {
                        "type": "object",
                        "required": ["product_code", "description", "quantity", "unit_price", "total_price"],
                        "properties": {
                            "product_code": {
                                "type": "string"
                            },
                            "description": {
                                "type": "string"
                            },
                            "quantity": {
                                "type": "integer",
                                "minimum": 0
                            },
                            "unit_price": {
                                "type": "number",
                                "minimum": 0
                            },
                            "total_price": {
                                "type": "number",
                                "minimum": 0
                            }
                        }
                    }
                },
                "order_total": {
                    "type": "number",
                    "minimum": 0
                },
                "currency": {
                    "type": "string",
                    "pattern": "^[A-Z]{3}$",
                    "description": "ISO 4217 currency code"
                },
                "special_instructions": {
                    "type": "string"
                },
                "confidence_score": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1
                }
            }
        }
    
    def validate(self, data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate data against schema
        
        Args:
            data: Data to validate
            
        Returns:
            Tuple of (is_valid, list of error messages)
        """
        errors = []
        
        try:
            validate(instance=data, schema=self.schema)
            
            # Additional business logic validation
            business_errors = self._validate_business_rules(data)
            if business_errors:
                errors.extend(business_errors)
                return False, errors
            
            return True, []
        
        except ValidationError as e:
            errors.append(f"Schema validation error: {e.message}")
            return False, errors
    
    def _validate_business_rules(self, data: Dict[str, Any]) -> List[str]:
        """Validate business logic rules"""
        errors = []
        
        # Check if order total matches sum of item totals
        if data.get('items'):
            calculated_total = sum(item.get('total_price', 0) for item in data['items'])
            declared_total = data.get('order_total', 0)
            
            # Allow for small rounding differences
            if abs(calculated_total - declared_total) > 0.02:
                errors.append(
                    f"Order total mismatch: declared={declared_total}, "
                    f"calculated={calculated_total}"
                )
        
        # Check if each item's total matches quantity * unit_price
        for idx, item in enumerate(data.get('items', [])):
            calculated = item.get('quantity', 0) * item.get('unit_price', 0)
            declared = item.get('total_price', 0)
            
            if abs(calculated - declared) > 0.02:
                errors.append(
                    f"Item {idx + 1} total mismatch: {declared} != {item['quantity']} x {item['unit_price']}"
                )
        
        # Check confidence score threshold
        if data.get('confidence_score', 0) < 0.5:
            errors.append(
                f"Low confidence score: {data['confidence_score']} - requires human review"
            )
        
        return errors
    
    def get_validation_report(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get detailed validation report
        
        Args:
            data: Data to validate
            
        Returns:
            Validation report dictionary
        """
        is_valid, errors = self.validate(data)
        
        report = {
            'is_valid': is_valid,
            'errors': errors,
            'warnings': [],
            'statistics': {
                'order_id': data.get('order_id'),
                'item_count': len(data.get('items', [])),
                'order_total': data.get('order_total'),
                'confidence_score': data.get('confidence_score')
            }
        }
        
        # Add warnings for missing optional fields
        if not data.get('delivery_date'):
            report['warnings'].append('Delivery date not specified')
        
        if not data.get('special_instructions'):
            report['warnings'].append('No special instructions provided')
        
        return report
