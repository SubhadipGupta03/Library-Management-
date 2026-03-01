"""
UML Diagram Generator
Generates UML diagrams in standard formats (PlantUML, XML).
"""

from pathlib import Path
from typing import Dict, List
import json
import xml.etree.ElementTree as ET
from xml.dom import minidom
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class DiagramGenerator:
    """Generates UML diagrams in various formats."""
    
    def __init__(self):
        """Initialize the diagram generator."""
        self.output_formats = ['plantuml', 'xml', 'json']
    
    def generate_all_diagrams(self, components: Dict, relationships: Dict, 
                             output_dir: str) -> Dict[str, str]:
        """
        Generate all UML diagrams.
        
        Args:
            components: UML components from identifier
            relationships: Classified relationships
            output_dir: Directory to save diagrams
            
        Returns:
            Dictionary mapping diagram types to file paths
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        generated_diagrams = {}
        
        # Generate Class Diagram
        logger.info("Generating class diagram...")
        class_diagram_paths = self._generate_class_diagram(
            components, relationships, output_path
        )
        generated_diagrams.update(class_diagram_paths)
        
        # Generate Use Case Diagram
        logger.info("Generating use case diagram...")
        usecase_diagram_paths = self._generate_usecase_diagram(
            components, relationships, output_path
        )
        generated_diagrams.update(usecase_diagram_paths)
        
        # Generate Component Diagram
        logger.info("Generating component diagram...")
        component_diagram_paths = self._generate_component_diagram(
            components, output_path
        )
        generated_diagrams.update(component_diagram_paths)
        
        # Generate JSON summary
        logger.info("Generating JSON summary...")
        json_path = self._generate_json_summary(
            components, relationships, output_path
        )
        generated_diagrams['json_summary'] = str(json_path)
        
        return generated_diagrams
    
    def _generate_class_diagram(self, components: Dict, relationships: Dict, 
                                output_path: Path) -> Dict[str, str]:
        """Generate class diagram in PlantUML and XML formats."""
        classes = components.get('classes', [])
        interfaces = components.get('interfaces', [])
        class_relationships = relationships.get('class_relationships', [])
        interface_relationships = relationships.get('interface_relationships', [])
        
        # Generate PlantUML
        plantuml_content = self._generate_class_diagram_plantuml(
            classes, interfaces, class_relationships, interface_relationships
        )
        plantuml_path = output_path / 'class_diagram.puml'
        plantuml_path.write_text(plantuml_content, encoding='utf-8')
        
        # Generate XML
        xml_content = self._generate_class_diagram_xml(
            classes, interfaces, class_relationships, interface_relationships
        )
        xml_path = output_path / 'class_diagram.xml'
        xml_path.write_text(xml_content, encoding='utf-8')
        
        return {
            'class_diagram_plantuml': str(plantuml_path),
            'class_diagram_xml': str(xml_path)
        }
    
    def _generate_class_diagram_plantuml(self, classes: List[Dict], interfaces: List[Dict],
                                         class_rels: List[Dict], interface_rels: List[Dict]) -> str:
        """Generate PlantUML code for class diagram."""
        lines = ['@startuml', '']
        
        # Add styling
        lines.extend([
            'skinparam classAttributeIconSize 0',
            'skinparam classFontSize 12',
            'skinparam packageStyle rectangle',
            ''
        ])
        
        # Add interfaces
        for interface in interfaces:
            lines.append(f"interface {interface['name']} {{")
            for op in interface.get('operations', []):
                params = ', '.join(op.get('parameters', []))
                lines.append(f"  +{op['name']}({params}): {op.get('return_type', 'void')}")
            lines.append('}')
            lines.append('')
        
        # Add classes
        for cls in classes:
            stereotype = cls.get('stereotype', '')
            if stereotype:
                lines.append(f"class {cls['name']} {stereotype} {{")
            else:
                lines.append(f"class {cls['name']} {{")
            
            # Add attributes
            for attr in cls.get('attributes', []):
                visibility = self._get_visibility_symbol(attr.get('visibility', 'private'))
                lines.append(f"  {visibility}{attr['name']}: {attr.get('type', 'string')}")
            
            if cls.get('attributes') and cls.get('methods'):
                lines.append('  --')
            
            # Add methods
            for method in cls.get('methods', []):
                visibility = self._get_visibility_symbol(method.get('visibility', 'public'))
                params = ', '.join(method.get('parameters', []))
                lines.append(f"  {visibility}{method['name']}({params}): {method.get('return_type', 'void')}")
            
            lines.append('}')
            lines.append('')
        
        # Add relationships
        for rel in class_rels:
            arrow = self._get_plantuml_arrow(rel['type'])
            label = rel.get('label', '')
            multiplicity = rel.get('multiplicity', '')
            
            rel_line = f"{rel['source']} {arrow} {rel['target']}"
            if label:
                rel_line += f" : {label}"
            if multiplicity:
                rel_line += f" \"{multiplicity}\""
            
            lines.append(rel_line)
        
        # Add interface relationships
        for rel in interface_rels:
            arrow = self._get_plantuml_arrow(rel['type'])
            lines.append(f"{rel['source']} {arrow} {rel['target']}")
        
        lines.append('')
        lines.append('@enduml')
        
        return '\n'.join(lines)
    
    def _generate_class_diagram_xml(self, classes: List[Dict], interfaces: List[Dict],
                                    class_rels: List[Dict], interface_rels: List[Dict]) -> str:
        """Generate XML representation of class diagram (XMI-like format)."""
        root = ET.Element('Model', attrib={'name': 'ClassDiagram', 'xmlns': 'http://www.omg.org/spec/UML/2.0'})
        
        # Add classes
        classes_elem = ET.SubElement(root, 'Classes')
        for cls in classes:
            class_elem = ET.SubElement(classes_elem, 'Class', attrib={'name': cls['name']})
            
            if cls.get('stereotype'):
                ET.SubElement(class_elem, 'Stereotype').text = cls['stereotype']
            
            # Attributes
            attrs_elem = ET.SubElement(class_elem, 'Attributes')
            for attr in cls.get('attributes', []):
                attr_elem = ET.SubElement(attrs_elem, 'Attribute', attrib={
                    'name': attr['name'],
                    'type': attr.get('type', 'string'),
                    'visibility': attr.get('visibility', 'private')
                })
            
            # Methods
            methods_elem = ET.SubElement(class_elem, 'Methods')
            for method in cls.get('methods', []):
                method_elem = ET.SubElement(methods_elem, 'Method', attrib={
                    'name': method['name'],
                    'returnType': method.get('return_type', 'void'),
                    'visibility': method.get('visibility', 'public')
                })
                params_elem = ET.SubElement(method_elem, 'Parameters')
                for param in method.get('parameters', []):
                    ET.SubElement(params_elem, 'Parameter', attrib={'name': param})
        
        # Add interfaces
        interfaces_elem = ET.SubElement(root, 'Interfaces')
        for interface in interfaces:
            interface_elem = ET.SubElement(interfaces_elem, 'Interface', attrib={'name': interface['name']})
            ops_elem = ET.SubElement(interface_elem, 'Operations')
            for op in interface.get('operations', []):
                ET.SubElement(ops_elem, 'Operation', attrib={
                    'name': op['name'],
                    'returnType': op.get('return_type', 'void')
                })
        
        # Add relationships
        rels_elem = ET.SubElement(root, 'Relationships')
        for rel in class_rels + interface_rels:
            ET.SubElement(rels_elem, 'Relationship', attrib={
                'source': rel['source'],
                'target': rel['target'],
                'type': rel['type'],
                'label': rel.get('label', ''),
                'multiplicity': rel.get('multiplicity', '')
            })
        
        # Pretty print XML
        xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent='  ')
        return xml_str
    
    def _generate_usecase_diagram(self, components: Dict, relationships: Dict,
                                  output_path: Path) -> Dict[str, str]:
        """Generate use case diagram in PlantUML and XML formats."""
        actors = components.get('actors', [])
        use_cases = components.get('use_cases', [])
        uc_relationships = relationships.get('use_case_relationships', [])
        
        # Generate PlantUML
        plantuml_content = self._generate_usecase_diagram_plantuml(
            actors, use_cases, uc_relationships
        )
        plantuml_path = output_path / 'usecase_diagram.puml'
        plantuml_path.write_text(plantuml_content, encoding='utf-8')
        
        # Generate XML
        xml_content = self._generate_usecase_diagram_xml(
            actors, use_cases, uc_relationships
        )
        xml_path = output_path / 'usecase_diagram.xml'
        xml_path.write_text(xml_content, encoding='utf-8')
        
        return {
            'usecase_diagram_plantuml': str(plantuml_path),
            'usecase_diagram_xml': str(xml_path)
        }
    
    def _generate_usecase_diagram_plantuml(self, actors: List[Dict], use_cases: List[Dict],
                                           relationships: List[Dict]) -> str:
        """Generate PlantUML code for use case diagram."""
        lines = ['@startuml', '']
        
        lines.extend([
            'left to right direction',
            'skinparam packageStyle rectangle',
            ''
        ])
        
        # Add actors
        for actor in actors:
            lines.append(f"actor {actor['name']}")
        
        lines.append('')
        
        # Add use cases in a system boundary
        lines.append('rectangle System {')
        for uc in use_cases:
            uc_name = uc['name'].replace(' ', '_')
            lines.append(f"  usecase {uc_name} as \"{uc['name']}\"")
        lines.append('}')
        lines.append('')
        
        # Add relationships
        for rel in relationships:
            source = rel['source'].replace(' ', '_')
            target = rel['target'].replace(' ', '_')
            
            if rel['type'] == 'include':
                lines.append(f"{source} .> {target} : <<include>>")
            elif rel['type'] == 'extend':
                lines.append(f"{source} .> {target} : <<extend>>")
            else:
                lines.append(f"{source} --> {target}")
        
        lines.append('')
        lines.append('@enduml')
        
        return '\n'.join(lines)
    
    def _generate_usecase_diagram_xml(self, actors: List[Dict], use_cases: List[Dict],
                                      relationships: List[Dict]) -> str:
        """Generate XML representation of use case diagram."""
        root = ET.Element('Model', attrib={'name': 'UseCaseDiagram', 'xmlns': 'http://www.omg.org/spec/UML/2.0'})
        
        # Add actors
        actors_elem = ET.SubElement(root, 'Actors')
        for actor in actors:
            ET.SubElement(actors_elem, 'Actor', attrib={'name': actor['name']})
        
        # Add use cases
        usecases_elem = ET.SubElement(root, 'UseCases')
        for uc in use_cases:
            uc_elem = ET.SubElement(usecases_elem, 'UseCase', attrib={
                'id': uc.get('id', ''),
                'name': uc['name']
            })
            if uc.get('description'):
                ET.SubElement(uc_elem, 'Description').text = uc['description']
        
        # Add relationships
        rels_elem = ET.SubElement(root, 'Relationships')
        for rel in relationships:
            ET.SubElement(rels_elem, 'Relationship', attrib={
                'source': rel['source'],
                'target': rel['target'],
                'type': rel['type']
            })
        
        xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent='  ')
        return xml_str
    
    def _generate_component_diagram(self, components: Dict, output_path: Path) -> Dict[str, str]:
        """Generate component diagram showing packages and their contents."""
        packages = components.get('packages', [])
        
        # Generate PlantUML
        lines = ['@startuml', '']
        
        for package in packages:
            lines.append(f"package {package['name']} {{")
            for cls_name in package.get('classes', []):
                lines.append(f"  [{cls_name}]")
            lines.append('}')
            lines.append('')
        
        lines.append('@enduml')
        
        plantuml_content = '\n'.join(lines)
        plantuml_path = output_path / 'component_diagram.puml'
        plantuml_path.write_text(plantuml_content, encoding='utf-8')
        
        return {'component_diagram_plantuml': str(plantuml_path)}
    
    def _generate_json_summary(self, components: Dict, relationships: Dict,
                              output_path: Path) -> Path:
        """Generate JSON summary of all components and relationships."""
        summary = {
            'components': components,
            'relationships': relationships
        }
        
        json_path = output_path / 'uml_summary.json'
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)
        
        return json_path
    
    def _get_visibility_symbol(self, visibility: str) -> str:
        """Get UML visibility symbol."""
        symbols = {
            'public': '+',
            'private': '-',
            'protected': '#',
            'package': '~'
        }
        return symbols.get(visibility, '+')
    
    def _get_plantuml_arrow(self, relationship_type: str) -> str:
        """Get PlantUML arrow notation for relationship type."""
        arrows = {
            'association': '--',
            'aggregation': 'o--',
            'composition': '*--',
            'inheritance': '--|>',
            'dependency': '..',
            'realization': '..|>'
        }
        return arrows.get(relationship_type, '--')
