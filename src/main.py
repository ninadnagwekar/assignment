"""
Main processing pipeline for purchase order document processing
"""

import json
import argparse
import sys
from pathlib import Path
from typing import Dict, Any

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from parsers import PDFParser, ExcelParser, WordParser, CSVParser
from transformers import DataTransformer
from validators import SchemaValidator


class OrderProcessingPipeline:
    """Main pipeline for processing purchase orders"""
    
    def __init__(self):
        self.parsers = {
            'pdf': PDFParser(),
            'excel': ExcelParser(),
            'word': WordParser(),
            'csv': CSVParser()
        }
        self.transformer = DataTransformer()
        self.validator = SchemaValidator()
    
    def process_document(self, file_path: str, format_type: str = None, verbose: bool = False) -> Dict[str, Any]:
        """
        Process a single document through the complete pipeline
        
        Args:
            file_path: Path to input document
            format_type: Document format (pdf, excel, word, csv) or None to auto-detect
            verbose: Print detailed processing information
            
        Returns:
            Processed and validated order data
        """
        if verbose:
            print(f"\n{'='*80}")
            print(f"Processing: {file_path}")
            print(f"{'='*80}\n")
        
        # Auto-detect format if not specified
        if not format_type:
            format_type = self._detect_format(file_path)
        
        if format_type not in self.parsers:
            raise ValueError(f"Unsupported format: {format_type}")
        
        # Step 1: Parse document
        if verbose:
            print(f"[1/4] Parsing document (format: {format_type})...")
        
        parser = self.parsers[format_type]
        extracted_data = parser.parse(file_path)
        
        if verbose:
            print(f"  ✓ Extracted {len(extracted_data.get('items', []))} items")
            print(f"  ✓ Confidence score: {extracted_data.get('confidence_score', 0):.2f}")
        
        # Step 2: Transform to standard schema
        if verbose:
            print(f"\n[2/4] Transforming to standard schema...")
        
        standardized_data = self.transformer.transform(extracted_data)
        
        if verbose:
            print(f"  ✓ Order ID: {standardized_data['order_id']}")
            print(f"  ✓ Client: {standardized_data['client_name']}")
            print(f"  ✓ Total: {standardized_data['currency']} {standardized_data['order_total']:.2f}")
        
        # Step 3: Validate
        if verbose:
            print(f"\n[3/4] Validating output...")
        
        is_valid, errors = self.validator.validate(standardized_data)
        
        if verbose:
            if is_valid:
                print(f"  ✓ Validation passed")
            else:
                print(f"  ✗ Validation failed:")
                for error in errors:
                    print(f"    - {error}")
        
        # Step 4: Enrich and finalize
        if verbose:
            print(f"\n[4/4] Enriching data...")
        
        final_data = self.transformer.enrich_data(standardized_data)
        
        if verbose:
            requires_review = final_data['_metadata']['requires_review']
            quality = final_data['_metadata']['data_quality']
            print(f"  ✓ Data quality: {quality}")
            print(f"  ✓ Requires review: {'Yes' if requires_review else 'No'}")
        
        # Add validation results
        final_data['_validation'] = {
            'is_valid': is_valid,
            'errors': errors
        }
        
        return final_data
    
    def _detect_format(self, file_path: str) -> str:
        """Auto-detect document format from file extension"""
        extension = Path(file_path).suffix.lower()
        
        format_map = {
            '.pdf': 'pdf',
            '.txt': 'pdf',  # For POC, text files simulate PDFs
            '.xlsx': 'excel',
            '.xls': 'excel',
            '.json': 'excel',  # For POC, JSON simulates Excel
            '.docx': 'word',
            '.doc': 'word',
            '.csv': 'csv'
        }
        
        return format_map.get(extension, 'pdf')
    
    def process_batch(self, input_dir: str, output_dir: str, verbose: bool = False):
        """
        Process all documents in a directory
        
        Args:
            input_dir: Directory containing input documents
            output_dir: Directory for output JSON files
            verbose: Print detailed processing information
        """
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Get all processable files
        extensions = ['.pdf', '.txt', '.xlsx', '.xls', '.json', '.docx', '.doc', '.csv']
        files = [f for f in input_path.iterdir() if f.suffix.lower() in extensions]
        
        print(f"\nProcessing {len(files)} documents from {input_dir}...")
        print(f"Output will be saved to {output_dir}\n")
        
        results = []
        
        for file in files:
            try:
                result = self.process_document(str(file), verbose=verbose)
                
                # Save to output directory
                output_file = output_path / f"{file.stem}_output.json"
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(result, f, indent=2)
                
                results.append({
                    'file': file.name,
                    'status': 'success',
                    'output': str(output_file),
                    'confidence': result['confidence_score'],
                    'valid': result['_validation']['is_valid']
                })
                
                print(f"✓ {file.name} -> {output_file.name}")
                
            except Exception as e:
                results.append({
                    'file': file.name,
                    'status': 'error',
                    'error': str(e)
                })
                print(f"✗ {file.name}: {str(e)}")
        
        # Print summary
        print(f"\n{'='*80}")
        print("PROCESSING SUMMARY")
        print(f"{'='*80}")
        
        success_count = sum(1 for r in results if r['status'] == 'success')
        error_count = len(results) - success_count
        
        print(f"Total: {len(results)} | Success: {success_count} | Errors: {error_count}")
        
        if success_count > 0:
            avg_confidence = sum(r.get('confidence', 0) for r in results if r['status'] == 'success') / success_count
            valid_count = sum(1 for r in results if r.get('valid', False))
            print(f"Average confidence: {avg_confidence:.2f}")
            print(f"Valid outputs: {valid_count}/{success_count}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='AI-Powered Purchase Order Processing System'
    )
    
    parser.add_argument(
        '--input',
        type=str,
        help='Input file or directory to process'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='output',
        help='Output directory for processed files (default: output)'
    )
    
    parser.add_argument(
        '--format',
        type=str,
        choices=['pdf', 'excel', 'word', 'csv'],
        help='Document format (auto-detect if not specified)'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Print detailed processing information'
    )
    
    args = parser.parse_args()
    
    pipeline = OrderProcessingPipeline()
    
    # If no input specified, process sample_data directory
    input_path = args.input or 'sample_data'
    
    if Path(input_path).is_file():
        # Process single file
        result = pipeline.process_document(input_path, args.format, args.verbose)
        
        # Save to output directory
        output_dir = Path(args.output)
        output_dir.mkdir(exist_ok=True)
        output_file = output_dir / f"{Path(input_path).stem}_output.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)
        
        print(f"\n✓ Output saved to: {output_file}")
        
    else:
        # Process directory
        pipeline.process_batch(input_path, args.output, args.verbose)


if __name__ == '__main__':
    main()
