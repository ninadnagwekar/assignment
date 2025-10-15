"""
Configuration settings for the Purchase Order Processing System
"""

# Field name mappings for different clients
FIELD_MAPPINGS = {
    'order_id': [
        'order_id', 'order#', 'purchase_order', 'po', 'po#', 'order_number', 
        'order_no', 'po_number', 'purchase_order_number', 'order number'
    ],
    'client_name': [
        'client_name', 'client', 'customer', 'customer_name', 'company', 
        'company_name', 'vendor', 'supplier'
    ],
    'order_date': [
        'order_date', 'date', 'order_created', 'created_date', 'po_date',
        'purchase_date', 'date_created'
    ],
    'delivery_date': [
        'delivery_date', 'delivery_required', 'needed_by', 'ship_date',
        'required_date', 'due_date', 'delivery_deadline', 'need by'
    ],
    'product_code': [
        'product_code', 'item_code', 'sku', 'item_sku', 'product_id',
        'item_id', 'part_number', 'product number'
    ],
    'description': [
        'description', 'item_desc', 'product_name', 'item_description',
        'product_description', 'item', 'product', 'item name'
    ],
    'quantity': [
        'quantity', 'qty', 'order_qty', 'qty_ordered', 'amount',
        'quantity_needed', 'units', 'pieces', 'qty ordered'
    ],
    'unit_price': [
        'unit_price', 'price_each', 'price', 'cost', 'unit_cost',
        'price_per_unit', 'each', 'expected price', 'expected_price'
    ],
    'total_price': [
        'total_price', 'total', 'line_total', 'amount', 'extended_price',
        'total_amount'
    ],
    'special_instructions': [
        'special_instructions', 'notes', 'special_notes', 'comments',
        'special_requirements', 'delivery_instructions', 'instructions',
        'special notes'
    ]
}

# Date format patterns
DATE_FORMATS = [
    '%Y-%m-%d',
    '%m/%d/%Y',
    '%d/%m/%Y',
    '%B %d, %Y',
    '%b %d, %Y',
    '%Y/%m/%d',
    '%m-%d-%Y',
    '%d-%m-%Y',
]

# Currency symbols
CURRENCY_SYMBOLS = {
    '$': 'USD',
    '€': 'EUR',
    '£': 'GBP',
    '¥': 'JPY',
}

# Confidence score thresholds
CONFIDENCE_THRESHOLD_HIGH = 0.9
CONFIDENCE_THRESHOLD_MEDIUM = 0.7
CONFIDENCE_THRESHOLD_LOW = 0.5

# Processing settings
DEFAULT_CURRENCY = 'USD'
REQUIRE_HUMAN_REVIEW_THRESHOLD = 0.7
