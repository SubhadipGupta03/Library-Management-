# Quick Start Guide - UML Diagram Generator

## ⚡ Fast Track Setup (5 minutes)

### Step 1: Install Dependencies
```bash
# Windows
setup.bat

# Linux/Mac
chmod +x setup.sh
./setup.sh
```

### Step 2: Test the System
```bash
python test_system.py
```

### Step 3: Generate Your First UML Diagram
```bash
python main.py examples\sample_srs.txt
```

The generated diagrams will be in the `output/` folder.

---

## 📖 Understanding the Output

After running the system, you'll find these files in the `output/` directory:

### PlantUML Files (.puml)
- **class_diagram.puml** - Class diagram with all classes, attributes, methods, and relationships
- **usecase_diagram.puml** - Use case diagram with actors and use cases
- **component_diagram.puml** - Component diagram showing system packages

### XML Files (.xml)
- **class_diagram.xml** - XML representation (XMI-like format)
- **usecase_diagram.xml** - XML representation of use cases

### JSON File
- **uml_summary.json** - Complete JSON with all components and confidence scores

---

## 🎨 Viewing PlantUML Diagrams

### Method 1: Online (Easiest)
1. Open http://www.plantuml.com/plantuml/uml/
2. Copy content from any `.puml` file
3. Paste and view

### Method 2: VS Code Extension
1. Install "PlantUML" extension in VS Code
2. Open any `.puml` file
3. Press `Alt+D` to preview

### Method 3: Command Line
```bash
# Install PlantUML
npm install -g node-plantuml

# Generate PNG
plantuml output/class_diagram.puml
```

---

## 💡 Tips for Better Results

### 1. Structure Your SRS Document
Use clear sections:
```
1. Introduction
2. Actors
3. Functional Requirements
4. Use Cases
5. System Components
```

### 2. Use Standard Terminology
Include UML keywords in your SRS:
- For classes: "entity", "class", "component"
- For relationships: "has", "uses", "extends", "implements"
- For actions: "create", "update", "delete", "manage"

### 3. Be Descriptive
More context = higher confidence scores. Include:
- Entity descriptions
- Relationship explanations
- Use case scenarios

### 4. Review Low Confidence Items
The system will flag items with confidence < 60%. Review these carefully.

---

## 🔧 Customization

### Change Confidence Threshold
Edit `config.json`:
```json
{
  "processing": {
    "confidence_threshold": 70
  }
}
```

### Disable Human Review
```bash
python main.py examples\sample_srs.txt --no-hitl
```

### Custom Output Directory
```bash
python main.py examples\sample_srs.txt -o my_diagrams
```

---

## 📊 Sample Output Interpretation

### Class Diagram Elements

**Class with Stereotype:**
```plantuml
class BookService <<service>> {
  -books: List
  +addBook(book): void
  +searchBook(title): Book
}
```

**Relationships:**
- `--` Association
- `o--` Aggregation
- `*--` Composition
- `--|>` Inheritance
- `..|>` Realization

### Confidence Levels

- 🟢 **HIGH (80-100%)**: Confidently identified, minimal review needed
- 🟡 **MEDIUM (60-79%)**: Good confidence, quick review recommended
- 🟠 **LOW (40-59%)**: Needs review and verification
- 🔴 **VERY LOW (0-39%)**: High uncertainty, detailed review required

---

## 🐛 Common Issues & Solutions

### Issue: Empty Diagrams
**Cause**: SRS document lacks structured content  
**Solution**: Ensure your SRS has clear sections like "Actors", "Use Cases", "Functional Requirements"

### Issue: Low Confidence Scores
**Cause**: Insufficient contextual information  
**Solution**: Add more descriptive text explaining entities and their relationships

### Issue: Missing Relationships
**Cause**: Relationships not explicitly stated  
**Solution**: Use clear relationship keywords like "uses", "has", "extends", "implements"

### Issue: Module Import Errors
**Cause**: Dependencies not installed  
**Solution**: Run `pip install -r requirements.txt` and `python -m spacy download en_core_web_sm`

---

## 🎯 Example Workflow

1. **Prepare SRS Document**
   - Structure your document with clear sections
   - Use standard terminology
   - Include entity descriptions

2. **Run Generator**
   ```bash
   python main.py my_srs.txt -o my_output
   ```

3. **Review Output**
   - Check confidence scores in `uml_summary.json`
   - Review items flagged for human verification

4. **View Diagrams**
   - Open `.puml` files in PlantUML viewer
   - Check `.xml` files for tool integration

5. **Iterate**
   - If results are unsatisfactory, enhance your SRS
   - Add more descriptive text
   - Use clearer relationship indicators
   - Re-run the generator

---

## 📚 Next Steps

1. **Try with Your Own SRS**
   ```bash
   python main.py path/to/your/srs.docx
   ```

2. **Experiment with Configuration**
   - Adjust confidence thresholds
   - Modify scoring weights
   - Enable/disable features

3. **Integrate with Your Workflow**
   - Export to your modeling tool
   - Version control the generated diagrams
   - Automate with CI/CD

4. **Contribute Improvements**
   - Enhance entity extraction
   - Add new diagram types
   - Improve relationship classification

---

## 🆘 Getting Help

- Check the full [README.md](README.md) for detailed documentation
- Review the example in `examples/sample_srs.txt`
- Run `python test_system.py` to verify installation
- Check configuration in `config.json`

---

**Happy Diagramming! 🎉**
