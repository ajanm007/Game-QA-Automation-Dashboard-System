Game QA Automated Testing Suite

A complete automated QA testing system for simulated game environments.  
Includes a Python-based test engine, AI-driven risk analysis, automated bug report generator, and a live HTML dashboard for visualizing results.

Features
- Player & environment simulation
- 6+ automated test cases (health, score, boundary, collisions, rewards)
- JSON report generation
- Automated bug report writer
- AI-powered risk assessment (Low/Medium/High)
- HTML dashboard that loads data from `report.json`

Structure
- `qa_testing_tool.py` → Core test engine + report generator  
- `qa_dashboard.html` → Live dashboard UI  
- `report.json` → Auto-generated test results  
- `bug_report.txt` → Auto-generated bug logs  

How to run
1. Run the Python tool:
2. Choose option **4 (Run All & Export)**  
3. Open `qa_dashboard.html` in browser to view dashboard  

Tech Used
- Python
- HTML/CSS/JS
- Simple AI logic for risk scoring  

License
MIT License
