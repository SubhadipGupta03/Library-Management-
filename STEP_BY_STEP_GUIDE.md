# 📚 Step-by-Step Guide: How to Generate UML Diagrams

## 🎯 Complete Process from SRS Document to UML Diagrams

---

## **STEP 1: Prepare Your SRS Document** 📄

### Option A: Use the Example (Quick Start!)
```powershell
# Already provided in the project
# Location: examples\sample_srs.txt
```

### Option B: Create Your Own SRS Document

Create a text file with these sections:

```text
1. Introduction
   - System overview and purpose

2. Actors
   - Administrator
   - User
   - Customer

3. Functional Requirements
   - FR1: Feature description
   - FR2: Another feature

4. Use Cases
   - UC1: Use case name and description
   - UC2: Another use case

5. System Components
   - List your system components
   - Describe relationships
```

**Supported formats:**
- `.txt` (plain text)
- `.docx` (Word document)
- `.pdf` (PDF document)

**Save your file as:** `my_srs.txt` in the `D:\UML` folder

---

## **STEP 2: Run the UML Generator** 🚀

### Method 1: Using Command Line (Recommended)

Open PowerShell in `D:\UML` directory:

```powershell
# Basic usage (uses default output folder)
python main.py examples\sample_srs.txt

# Custom output folder
python main.py my_srs.txt -o my_output

# Skip human review
python main.py my_srs.txt --no-hitl
```

### Method 2: Custom Configuration

Edit `config.json` first:
```json
{
  "processing": {
    "confidence_threshold": 60
  }
}
```

Then run:
```powershell
python main.py my_srs.txt --config config.json
```

---

## **STEP 3: Review the Processing Output** 🔍

The system will show you:

```
✓ Step 1: Preprocessing SRS document...
✓ Step 2: Performing syntactic and semantic analysis...
✓ Step 3: Identifying UML components...
✓ Step 4: Classifying relationships...
✓ Step 5: Calculating confidence scores...
✓ Step 6: Requesting human verification...
  → Items with confidence < 60% will be flagged
✓ Step 7: Generating UML diagrams...
```

---

## **STEP 4: Check Generated Files** 📁

After successful generation, check the `output` folder:

```powershell
cd output
dir
```

You'll see:
- ✅ `class_diagram.puml` - Class diagram
- ✅ `class_diagram.xml` - XML format
- ✅ `usecase_diagram.puml` - Use case diagram
- ✅ `usecase_diagram.xml` - XML format
- ✅ `component_diagram.puml` - Component diagram
- ✅ `uml_summary.json` - Complete data with confidence scores

---

## **STEP 5: View Diagrams Visually** 🎨

### Method A: Web Viewer (Easiest!)

```powershell
# Open the HTML viewer
Start-Process "output\view_diagrams.html"

# Or double-click: output\view_diagrams.html
```

Then:
1. Click "🌐 Online Viewer" tab
2. Click "🌐 Open PlantUML Online" button
3. Copy code from any diagram tab
4. Paste into online editor
5. **See your diagram!** ✨

### Method B: PlantUML Online (Direct)

1. Visit: http://www.plantuml.com/plantuml/uml/
2. Open any `.puml` file in notepad
3. Copy the entire content
4. Paste into the text area
5. Diagram renders automatically!

### Method C: VS Code Extension

Install PlantUML extension:
1. Open VS Code
2. Go to Extensions (Ctrl+Shift+X)
3. Search "PlantUML"
4. Install "PlantUML" by jebbs
5. Open any `.puml` file
6. Press `Alt+D` to preview

### Method D: Generate PNG Images

```powershell
# Install PlantUML CLI
npm install -g node-plantuml

# Generate images
cd output
plantuml class_diagram.puml
plantuml usecase_diagram.puml
plantuml component_diagram.puml

# Opens .png files in default viewer
start class_diagram.png
start usecase_diagram.png
```

---

## **STEP 6: Review Confidence Scores** 📊

