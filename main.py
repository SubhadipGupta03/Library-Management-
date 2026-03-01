"""
AI-Based Automated UML Diagram Generator
Main Entry Point
"""

import sys
import argparse
from pathlib import Path
from src.preprocessor.srs_preprocessor import SRSPreprocessor
from src.analyzer.syntax_semantic_analyzer import SyntaxSemanticAnalyzer
from src.identifier.uml_component_identifier import UMLComponentIdentifier
from src.classifier.relationship_classifier import RelationshipClassifier
from src.generator.diagram_generator import DiagramGenerator
from src.scoring.confidence_scorer import ConfidenceScorer
from src.hitl.human_in_the_loop import HumanInTheLoop
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class UMLDiagramGeneratorPipeline:
    """Main pipeline for UML diagram generation from SRS documents."""
    
    def __init__(self, config=None):
        """Initialize the UML diagram generation pipeline."""
        self.config = config or {}
        self.preprocessor = SRSPreprocessor()
        self.analyzer = SyntaxSemanticAnalyzer()
        self.identifier = UMLComponentIdentifier()
        self.classifier = RelationshipClassifier()
        self.generator = DiagramGenerator()
        self.scorer = ConfidenceScorer()
        self.hitl = HumanInTheLoop()
        
    def process(self, srs_file_path, output_dir, enable_hitl=True):
        """
        Process an SRS document and generate UML diagrams.
        
        Args:
            srs_file_path: Path to the SRS document
            output_dir: Directory to save generated diagrams
            enable_hitl: Enable human-in-the-loop corrections
            
        Returns:
            Dictionary containing generated diagrams and metadata
        """
        try:
            logger.info(f"Starting UML diagram generation for: {srs_file_path}")
            
            # Step 1: Preprocess SRS document
            logger.info("Step 1: Preprocessing SRS document...")
            preprocessed_text = self.preprocessor.preprocess(srs_file_path)
            
            # Step 2: Syntactic and Semantic Analysis
            logger.info("Step 2: Performing syntactic and semantic analysis...")
            analysis_result = self.analyzer.analyze(preprocessed_text)
            
            # Step 3: Identify UML components
            logger.info("Step 3: Identifying UML components...")
            uml_components = self.identifier.identify_components(analysis_result)
            
            # Step 4: Classify relationships
            logger.info("Step 4: Classifying relationships...")
            relationships = self.classifier.classify(uml_components, analysis_result)
            
            # Step 5: Calculate confidence scores
            logger.info("Step 5: Calculating confidence scores...")
            scored_components = self.scorer.score_components(uml_components)
            scored_relationships = self.scorer.score_relationships(relationships)
            
            # Step 6: Human-in-the-loop corrections (if enabled)
            if enable_hitl:
                logger.info("Step 6: Requesting human verification...")
                scored_components, scored_relationships = self.hitl.review_and_correct(
                    scored_components,
                    scored_relationships
                )
            
            # Step 7: Generate UML diagrams
            logger.info("Step 7: Generating UML diagrams...")
            diagrams = self.generator.generate_all_diagrams(
                scored_components,
                scored_relationships,
                output_dir
            )
            
            logger.info("UML diagram generation completed successfully!")
            
            return {
                'success': True,
                'diagrams': diagrams,
                'components': scored_components,
                'relationships': scored_relationships,
                'output_dir': output_dir
            }
            
        except Exception as e:
            logger.error(f"Error during UML generation: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }


def main():
    """Main function to run the UML diagram generator."""
    parser = argparse.ArgumentParser(
        description='AI-Based Automated UML Diagram Generator'
    )
    parser.add_argument(
        'srs_file',
        type=str,
        help='Path to the SRS document'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        default='./output',
        help='Output directory for generated diagrams'
    )
    parser.add_argument(
        '--no-hitl',
        action='store_true',
        help='Disable human-in-the-loop corrections'
    )
    parser.add_argument(
        '--config',
        type=str,
        help='Path to configuration file'
    )
    
    args = parser.parse_args()
    
    # Validate input file
    if not Path(args.srs_file).exists():
        logger.error(f"SRS file not found: {args.srs_file}")
        sys.exit(1)
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Initialize pipeline
    pipeline = UMLDiagramGeneratorPipeline()
    
    # Process SRS document
    result = pipeline.process(
        args.srs_file,
        str(output_dir),
        enable_hitl=not args.no_hitl
    )
    
    if result['success']:
        print(f"\n✓ UML diagrams generated successfully!")
        print(f"Output directory: {result['output_dir']}")
        print(f"\nGenerated diagrams:")
        for diagram_type, diagram_path in result['diagrams'].items():
            print(f"  - {diagram_type}: {diagram_path}")
    else:
        print(f"\n✗ Error: {result['error']}")
        sys.exit(1)


if __name__ == '__main__':
    main()
