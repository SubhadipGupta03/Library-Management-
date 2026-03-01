"""
Human-in-the-Loop (HITL) Module
Allows human intervention to review and correct generated UML components.
"""

from typing import Dict, List, Tuple
import json
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class HumanInTheLoop:
    """Manages human review and correction of UML components."""
    
    def __init__(self):
        """Initialize the HITL system."""
        self.review_threshold = 60  # Components below this score need review
    
    def review_and_correct(self, components: Dict, relationships: Dict) -> Tuple[Dict, Dict]:
        """
        Present components and relationships for human review.
        
        Args:
            components: Scored UML components
            relationships: Scored relationships
            
        Returns:
            Tuple of (corrected_components, corrected_relationships)
        """
        logger.info("Starting human-in-the-loop review process...")
        
        # Identify items needing review
        items_to_review = self._identify_items_for_review(components, relationships)
        
        if not items_to_review['needs_review']:
            logger.info("All items have sufficient confidence. No review needed.")
            return components, relationships
        
        # Present review summary
        self._present_review_summary(items_to_review)
        
        # In a real implementation, this would:
        # 1. Present items through a GUI or CLI interface
        # 2. Allow user to accept/reject/modify each item
        # 3. Collect corrections
        # 4. Apply corrections to the data
        
        # For this implementation, we'll simulate the review process
        corrected_components, corrected_relationships = self._simulate_review(
            components, relationships, items_to_review
        )
        
        logger.info("Review process completed.")
        
        return corrected_components, corrected_relationships
    
    def _identify_items_for_review(self, components: Dict, relationships: Dict) -> Dict:
        """Identify components and relationships that need review."""
        items_to_review = {
            'needs_review': False,
            'low_confidence_classes': [],
            'low_confidence_relationships': [],
            'low_confidence_use_cases': [],
            'low_confidence_actors': []
        }
        
        # Check classes
        for cls in components.get('classes', []):
            confidence_score = cls.get('confidence', {}).get('score', 0)
            if confidence_score < self.review_threshold:
                items_to_review['low_confidence_classes'].append({
                    'name': cls['name'],
                    'score': confidence_score,
                    'reason': self._get_review_reason(cls)
                })
                items_to_review['needs_review'] = True
        
        # Check use cases
        for uc in components.get('use_cases', []):
            confidence_score = uc.get('confidence', {}).get('score', 0)
            if confidence_score < self.review_threshold:
                items_to_review['low_confidence_use_cases'].append({
                    'name': uc['name'],
                    'score': confidence_score,
                    'reason': self._get_review_reason(uc)
                })
                items_to_review['needs_review'] = True
        
        # Check actors
        for actor in components.get('actors', []):
            confidence_score = actor.get('confidence', {}).get('score', 0)
            if confidence_score < self.review_threshold:
                items_to_review['low_confidence_actors'].append({
                    'name': actor['name'],
                    'score': confidence_score,
                    'reason': self._get_review_reason(actor)
                })
                items_to_review['needs_review'] = True
        
        # Check relationships
        for rel in relationships.get('class_relationships', []):
            confidence_score = rel.get('confidence', {}).get('score', 0)
            if confidence_score < self.review_threshold:
                items_to_review['low_confidence_relationships'].append({
                    'source': rel['source'],
                    'target': rel['target'],
                    'type': rel['type'],
                    'score': confidence_score,
                    'reason': self._get_review_reason(rel)
                })
                items_to_review['needs_review'] = True
        
        return items_to_review
    
    def _get_review_reason(self, item: Dict) -> str:
        """Get human-readable reason why item needs review."""
        confidence = item.get('confidence', {})
        details = confidence.get('details', {})
        
        reasons = []
        
        if details.get('context_length', 1) < 0.5:
            reasons.append("Limited contextual information")
        
        if details.get('keyword_match', 1) < 0.5:
            reasons.append("Weak keyword indicators")
        
        if details.get('structure_completeness', 1) < 0.5:
            reasons.append("Incomplete structure")
        
        if details.get('naming_convention', 1) < 0.7:
            reasons.append("Non-standard naming")
        
        if not reasons:
            reasons.append("Low overall confidence score")
        
        return "; ".join(reasons)
    
    def _present_review_summary(self, items_to_review: Dict):
        """Present a summary of items needing review."""
        print("\n" + "="*60)
        print("HUMAN REVIEW REQUIRED")
        print("="*60)
        
        if items_to_review['low_confidence_classes']:
            print(f"\nClasses needing review ({len(items_to_review['low_confidence_classes'])}):")
            for item in items_to_review['low_confidence_classes']:
                print(f"  - {item['name']} (Score: {item['score']}%)")
                print(f"    Reason: {item['reason']}")
        
        if items_to_review['low_confidence_use_cases']:
            print(f"\nUse Cases needing review ({len(items_to_review['low_confidence_use_cases'])}):")
            for item in items_to_review['low_confidence_use_cases']:
                print(f"  - {item['name']} (Score: {item['score']}%)")
                print(f"    Reason: {item['reason']}")
        
        if items_to_review['low_confidence_actors']:
            print(f"\nActors needing review ({len(items_to_review['low_confidence_actors'])}):")
            for item in items_to_review['low_confidence_actors']:
                print(f"  - {item['name']} (Score: {item['score']}%)")
                print(f"    Reason: {item['reason']}")
        
        if items_to_review['low_confidence_relationships']:
            print(f"\nRelationships needing review ({len(items_to_review['low_confidence_relationships'])}):")
            for item in items_to_review['low_confidence_relationships']:
                print(f"  - {item['source']} -> {item['target']} ({item['type']}) (Score: {item['score']}%)")
                print(f"    Reason: {item['reason']}")
        
        print("\n" + "="*60)
        print("NOTE: In interactive mode, you would be prompted to review each item.")
        print("For this automated run, items are accepted with noted confidence levels.")
        print("="*60 + "\n")
    
    def _simulate_review(self, components: Dict, relationships: Dict, 
                        items_to_review: Dict) -> Tuple[Dict, Dict]:
        """
        Simulate the review process.
        In a real system, this would be interactive.
        """
        # In this simulation, we'll just accept all items but mark them as reviewed
        corrected_components = components.copy()
        corrected_relationships = relationships.copy()
        
        # Mark all items as reviewed (even low confidence ones)
        for cls in corrected_components.get('classes', []):
            if 'confidence' in cls:
                cls['confidence']['reviewed'] = True
        
        for uc in corrected_components.get('use_cases', []):
            if 'confidence' in uc:
                uc['confidence']['reviewed'] = True
        
        for actor in corrected_components.get('actors', []):
            if 'confidence' in actor:
                actor['confidence']['reviewed'] = True
        
        for rel in corrected_relationships.get('class_relationships', []):
            if 'confidence' in rel:
                rel['confidence']['reviewed'] = True
        
        return corrected_components, corrected_relationships
    
    def export_for_review(self, components: Dict, relationships: Dict, 
                         output_file: str) -> str:
        """
        Export components and relationships to a file for external review.
        
        Args:
            components: UML components
            relationships: UML relationships
            output_file: Path to output file
            
        Returns:
            Path to exported file
        """
        review_data = {
            'components': components,
            'relationships': relationships,
            'review_instructions': {
                'description': 'Review and modify the components and relationships below',
                'actions': [
                    'Accept: Keep item as-is',
                    'Modify: Change properties of the item',
                    'Reject: Remove item from final output'
                ]
            }
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(review_data, f, indent=2)
        
        logger.info(f"Review data exported to: {output_file}")
        return output_file
    
    def import_reviewed_data(self, review_file: str) -> Tuple[Dict, Dict]:
        """
        Import reviewed and corrected data from file.
        
        Args:
            review_file: Path to reviewed data file
            
        Returns:
            Tuple of (components, relationships)
        """
        with open(review_file, 'r', encoding='utf-8') as f:
            review_data = json.load(f)
        
        components = review_data.get('components', {})
        relationships = review_data.get('relationships', {})
        
        logger.info(f"Reviewed data imported from: {review_file}")
        return components, relationships
