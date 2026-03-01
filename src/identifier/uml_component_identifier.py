"""
UML Component Identifier
Identifies and structures UML-relevant components from analyzed text.
"""

from typing import Dict, List, Set
from collections import defaultdict
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class UMLComponentIdentifier:
    """Identifies UML components from analyzed text."""
    
    def __init__(self):
        """Initialize the component identifier."""
        self.component_types = {
            'class': [],
            'interface': [],
            'actor': [],
            'use_case': [],
            'package': []
        }
    
    def identify_components(self, analysis_result: Dict) -> Dict:
        """
        Identify UML components from analysis results.
        
        Args:
            analysis_result: Output from SyntaxSemanticAnalyzer
            
        Returns:
            Dictionary containing identified UML components
        """
        logger.info("Identifying UML components...")
        
        # Extract basic components
        classes = self._identify_classes(analysis_result)
        interfaces = self._identify_interfaces(analysis_result)
        actors = self._identify_actors(analysis_result)
        use_cases = self._identify_use_cases(analysis_result)
        packages = self._identify_packages(analysis_result)
        
        components = {
            'classes': classes,
            'interfaces': interfaces,
            'actors': actors,
            'use_cases': use_cases,
            'packages': packages,
            'metadata': {
                'total_classes': len(classes),
                'total_interfaces': len(interfaces),
                'total_actors': len(actors),
                'total_use_cases': len(use_cases),
                'total_packages': len(packages)
            }
        }
        
        logger.info(f"Identified {len(classes)} classes, {len(interfaces)} interfaces, "
                   f"{len(actors)} actors, {len(use_cases)} use cases")
        
        return components
    
    def _identify_classes(self, analysis_result: Dict) -> List[Dict]:
        """Identify class components."""
        classes = []
        seen_names = set()
        
        entities = analysis_result.get('entities', [])
        actions = analysis_result.get('actions', [])
        attributes_map = analysis_result.get('attributes', {})
        
        # Create classes from entities
        for entity in entities:
            class_name = entity['name']
            
            if class_name in seen_names:
                continue
            
            seen_names.add(class_name)
            
            # Find related attributes
            attributes = []
            for attr_key, attr_list in attributes_map.items():
                if class_name.lower() in attr_key.lower():
                    attributes.extend(attr_list)
            
            # Find related methods
            methods = []
            for action in actions:
                subject = action.get('subject', '')
                if subject and class_name.lower() in subject.lower():
                    method_name = action['verb']
                    obj = action.get('object', '')
                    
                    method = {
                        'name': method_name,
                        'parameters': [obj] if obj else [],
                        'return_type': 'void',
                        'visibility': 'public'
                    }
                    methods.append(method)
            
            # Infer attributes from methods if none found
            if not attributes and methods:
                # Create default attributes based on class purpose
                attributes = [
                    {'name': 'id', 'type': 'int', 'visibility': 'private'},
                    {'name': 'name', 'type': 'string', 'visibility': 'private'}
                ]
            
            class_component = {
                'name': class_name,
                'type': 'class',
                'attributes': [
                    {
                        'name': attr if isinstance(attr, str) else attr.get('name', 'unknown'),
                        'type': 'string' if isinstance(attr, str) else attr.get('type', 'string'),
                        'visibility': 'private' if isinstance(attr, str) else attr.get('visibility', 'private')
                    }
                    for attr in attributes
                ],
                'methods': methods,
                'stereotype': self._infer_stereotype(class_name, entity),
                'context': entity.get('context', '')
            }
            
            classes.append(class_component)
        
        return classes
    
    def _identify_interfaces(self, analysis_result: Dict) -> List[Dict]:
        """Identify interface components."""
        interfaces = []
        
        entities = analysis_result.get('entities', [])
        actions = analysis_result.get('actions', [])
        
        # Look for interface indicators
        interface_keywords = ['interface', 'service', 'api', 'contract']
        
        for entity in entities:
            name_lower = entity['name'].lower()
            
            # Check if entity name suggests an interface
            if any(keyword in name_lower for keyword in interface_keywords):
                # Find related operations
                operations = []
                for action in actions:
                    subject = action.get('subject', '')
                    if subject and entity['name'].lower() in subject.lower():
                        operations.append({
                            'name': action['verb'],
                            'parameters': [action.get('object', '')],
                            'return_type': 'void'
                        })
                
                interface = {
                    'name': entity['name'],
                    'type': 'interface',
                    'operations': operations,
                    'context': entity.get('context', '')
                }
                
                interfaces.append(interface)
        
        return interfaces
    
    def _identify_actors(self, analysis_result: Dict) -> List[Dict]:
        """Identify actor components for use case diagrams."""
        actors = []
        
        # Get actors from analysis
        actor_names = analysis_result.get('actors', [])
        
        for actor_name in actor_names:
            actor = {
                'name': actor_name,
                'type': 'actor',
                'description': f"{actor_name} interacts with the system"
            }
            actors.append(actor)
        
        # Also check entities for actor-like components
        entities = analysis_result.get('entities', [])
        actor_indicators = ['user', 'admin', 'customer', 'manager', 'operator']
        
        for entity in entities:
            name_lower = entity['name'].lower()
            if any(indicator in name_lower for indicator in actor_indicators):
                if entity['name'] not in actor_names:
                    actors.append({
                        'name': entity['name'],
                        'type': 'actor',
                        'description': entity.get('context', '')
                    })
        
        return actors
    
    def _identify_use_cases(self, analysis_result: Dict) -> List[Dict]:
        """Identify use case components."""
        use_cases = []
        
        # Get use cases from analysis
        extracted_use_cases = analysis_result.get('use_cases', [])
        
        for uc in extracted_use_cases:
            use_case = {
                'id': uc.get('id', ''),
                'name': uc['name'],
                'type': 'use_case',
                'description': uc.get('description', ''),
                'actors': [],  # Will be filled by relationship classifier
                'preconditions': [],
                'postconditions': [],
                'main_flow': []
            }
            use_cases.append(use_case)
        
        # Extract use cases from actions
        actions = analysis_result.get('actions', [])
        action_verbs = set()
        
        for action in actions:
            verb = action.get('verb', '')
            obj = action.get('object', '')
            
            if verb and obj:
                uc_name = f"{verb.capitalize()} {obj.capitalize()}"
                
                if verb not in action_verbs:
                    action_verbs.add(verb)
                    use_cases.append({
                        'id': f"UC{len(use_cases) + 1}",
                        'name': uc_name,
                        'type': 'use_case',
                        'description': action.get('context', ''),
                        'actors': [],
                        'preconditions': [],
                        'postconditions': [],
                        'main_flow': [action.get('context', '')]
                    })
        
        return use_cases
    
    def _identify_packages(self, analysis_result: Dict) -> List[Dict]:
        """Identify package/module groupings."""
        packages = defaultdict(list)
        
        # Group classes by common prefixes or themes
        entities = analysis_result.get('entities', [])
        
        # Common package themes
        themes = {
            'model': ['entity', 'data', 'object'],
            'controller': ['controller', 'handler', 'manager'],
            'service': ['service', 'processor', 'provider'],
            'util': ['util', 'helper', 'tool'],
            'view': ['view', 'ui', 'display', 'interface']
        }
        
        for entity in entities:
            name_lower = entity['name'].lower()
            assigned = False
            
            for package_name, keywords in themes.items():
                if any(keyword in name_lower for keyword in keywords):
                    packages[package_name].append(entity['name'])
                    assigned = True
                    break
            
            if not assigned:
                packages['core'].append(entity['name'])
        
        # Convert to list format
        package_list = []
        for package_name, classes in packages.items():
            if classes:
                package_list.append({
                    'name': package_name,
                    'type': 'package',
                    'classes': classes
                })
        
        return package_list
    
    def _infer_stereotype(self, class_name: str, entity: Dict) -> str:
        """Infer stereotype for a class."""
        name_lower = class_name.lower()
        
        if any(word in name_lower for word in ['controller', 'handler']):
            return '<<controller>>'
        elif any(word in name_lower for word in ['entity', 'model', 'data']):
            return '<<entity>>'
        elif any(word in name_lower for word in ['service', 'manager']):
            return '<<service>>'
        elif any(word in name_lower for word in ['interface', 'contract']):
            return '<<interface>>'
        elif any(word in name_lower for word in ['view', 'ui']):
            return '<<boundary>>'
        else:
            return ''
