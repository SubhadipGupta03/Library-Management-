"""
Syntactic and Semantic Analyzer
Performs NLP-based analysis to extract entities and relationships from SRS text.
"""

import re
from typing import Dict, List, Set, Tuple
import spacy
from collections import defaultdict
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class SyntaxSemanticAnalyzer:
    """Analyzes SRS text for syntactic and semantic patterns."""
    
    def __init__(self):
        """Initialize the analyzer with NLP models."""
        try:
            self.nlp = spacy.load('en_core_web_sm')
        except OSError:
            logger.warning("Spacy model 'en_core_web_sm' not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # UML-relevant keywords
        self.class_indicators = [
            'system', 'module', 'component', 'entity', 'object',
            'user', 'admin', 'customer', 'manager', 'database',
            'service', 'controller', 'handler', 'interface'
        ]
        
        self.action_verbs = [
            'create', 'update', 'delete', 'read', 'write', 'process',
            'validate', 'authenticate', 'authorize', 'send', 'receive',
            'store', 'retrieve', 'calculate', 'generate', 'display'
        ]
        
        self.relationship_indicators = {
            'association': ['uses', 'interacts', 'communicates', 'sends', 'receives'],
            'aggregation': ['contains', 'has', 'includes', 'comprises'],
            'composition': ['consists of', 'composed of', 'made up of'],
            'inheritance': ['is a', 'extends', 'inherits', 'derived from', 'specializes']
        }
    
    def analyze(self, preprocessed_data: Dict) -> Dict:
        """
        Perform syntactic and semantic analysis on preprocessed text.
        
        Args:
            preprocessed_data: Output from SRSPreprocessor
            
        Returns:
            Dictionary containing analysis results
        """
        text = preprocessed_data['cleaned_text']
        sections = preprocessed_data.get('sections', {})
        
        # Extract entities (potential classes)
        logger.info("Extracting entities...")
        entities = self._extract_entities(text)
        
        # Extract actions (potential methods)
        logger.info("Extracting actions...")
        actions = self._extract_actions(text)
        
        # Extract attributes
        logger.info("Extracting attributes...")
        attributes = self._extract_attributes(text, entities)
        
        # Analyze sentence structures
        logger.info("Analyzing sentence structures...")
        sentence_analysis = self._analyze_sentences(text)
        
        # Extract relationships
        logger.info("Extracting relationships...")
        relationships = self._extract_relationships(text, entities)
        
        # Identify actors and use cases
        logger.info("Identifying actors and use cases...")
        actors, use_cases = self._extract_actors_and_use_cases(sections)
        
        return {
            'entities': entities,
            'actions': actions,
            'attributes': attributes,
            'relationships': relationships,
            'sentence_analysis': sentence_analysis,
            'actors': actors,
            'use_cases': use_cases,
            'original_data': preprocessed_data
        }
    
    def _extract_entities(self, text: str) -> List[Dict]:
        """Extract potential UML entities/classes from text."""
        entities = []
        seen = set()
        
        if self.nlp:
            doc = self.nlp(text)
            
            # Extract named entities and nouns
            for ent in doc.ents:
                if ent.label_ in ['ORG', 'PRODUCT', 'PERSON']:
                    name = self._normalize_name(ent.text)
                    if name not in seen and len(name) > 2:
                        entities.append({
                            'name': name,
                            'type': 'entity',
                            'label': ent.label_,
                            'context': ent.sent.text
                        })
                        seen.add(name)
            
            # Extract noun chunks
            for chunk in doc.noun_chunks:
                # Look for class indicators
                chunk_text = chunk.text.lower()
                for indicator in self.class_indicators:
                    if indicator in chunk_text:
                        name = self._normalize_name(chunk.text)
                        if name not in seen and len(name) > 2:
                            entities.append({
                                'name': name,
                                'type': 'class',
                                'context': chunk.sent.text
                            })
                            seen.add(name)
        
        else:
            # Fallback: pattern-based extraction
            for indicator in self.class_indicators:
                pattern = rf'\b({indicator})\s+(\w+)'
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    name = self._normalize_name(match.group(0))
                    if name not in seen:
                        entities.append({
                            'name': name,
                            'type': 'class',
                            'context': match.group(0)
                        })
                        seen.add(name)
        
        return entities
    
    def _extract_actions(self, text: str) -> List[Dict]:
        """Extract potential methods/operations from text."""
        actions = []
        
        if self.nlp:
            doc = self.nlp(text)
            
            for token in doc:
                if token.pos_ == 'VERB' and token.lemma_ in self.action_verbs:
                    # Find the subject and object
                    subject = None
                    obj = None
                    
                    for child in token.children:
                        if child.dep_ in ['nsubj', 'nsubjpass']:
                            subject = child.text
                        elif child.dep_ in ['dobj', 'pobj']:
                            obj = child.text
                    
                    actions.append({
                        'verb': token.lemma_,
                        'subject': subject,
                        'object': obj,
                        'context': token.sent.text
                    })
        
        else:
            # Fallback: pattern-based extraction
            for verb in self.action_verbs:
                pattern = rf'\b(\w+)\s+{verb}\s+(\w+)'
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    actions.append({
                        'verb': verb,
                        'subject': match.group(1),
                        'object': match.group(2),
                        'context': match.group(0)
                    })
        
        return actions
    
    def _extract_attributes(self, text: str, entities: List[Dict]) -> Dict[str, List[str]]:
        """Extract potential attributes for each entity."""
        attributes = defaultdict(list)
        
        if self.nlp:
            doc = self.nlp(text)
            
            # Look for "has", "contains", "with" patterns
            for token in doc:
                if token.lemma_ in ['have', 'contain', 'include']:
                    # Find subject and object
                    for child in token.children:
                        if child.dep_ == 'nsubj':
                            subject = self._normalize_name(child.text)
                            for entity in entities:
                                if subject in entity['name'].lower():
                                    # Find attributes
                                    for obj_child in token.children:
                                        if obj_child.dep_ in ['dobj', 'attr']:
                                            attr = self._normalize_name(obj_child.text)
                                            attributes[entity['name']].append(attr)
        
        return dict(attributes)
    
    def _analyze_sentences(self, text: str) -> List[Dict]:
        """Analyze sentence structures for patterns."""
        sentence_analysis = []
        
        if self.nlp:
            doc = self.nlp(text)
            
            for sent in doc.sents:
                analysis = {
                    'text': sent.text,
                    'root': sent.root.text,
                    'subject': None,
                    'predicate': None,
                    'objects': []
                }
                
                for token in sent:
                    if token.dep_ == 'nsubj':
                        analysis['subject'] = token.text
                    elif token.pos_ == 'VERB':
                        analysis['predicate'] = token.text
                    elif token.dep_ in ['dobj', 'pobj']:
                        analysis['objects'].append(token.text)
                
                sentence_analysis.append(analysis)
        
        return sentence_analysis
    
    def _extract_relationships(self, text: str, entities: List[Dict]) -> List[Dict]:
        """Extract relationships between entities."""
        relationships = []
        
        # Pattern-based relationship extraction
        for rel_type, indicators in self.relationship_indicators.items():
            for indicator in indicators:
                pattern = rf'(\w+\s+\w+)\s+{indicator}\s+(\w+\s+\w+)'
                matches = re.finditer(pattern, text, re.IGNORECASE)
                
                for match in matches:
                    source = self._normalize_name(match.group(1))
                    target = self._normalize_name(match.group(2))
                    
                    relationships.append({
                        'source': source,
                        'target': target,
                        'type': rel_type,
                        'indicator': indicator,
                        'context': match.group(0)
                    })
        
        return relationships
    
    def _extract_actors_and_use_cases(self, sections: Dict) -> Tuple[List[str], List[Dict]]:
        """Extract actors and use cases from relevant sections."""
        actors = []
        use_cases = []
        
        # Extract actors
        actors_text = sections.get('actors', '')
        if actors_text:
            # Look for actor patterns
            actor_patterns = [
                r'(?i)actor[s]?:\s*([^\n]+)',
                r'(?i)(user|admin|customer|manager|operator)',
            ]
            
            for pattern in actor_patterns:
                matches = re.finditer(pattern, actors_text)
                for match in matches:
                    actor = match.group(1).strip() if match.lastindex >= 1 else match.group(0).strip()
                    if actor and actor not in actors:
                        actors.append(self._normalize_name(actor))
        
        # Extract use cases
        use_case_text = sections.get('use_cases', '') or sections.get('functional_requirements', '')
        if use_case_text:
            # Look for use case patterns
            use_case_pattern = r'(?i)(UC\d+|Use Case \d+)[:\s]+([^\n]+)'
            matches = re.finditer(use_case_pattern, use_case_text)
            
            for match in matches:
                use_cases.append({
                    'id': match.group(1),
                    'name': match.group(2).strip(),
                    'description': match.group(0)
                })
        
        return actors, use_cases
    
    def _normalize_name(self, name: str) -> str:
        """Normalize entity names to CamelCase format."""
        # Remove special characters
        name = re.sub(r'[^\w\s]', '', name)
        # Convert to title case and remove spaces
        words = name.split()
        return ''.join(word.capitalize() for word in words if word)
