"""
Relationship Classifier
Classifies relationships between UML components (association, aggregation, composition, inheritance).
"""

from typing import Dict, List, Tuple
from collections import defaultdict
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class RelationshipClassifier:
    """Classifies relationships between UML components."""
    
    def __init__(self):
        """Initialize the relationship classifier."""
        self.relationship_types = {
            'association': {
                'keywords': ['uses', 'interacts', 'communicates', 'sends', 'receives', 'calls'],
                'strength': 1
            },
            'aggregation': {
                'keywords': ['has', 'contains', 'includes', 'holds', 'owns'],
                'strength': 2
            },
            'composition': {
                'keywords': ['consists of', 'composed of', 'made up of', 'comprises'],
                'strength': 3
            },
            'inheritance': {
                'keywords': ['is a', 'extends', 'inherits', 'derived from', 'specializes', 'subclass'],
                'strength': 4
            },
            'dependency': {
                'keywords': ['depends on', 'requires', 'needs', 'relies on'],
                'strength': 1
            },
            'realization': {
                'keywords': ['implements', 'realizes', 'fulfills'],
                'strength': 3
            }
        }
    
    def classify(self, uml_components: Dict, analysis_result: Dict) -> Dict:
        """
        Classify relationships between UML components.
        
        Args:
            uml_components: Output from UMLComponentIdentifier
            analysis_result: Output from SyntaxSemanticAnalyzer
            
        Returns:
            Dictionary containing classified relationships
        """
        logger.info("Classifying relationships...")
        
        # Extract relationships from different sources
        class_relationships = self._classify_class_relationships(
            uml_components.get('classes', []),
            analysis_result
        )
        
        use_case_relationships = self._classify_use_case_relationships(
            uml_components.get('actors', []),
            uml_components.get('use_cases', []),
            analysis_result
        )
        
        interface_relationships = self._classify_interface_relationships(
            uml_components.get('classes', []),
            uml_components.get('interfaces', []),
            analysis_result
        )
        
        # Merge all relationships
        all_relationships = {
            'class_relationships': class_relationships,
            'use_case_relationships': use_case_relationships,
            'interface_relationships': interface_relationships,
            'metadata': {
                'total_class_relationships': len(class_relationships),
                'total_use_case_relationships': len(use_case_relationships),
                'total_interface_relationships': len(interface_relationships)
            }
        }
        
        logger.info(f"Classified {len(class_relationships)} class relationships, "
                   f"{len(use_case_relationships)} use case relationships")
        
        return all_relationships
    
    def _classify_class_relationships(self, classes: List[Dict], analysis_result: Dict) -> List[Dict]:
        """Classify relationships between classes."""
        relationships = []
        relationship_map = analysis_result.get('relationships', [])
        
        # Process extracted relationships
        for rel in relationship_map:
            source = rel['source']
            target = rel['target']
            rel_type = rel['type']
            
            # Find matching classes
            source_class = self._find_class_by_name(classes, source)
            target_class = self._find_class_by_name(classes, target)
            
            if source_class and target_class:
                relationship = {
                    'source': source_class['name'],
                    'target': target_class['name'],
                    'type': rel_type,
                    'multiplicity': self._infer_multiplicity(rel),
                    'label': self._generate_relationship_label(rel),
                    'context': rel.get('context', '')
                }
                relationships.append(relationship)
        
        # Infer relationships from class structure
        for i, class1 in enumerate(classes):
            for class2 in classes[i+1:]:
                inferred_rel = self._infer_relationship_from_classes(class1, class2, analysis_result)
                if inferred_rel:
                    relationships.append(inferred_rel)
        
        return relationships
    
    def _classify_use_case_relationships(self, actors: List[Dict], use_cases: List[Dict], 
                                        analysis_result: Dict) -> List[Dict]:
        """Classify relationships between actors and use cases."""
        relationships = []
        
        # Link actors to use cases based on context
        for actor in actors:
            actor_name_lower = actor['name'].lower()
            
            for use_case in use_cases:
                # Check if actor is mentioned in use case context
                uc_context = use_case.get('description', '').lower()
                uc_name = use_case['name'].lower()
                
                if actor_name_lower in uc_context or actor_name_lower in uc_name:
                    relationships.append({
                        'source': actor['name'],
                        'target': use_case['name'],
                        'type': 'association',
                        'stereotype': '<<participate>>',
                        'context': use_case.get('description', '')
                    })
        
        # Find include and extend relationships between use cases
        for i, uc1 in enumerate(use_cases):
            for uc2 in use_cases[i+1:]:
                # Check for include relationships
                if 'include' in uc1.get('description', '').lower():
                    if uc2['name'].lower() in uc1.get('description', '').lower():
                        relationships.append({
                            'source': uc1['name'],
                            'target': uc2['name'],
                            'type': 'include',
                            'stereotype': '<<include>>',
                            'context': uc1.get('description', '')
                        })
                
                # Check for extend relationships
                if 'extend' in uc1.get('description', '').lower():
                    if uc2['name'].lower() in uc1.get('description', '').lower():
                        relationships.append({
                            'source': uc1['name'],
                            'target': uc2['name'],
                            'type': 'extend',
                            'stereotype': '<<extend>>',
                            'context': uc1.get('description', '')
                        })
        
        return relationships
    
    def _classify_interface_relationships(self, classes: List[Dict], interfaces: List[Dict],
                                         analysis_result: Dict) -> List[Dict]:
        """Classify relationships between classes and interfaces."""
        relationships = []
        
        for interface in interfaces:
            interface_name_lower = interface['name'].lower()
            
            for cls in classes:
                class_name_lower = cls['name'].lower()
                class_context = cls.get('context', '').lower()
                
                # Check if class implements interface
                if ('implement' in class_context and interface_name_lower in class_context) or \
                   (interface_name_lower.replace('interface', '') in class_name_lower):
                    relationships.append({
                        'source': cls['name'],
                        'target': interface['name'],
                        'type': 'realization',
                        'stereotype': '<<realize>>',
                        'context': cls.get('context', '')
                    })
        
        return relationships
    
    def _find_class_by_name(self, classes: List[Dict], name: str) -> Dict:
        """Find a class by name (case-insensitive partial match)."""
        name_lower = name.lower()
        
        for cls in classes:
            if name_lower in cls['name'].lower() or cls['name'].lower() in name_lower:
                return cls
        
        return None
    
    def _infer_relationship_from_classes(self, class1: Dict, class2: Dict, 
                                         analysis_result: Dict) -> Dict:
        """Infer relationship between two classes based on their structure."""
        # Check if one class has an attribute referencing another
        for attr in class1.get('attributes', []):
            attr_name = attr['name'].lower()
            attr_type = attr.get('type', '').lower()
            
            if class2['name'].lower() in attr_name or class2['name'].lower() in attr_type:
                return {
                    'source': class1['name'],
                    'target': class2['name'],
                    'type': 'association',
                    'multiplicity': '1..*',
                    'label': 'has',
                    'context': f"{class1['name']} has {class2['name']}"
                }
        
        # Check for similar methods suggesting interaction
        class1_methods = {m['name'] for m in class1.get('methods', [])}
        class2_methods = {m['name'] for m in class2.get('methods', [])}
        
        common_methods = class1_methods.intersection(class2_methods)
        if len(common_methods) >= 2:
            return {
                'source': class1['name'],
                'target': class2['name'],
                'type': 'association',
                'multiplicity': '1..1',
                'label': 'interacts',
                'context': f"Common methods: {', '.join(common_methods)}"
            }
        
        return None
    
    def _infer_multiplicity(self, relationship: Dict) -> str:
        """Infer multiplicity for a relationship."""
        context = relationship.get('context', '').lower()
        
        # Check for plural indicators
        if any(word in context for word in ['multiple', 'many', 'several', 'all']):
            return '1..*'
        elif any(word in context for word in ['one', 'single', 'unique']):
            return '1..1'
        elif any(word in context for word in ['optional', 'may', 'can']):
            return '0..1'
        else:
            return '1..*'  # Default
    
    def _generate_relationship_label(self, relationship: Dict) -> str:
        """Generate a label for the relationship."""
        indicator = relationship.get('indicator', '')
        if indicator:
            return indicator
        
        rel_type = relationship.get('type', '')
        type_labels = {
            'association': 'uses',
            'aggregation': 'has',
            'composition': 'contains',
            'inheritance': 'is-a',
            'dependency': 'depends on',
            'realization': 'implements'
        }
        
        return type_labels.get(rel_type, 'relates to')
