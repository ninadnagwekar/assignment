"""
Unit tests for document parsers
"""

import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from parsers import PDFParser, ExcelParser, WordParser, CSVParser


def test_pdf_parser():
    """Test PDF parser with TechCorp sample"""
    parser = PDFParser()
    result = parser.parse('sample_data/client_a_techcorp.txt')
    
    assert result['order_id'] == 'PO-2024-1247'
    assert result['client_name'] == 'TechCorp Solutions'
    assert result['order_date'] == '2024-03-15'
    assert len(result['items']) == 2
    assert result['order_total'] == 2375.00
    assert result['confidence_score'] > 0.7
    print("✓ PDF Parser test passed")


def test_excel_parser():
    """Test Excel parser with Global Manufacturing sample"""
    parser = ExcelParser()
    result = parser.parse('sample_data/client_b_global_mfg.json')
    
    assert result['order_id'] == 'GMI-2024-0892'
    assert result['client_name'] == 'Global Manufacturing Inc'
    assert len(result['items']) == 3
    assert result['confidence_score'] > 0.7
    print("✓ Excel Parser test passed")


def test_word_parser():
    """Test Word parser with Regional Distributors sample"""
    parser = WordParser()
    result = parser.parse('sample_data/client_c_regional.txt')
    
    assert result['order_id'] == 'RD-240815-A'
    assert result['client_name'] == 'Regional Distributors'
    assert len(result['items']) == 2
    assert result['items'][0]['description'] == 'Industrial Pump Model X200'
    assert result['confidence_score'] > 0.6
    print("✓ Word Parser test passed")


def test_csv_parser():
    """Test CSV parser with Supply Chain Partners sample"""
    parser = CSVParser()
    result = parser.parse('sample_data/client_d_supply_chain.csv')
    
    assert result['order_id'] == 'SCP-2024-0445'
    assert result['client_name'] == 'Supply Chain Partners'
    assert len(result['items']) == 2
    assert result['confidence_score'] > 0.7
    print("✓ CSV Parser test passed")


def run_all_tests():
    """Run all parser tests"""
    print("\n" + "="*80)
    print("Running Parser Tests")
    print("="*80 + "\n")
    
    try:
        test_pdf_parser()
        test_excel_parser()
        test_word_parser()
        test_csv_parser()
        
        print("\n" + "="*80)
        print("All tests passed! ✓")
        print("="*80 + "\n")
        
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        raise
    except Exception as e:
        print(f"\n✗ Error: {e}")
        raise


if __name__ == '__main__':
    run_all_tests()