Open the JSON summary:
```powershell
code output\uml_summary.json
```

Look for `"confidence"` sections:
- **HIGH (80-100%)**: Trust it! ✅
- **MEDIUM (60-79%)**: Quick review
- **LOW (40-59%)**: Needs review
- **VERY_LOW (0-39%)**: Check carefully

---

## **STEP 7: Make Corrections (If Needed)** ✏️

### Option A: Edit PlantUML Directly
```powershell
code output\class_diagram.puml
```

Make changes and save. Then visualize again.

### Option B: Improve Your SRS
If many items have low confidence:
1. Add more descriptive text
2. Use standard UML keywords
3. Be explicit about relationships
4. Run the generator again

---

## **📋 Complete Example Workflow**

```powershell
# 1. Navigate to project
cd D:\UML

# 2. Create or use SRS document
# (Already have examples\sample_srs.txt)

# 3. Generate UML diagrams
python main.py examples\sample_srs.txt -o output

# 4. Open web viewer
Start-Process "output\view_diagrams.html"

# 5. View diagrams online
# - Click "Online Viewer" tab
# - Click "Open PlantUML Online"
# - Copy & paste code from diagram tabs
# - See visual diagrams!

# 6. Check confidence scores
code output\uml_summary.json

# 7. Done! 🎉
```

---

## **🎯 Quick Commands Reference**

```powershell
# Generate from example
python main.py examples\sample_srs.txt

# Generate from your file
python main.py my_document.txt

# Custom output directory
python main.py my_document.txt -o my_diagrams

# Skip human review
python main.py my_document.txt --no-hitl

# Open web viewer
Start-Process "output\view_diagrams.html"

# View files
cd output
dir

# Open in VS Code
code output\class_diagram.puml
```

---

## **💡 Tips for Better Results**

### 1. Structure Your SRS Properly
```text
Good SRS structure:
- Clear sections (Actors, Use Cases, Requirements)
- Explicit relationships ("User has Account")
- Standard terminology ("extends", "implements")
```

### 2. Use UML Keywords
- For classes: "class", "entity", "component"
- For relationships: "has", "uses", "extends", "implements"
- For actions: "create", "update", "delete", "manage"

### 3. Be Descriptive
```text
❌ Bad: "The system processes data"
✅ Good: "The UserService manages user authentication and validates credentials"
```

---

## **🔧 Troubleshooting**

### Issue: No diagrams generated
```powershell
# Check if dependencies are installed
pip list | Select-String "spacy|docx|PyPDF2"

# Reinstall if needed
pip install spacy python-docx PyPDF2 nltk numpy
python -m spacy download en_core_web_sm
```

### Issue: Low confidence scores
- Add more context to your SRS
- Use standard UML terminology
- Be explicit about relationships
- Run again after improvements

### Issue: Can't view diagrams
- Use online viewer: http://www.plantuml.com/plantuml/uml/
- Or install VS Code PlantUML extension
- Or generate PNGs with: `plantuml diagram.puml`

---

## **📚 What Each File Contains**

| File | Description |
|------|-------------|
| `class_diagram.puml` | Classes, attributes, methods, relationships |
| `usecase_diagram.puml` | Actors and their use cases |
| `component_diagram.puml` | System packages and modules |
| `*.xml` | XML format for tool integration |
| `uml_summary.json` | All data with confidence scores |

---

## **🎓 Learning Resources**

- PlantUML Syntax: https://plantuml.com/
- UML Guide: https://www.uml-diagrams.org/
- Project Documentation: See README.md

---

## **✨ You're Ready!**

Now you know how to:
1. ✅ Prepare an SRS document
2. ✅ Run the UML generator
3. ✅ View generated diagrams
4. ✅ Check confidence scores
5. ✅ Make corrections if needed

**Start generating your UML diagrams now!** 🚀

---

Need help? Check:
- README.md - Full documentation
- QUICKSTART.md - Quick setup guide
- examples/sample_srs.txt - Example SRS
