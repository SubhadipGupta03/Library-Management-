"""
Test script to verify the UML Diagram Generator system
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.preprocessor.srs_preprocessor import SRSPreprocessor
from src.analyzer.syntax_semantic_analyzer import SyntaxSemanticAnalyzer
from src.identifier.uml_component_identifier import UMLComponentIdentifier
from src.classifier.relationship_classifier import RelationshipClassifier
from src.generator.diagram_generator import DiagramGenerator
from src.scoring.confidence_scorer import ConfidenceScorer
from src.hitl.human_in_the_loop import HumanInTheLoop


def test_modules():
    """Test that all modules can be imported and instantiated."""
    print("Testing UML Diagram Generator Modules...\n")
    
    try:
        print("✓ SRSPreprocessor imported successfully")
        preprocessor = SRSPreprocessor()
        print("✓ SRSPreprocessor instantiated successfully")
    except Exception as e:
        print(f"✗ SRSPreprocessor failed: {e}")
        return False
    
    try:
        print("✓ SyntaxSemanticAnalyzer imported successfully")
        analyzer = SyntaxSemanticAnalyzer()
        print("✓ SyntaxSemanticAnalyzer instantiated successfully")
    except Exception as e:
        print(f"✗ SyntaxSemanticAnalyzer failed: {e}")
        return False
    
    try:
        print("✓ UMLComponentIdentifier imported successfully")
        identifier = UMLComponentIdentifier()
        print("✓ UMLComponentIdentifier instantiated successfully")
    except Exception as e:
        print(f"✗ UMLComponentIdentifier failed: {e}")
        return False
    
    try:
        print("✓ RelationshipClassifier imported successfully")
        classifier = RelationshipClassifier()
        print("✓ RelationshipClassifier instantiated successfully")
    except Exception as e:
        print(f"✗ RelationshipClassifier failed: {e}")
        return False
    
    try:
        print("✓ DiagramGenerator imported successfully")
        generator = DiagramGenerator()
        print("✓ DiagramGenerator instantiated successfully")
    except Exception as e:
        print(f"✗ DiagramGenerator failed: {e}")
        return False
    
    try:
        print("✓ ConfidenceScorer imported successfully")
        scorer = ConfidenceScorer()
        print("✓ ConfidenceScorer instantiated successfully")
    except Exception as e:
        print(f"✗ ConfidenceScorer failed: {e}")
        return False
    
    try:
        print("✓ HumanInTheLoop imported successfully")
        hitl = HumanInTheLoop()
        print("✓ HumanInTheLoop instantiated successfully")
    except Exception as e:
        print(f"✗ HumanInTheLoop failed: {e}")
        return False
    
    print("\n" + "="*60)
    print("All modules loaded successfully!")
    print("="*60)
    return True


def test_sample_processing():
    """Test processing a simple text sample."""
    print("\nTesting sample text processing...\n")
    
    sample_text = {
        'raw_text': 'The User can login to the system. The Administrator manages users.',
        'cleaned_text': 'The User can login to the system. The Administrator manages users.',
        'sections': {},
        'tokens': ['user', 'login', 'system', 'administrator', 'manages', 'users'],
        'file_name': 'test.txt',
        'file_path': 'test.txt'
    }
    
    try:
        # Test analyzer
        analyzer = SyntaxSemanticAnalyzer()
        analysis = analyzer.analyze(sample_text)
        print(f"✓ Analysis completed: Found {len(analysis.get('entities', []))} entities")
        
        # Test identifier
        identifier = UMLComponentIdentifier()
        components = identifier.identify_components(analysis)
        print(f"✓ Component identification: Found {len(components.get('classes', []))} classes")
        
        # Test classifier
        classifier = RelationshipClassifier()
        relationships = classifier.classify(components, analysis)
        print(f"✓ Relationship classification completed")
        
        # Test scorer
        scorer = ConfidenceScorer()
        scored_components = scorer.score_components(components)
        print(f"✓ Confidence scoring completed")
        
        print("\n" + "="*60)
        print("Sample processing test passed!")
        print("="*60)
        return True
        
    except Exception as e:
        print(f"\n✗ Sample processing failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    print("="*60)
    print("UML Diagram Generator - Module Test")
    print("="*60)
    print()
    
    success = test_modules()
    
    if success:
        success = test_sample_processing()
    
    if success:
        print("\n🎉 All tests passed! System is ready to use.")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Download spaCy model: python -m spacy download en_core_web_sm")
        print("3. Run the system: python main.py examples/sample_srs.txt")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        sys.exit(1)
