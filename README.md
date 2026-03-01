# AI-Based Automated UML Diagram Generator

An intelligent system that automatically generates UML diagrams from Software Requirements Specification (SRS) documents using natural language processing and machine learning techniques.

## 🎯 Objectives

The system is designed to:

1. **Automatically preprocess SRS documents** - Support for PDF, DOCX, and TXT formats
2. **Perform syntactic and semantic analysis** - Extract entities, actions, and relationships using NLP
3. **Identify UML-relevant components** - Detect classes, interfaces, actors, and use cases
4. **Classify relationships** - Distinguish between association, aggregation, composition, and inheritance
5. **Generate UML diagrams** - Output in PlantUML and XML formats
6. **Provide confidence scores** - Each component includes a confidence metric
7. **Allow human-in-the-loop corrections** - Interactive review of low-confidence items

## 📁 Project Structure

```
UML/
├── main.py                          # Main entry point
├── requirements.txt                 # Python dependencies
├── README.md                       # This file
├── src/
│   ├── __init__.py
│   ├── preprocessor/
│   │   ├── __init__.py
│   │   └── srs_preprocessor.py     # SRS document preprocessing
│   ├── analyzer/
│   │   ├── __init__.py
│   │   └── syntax_semantic_analyzer.py  # NLP-based analysis
│   ├── identifier/
│   │   ├── __init__.py
│   │   └── uml_component_identifier.py  # UML component extraction
│   ├── classifier/
│   │   ├── __init__.py
│   │   └── relationship_classifier.py   # Relationship classification
│   ├── generator/
│   │   ├── __init__.py
│   │   └── diagram_generator.py    # PlantUML & XML generation
│   ├── scoring/
│   │   ├── __init__.py
│   │   └── confidence_scorer.py    # Confidence score calculation
│   ├── hitl/
│   │   ├── __init__.py
│   │   └── human_in_the_loop.py    # Human review interface
│   └── utils/
│       ├── __init__.py
│       └── logger.py               # Logging utilities
├── examples/
│   └── sample_srs.txt              # Sample SRS document
└── output/                          # Generated diagrams (created at runtime)
```

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup Steps

1. **Clone or download the project**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download spaCy language model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

## 💻 Usage

### Basic Usage

```bash
python main.py <srs_file> -o <output_directory>
```

### Command Line Options

```bash
python main.py --help
```

Options:
- `srs_file`: Path to the SRS document (required)
- `-o, --output`: Output directory for generated diagrams (default: ./output)
- `--no-hitl`: Disable human-in-the-loop corrections
- `--config`: Path to configuration file (optional)

### Examples

```bash
# Generate UML diagrams from a text file
python main.py examples/sample_srs.txt

# Specify custom output directory
python main.py examples/sample_srs.txt -o ./my_diagrams

# Skip human review process
python main.py examples/sample_srs.txt --no-hitl
```

## 📊 Output Files

The system generates the following files:

### UML Diagrams
- `class_diagram.puml` - PlantUML class diagram
- `class_diagram.xml` - XML representation of class diagram
- `usecase_diagram.puml` - PlantUML use case diagram
- `usecase_diagram.xml` - XML representation of use case diagram
- `component_diagram.puml` - PlantUML component diagram

### Data Files
- `uml_summary.json` - Complete JSON representation of all components and relationships

## 🔍 Pipeline Overview

The system follows a multi-stage pipeline:

```
SRS Document
    ↓
[1] Preprocessing
    ↓
[2] Syntactic & Semantic Analysis
    ↓
[3] Component Identification
    ↓
[4] Relationship Classification
    ↓
[5] Confidence Scoring
    ↓
[6] Human Review (optional)
    ↓
[7] Diagram Generation
    ↓
UML Diagrams (PlantUML, XML)
```

## 📈 Confidence Scoring

Each component and relationship receives a confidence score (0-100%) based on:

- **Context Length**: Amount of supporting text
- **Keyword Match**: Presence of UML-relevant keywords
- **Structure Completeness**: Completeness of attributes/methods
- **Relationship Consistency**: Quality of relationship indicators
- **Naming Convention**: Adherence to naming standards

Confidence levels:
- **HIGH** (80-100%): High confidence, minimal review needed
- **MEDIUM** (60-79%): Moderate confidence, quick review recommended
- **LOW** (40-59%): Low confidence, detailed review needed
- **VERY_LOW** (0-39%): Very low confidence, may need removal

## 🔧 Human-in-the-Loop

The HITL system automatically identifies components with confidence scores below 60% for human review. During review, you can:

- **Accept**: Keep the component as-is
- **Modify**: Change attributes or properties
- **Reject**: Remove from final output

## 🎨 PlantUML Rendering

To render the generated PlantUML files:

### Option 1: Online Editor
Visit [PlantUML Online](http://www.plantuml.com/plantuml/uml/) and paste the content

### Option 2: Local Installation
1. Install PlantUML: `npm install -g node-plantuml`
2. Generate PNG: `plantuml output/class_diagram.puml`

### Option 3: VS Code Extension
Install the "PlantUML" extension in Visual Studio Code

## 🛠️ Configuration

Create a `config.json` file for custom settings:

```json
{
  "confidence_threshold": 60,
  "enable_hitl": true,
  "output_formats": ["plantuml", "xml", "json"],
  "nlp_model": "en_core_web_sm",
  "log_level": "INFO"
}
```

## 📝 Sample SRS Format

For best results, structure your SRS document with clear sections:

```
1. Introduction
   - System overview
   - Purpose

2. Actors
   - Administrator
   - User
   - Customer

3. Functional Requirements
   - FR1: User Authentication
   - FR2: Data Management
   - FR3: Report Generation

4. Use Cases
   - UC1: Login to System
   - UC2: Create New Record
   - UC3: Generate Report

5. System Architecture
   - Components
   - Relationships
```

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- Enhanced ML-based entity extraction
- Support for additional diagram types (sequence, activity)
- Interactive web interface
- Integration with modeling tools
- Support for more input formats

## 📄 License

This project is provided as-is for educational and research purposes.

## 🐛 Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError: No module named 'spacy'`
- **Solution**: Run `pip install -r requirements.txt`

**Issue**: `OSError: [E050] Can't find model 'en_core_web_sm'`
- **Solution**: Run `python -m spacy download en_core_web_sm`

**Issue**: Empty or incorrect diagrams
- **Solution**: Ensure your SRS document has clear structure with recognizable entities and relationships

**Issue**: Low confidence scores
- **Solution**: Add more descriptive text and use standard UML terminology in your SRS

## 📧 Support

For issues, questions, or suggestions, please refer to the project documentation or create an issue in the project repository.

## 🔮 Future Enhancements

- [ ] BERT-based entity extraction for improved accuracy
- [ ] Support for sequence diagrams
- [ ] Support for activity diagrams
- [ ] Real-time collaborative editing
- [ ] Integration with JIRA/Confluence
- [ ] Export to Enterprise Architect XML
- [ ] Web-based GUI interface
- [ ] Support for multiple languages
- [ ] Version control for diagrams
- [ ] Automated test case generation

## 📚 References

- PlantUML Documentation: https://plantuml.com/
- UML Specification: https://www.omg.org/spec/UML/
- spaCy NLP Library: https://spacy.io/

---

**Version**: 1.0.0  
**Last Updated**: March 2026

Made with ❤️ for automated software engineering
