"""
Confidence Scorer
Calculates confidence scores for generated UML components and relationships.
"""

from typing import Dict, List
import math
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class ConfidenceScorer:
    """Calculates confidence scores for UML components."""
    
    def __init__(self):
        """Initialize the confidence scorer."""
        self.weights = {
            'context_length': 0.15,
            'keyword_match': 0.25,
            'structure_completeness': 0.30,
            'relationship_consistency': 0.20,
            'naming_convention': 0.10
        }
    
    def score_components(self, components: Dict) -> Dict:
        """
        Calculate confidence scores for all components.
        
        Args:
            components: Dictionary of UML components
            
        Returns:
            Components with added confidence scores
        """
        logger.info("Calculating component confidence scores...")
        
        scored_components = components.copy()
        
        # Score classes
        if 'classes' in components:
            scored_components['classes'] = [
                self._score_class(cls) for cls in components['classes']
            ]
        
        # Score interfaces
        if 'interfaces' in components:
            scored_components['interfaces'] = [
                self._score_interface(interface) for interface in components['interfaces']
            ]
        
        # Score actors
        if 'actors' in components:
            scored_components['actors'] = [
                self._score_actor(actor) for actor in components['actors']
            ]
        
        # Score use cases
        if 'use_cases' in components:
            scored_components['use_cases'] = [
                self._score_use_case(uc) for uc in components['use_cases']
            ]
        
        return scored_components
    
    def score_relationships(self, relationships: Dict) -> Dict:
        """
        Calculate confidence scores for relationships.
        
        Args:
            relationships: Dictionary of relationships
            
        Returns:
            Relationships with added confidence scores
        """
        logger.info("Calculating relationship confidence scores...")
        
        scored_relationships = relationships.copy()
        
        # Score class relationships
        if 'class_relationships' in relationships:
            scored_relationships['class_relationships'] = [
                self._score_relationship(rel) for rel in relationships['class_relationships']
            ]
        
        # Score use case relationships
        if 'use_case_relationships' in relationships:
            scored_relationships['use_case_relationships'] = [
                self._score_relationship(rel) for rel in relationships['use_case_relationships']
            ]
        
        # Score interface relationships
        if 'interface_relationships' in relationships:
            scored_relationships['interface_relationships'] = [
                self._score_relationship(rel) for rel in relationships['interface_relationships']
            ]
        
        return scored_relationships
    
    def _score_class(self, cls: Dict) -> Dict:
        """Calculate confidence score for a class."""
        scores = {}
        
        # Context length score (more context = higher confidence)
        context = cls.get('context', '')
        scores['context_length'] = min(len(context) / 200.0, 1.0)
        
        # Keyword match score (presence of class indicators)
        class_keywords = ['class', 'entity', 'object', 'component', 'module']
        keyword_count = sum(1 for kw in class_keywords if kw in cls.get('name', '').lower())
        scores['keyword_match'] = min(keyword_count / 3.0, 1.0)
        
        # Structure completeness (has attributes and methods)
        has_attributes = len(cls.get('attributes', [])) > 0
        has_methods = len(cls.get('methods', [])) > 0
        completeness = (has_attributes + has_methods) / 2.0
        scores['structure_completeness'] = completeness
        
        # Naming convention (PascalCase)
        name = cls.get('name', '')
        is_pascal_case = name and name[0].isupper() and not '_' in name
        scores['naming_convention'] = 1.0 if is_pascal_case else 0.5
        
        # Calculate weighted confidence
        confidence = sum(
            scores[key] * self.weights[key] 
            for key in scores 
            if key in self.weights
        )
        
        # Normalize to 0-100 scale
        confidence_percentage = round(confidence * 100, 2)
        
        cls_with_score = cls.copy()
        cls_with_score['confidence'] = {
            'score': confidence_percentage,
            'level': self._get_confidence_level(confidence_percentage),
            'details': scores
        }
        
        return cls_with_score
    
    def _score_interface(self, interface: Dict) -> Dict:
        """Calculate confidence score for an interface."""
        scores = {}
        
        # Context score
        context = interface.get('context', '')
        scores['context_length'] = min(len(context) / 200.0, 1.0)
        
        # Keyword match
        interface_keywords = ['interface', 'api', 'service', 'contract']
        keyword_count = sum(1 for kw in interface_keywords if kw in interface.get('name', '').lower())
        scores['keyword_match'] = min(keyword_count / 2.0, 1.0)
        
        # Has operations
        has_operations = len(interface.get('operations', [])) > 0
        scores['structure_completeness'] = 1.0 if has_operations else 0.3
        
        # Naming convention
        name = interface.get('name', '')
        is_valid = name and (name[0].isupper() or name.startswith('I'))
        scores['naming_convention'] = 1.0 if is_valid else 0.5
        
        confidence = sum(
            scores[key] * self.weights[key] 
            for key in scores 
            if key in self.weights
        )
        
        confidence_percentage = round(confidence * 100, 2)
        
        interface_with_score = interface.copy()
        interface_with_score['confidence'] = {
            'score': confidence_percentage,
            'level': self._get_confidence_level(confidence_percentage),
            'details': scores
        }
        
        return interface_with_score
    
    def _score_actor(self, actor: Dict) -> Dict:
        """Calculate confidence score for an actor."""
        scores = {}
        
        # Context score
        description = actor.get('description', '')
        scores['context_length'] = min(len(description) / 100.0, 1.0)
        
        # Keyword match
        actor_keywords = ['user', 'admin', 'customer', 'manager', 'actor']
        keyword_count = sum(1 for kw in actor_keywords if kw in actor.get('name', '').lower())
        scores['keyword_match'] = min(keyword_count / 2.0, 1.0)
        
        # Actor names should be clear
        name_length = len(actor.get('name', ''))
        scores['naming_convention'] = 1.0 if 3 <= name_length <= 20 else 0.5
        
        confidence = sum(
            scores.get(key, 0) * self.weights.get(key, 0) 
            for key in ['context_length', 'keyword_match', 'naming_convention']
        )
        
        confidence_percentage = round(confidence * 100, 2)
        
        actor_with_score = actor.copy()
        actor_with_score['confidence'] = {
            'score': confidence_percentage,
            'level': self._get_confidence_level(confidence_percentage),
            'details': scores
        }
        
        return actor_with_score
    
    def _score_use_case(self, use_case: Dict) -> Dict:
        """Calculate confidence score for a use case."""
        scores = {}
        
        # Context/description score
        description = use_case.get('description', '')
        scores['context_length'] = min(len(description) / 150.0, 1.0)
        
        # Has ID assigned
        has_id = bool(use_case.get('id'))
        scores['structure_completeness'] = 0.5 if has_id else 0.3
        
        # Name quality (should be verb + noun)
        name = use_case.get('name', '')
        has_verb = any(char.islower() and idx > 0 for idx, char in enumerate(name))
        scores['naming_convention'] = 1.0 if has_verb and len(name) > 5 else 0.6
        
        confidence = sum(
            scores.get(key, 0) * self.weights.get(key, 0) 
            for key in ['context_length', 'structure_completeness', 'naming_convention']
        )
        
        confidence_percentage = round(confidence * 100, 2)
        
        uc_with_score = use_case.copy()
        uc_with_score['confidence'] = {
            'score': confidence_percentage,
            'level': self._get_confidence_level(confidence_percentage),
            'details': scores
        }
        
        return uc_with_score
    
    def _score_relationship(self, relationship: Dict) -> Dict:
        """Calculate confidence score for a relationship."""
        scores = {}
        
        # Context score
        context = relationship.get('context', '')
        scores['context_length'] = min(len(context) / 150.0, 1.0)
        
        # Type specificity (more specific types = higher confidence)
        rel_type = relationship.get('type', '')
        type_weights = {
            'inheritance': 0.9,
            'composition': 0.9,
            'realization': 0.85,
            'aggregation': 0.8,
            'association': 0.6,
            'dependency': 0.7
        }
        scores['relationship_consistency'] = type_weights.get(rel_type, 0.5)
        
        # Has label
        has_label = bool(relationship.get('label'))
        scores['structure_completeness'] = 0.8 if has_label else 0.4
        
        confidence = sum(
            scores.get(key, 0) * self.weights.get(key, 0) 
            for key in ['context_length', 'relationship_consistency', 'structure_completeness']
        )
        
        # Boost confidence for stronger relationship types
        if rel_type in ['inheritance', 'composition', 'realization']:
            confidence *= 1.1
        
        confidence_percentage = round(min(confidence * 100, 100), 2)
        
        rel_with_score = relationship.copy()
        rel_with_score['confidence'] = {
            'score': confidence_percentage,
            'level': self._get_confidence_level(confidence_percentage),
            'details': scores
        }
        
        return rel_with_score
    
    def _get_confidence_level(self, score: float) -> str:
        """Get confidence level based on score."""
        if score >= 80:
            return 'HIGH'
        elif score >= 60:
            return 'MEDIUM'
        elif score >= 40:
            return 'LOW'
        else:
            return 'VERY_LOW'
