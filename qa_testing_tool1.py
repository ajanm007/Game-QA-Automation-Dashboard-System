import json
from datetime import datetime
from typing import List, Dict, Tuple
import random
import webbrowser
import os


# ============================================================================
# PHASE 1: MOCK GAME SIMULATION
# ============================================================================

class Player:
    """Simulated player object with potential bugs"""
    
    def __init__(self):
        self.health = 100
        self.position = 50  # Starting in middle
        self.score = 0
    
    def move(self, distance: int):
        """Move player by distance (can go out of bounds - BUG!)"""
        self.position += distance
        return self.position
    
    def take_damage(self, amount: int):
        """Reduce health (can go negative - BUG!)"""
        self.health -= amount
        return self.health
    
    def add_score(self, points: int):
        """Add score (can become negative - BUG!)"""
        self.score += points
        return self.score
    
    def heal(self, amount: int):
        """Heal player (can exceed 100 - BUG!)"""
        self.health += amount
        return self.health


class GameEnvironment:
    """Game world with boundaries and zones"""
    
    def __init__(self):
        self.min_boundary = 0
        self.max_boundary = 100
        self.danger_zones = [(20, 30), (70, 80)]
        self.reward_zones = [(45, 55), (90, 95)]
    
    def is_in_bounds(self, position: int) -> bool:
        """Check if position is within boundaries"""
        return self.min_boundary <= position <= self.max_boundary
    
    def is_in_danger_zone(self, position: int) -> bool:
        """Check if position is in danger zone"""
        for start, end in self.danger_zones:
            if start <= position <= end:
                return True
        return False
    
    def is_in_reward_zone(self, position: int) -> bool:
        """Check if position is in reward zone"""
        for start, end in self.reward_zones:
            if start <= position <= end:
                return True
        return False
    
    def check_collision(self, position: int) -> str:
        """Simulate collision detection (buggy implementation)"""
        # BUG: Sometimes fails to detect collisions
        if random.random() < 0.3:  # 30% chance to miss collision
            return "none"
        
        if self.is_in_danger_zone(position):
            return "danger"
        elif self.is_in_reward_zone(position):
            return "reward"
        return "none"


# ============================================================================
# PHASE 2: TEST ENGINE
# ============================================================================

class TestResult:
    """Store individual test result"""
    
    def __init__(self, test_name: str, passed: bool, expected, actual, 
                 error_msg: str = ""):
        self.test_name = test_name
        self.passed = passed
        self.expected = expected
        self.actual = actual
        self.error_msg = error_msg
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def to_dict(self) -> Dict:
        return {
            "test_name": self.test_name,
            "passed": self.passed,
            "expected": str(self.expected),
            "actual": str(self.actual),
            "error_msg": self.error_msg,
            "timestamp": self.timestamp
        }


class TestCase:
    """QA Test Suite for Game Simulation"""
    
    def __init__(self):
        self.results: List[TestResult] = []
        self.player = None
        self.env = None
    
    def setup(self):
        """Initialize fresh game state for each test"""
        self.player = Player()
        self.env = GameEnvironment()
    
    def test_player_movement_boundary(self) -> TestResult:
        """Test: Player should not move outside boundaries"""
        self.setup()
        
        # Test moving beyond max boundary
        self.player.move(60)  # Position: 110 (OUT OF BOUNDS!)
        
        expected = "Position within bounds (0-100)"
        actual = f"Position: {self.player.position}"
        passed = self.env.is_in_bounds(self.player.position)
        
        result = TestResult(
            "Boundary Check - Max Limit",
            passed,
            expected,
            actual,
            "" if passed else "Player moved outside maximum boundary"
        )
        self.results.append(result)
        return result
    
    def test_negative_score(self) -> TestResult:
        """Test: Score should not go below zero"""
        self.setup()
        
        self.player.add_score(-50)  # Score: -50 (INVALID!)
        
        expected = "Score >= 0"
        actual = f"Score: {self.player.score}"
        passed = self.player.score >= 0
        
        result = TestResult(
            "Score Validation - Negative Check",
            passed,
            expected,
            actual,
            "" if passed else "Score became negative"
        )
        self.results.append(result)
        return result
    
    def test_health_limits(self) -> TestResult:
        """Test: Health should stay within 0-100 range"""
        self.setup()
        
        self.player.heal(50)  # Health: 150 (EXCEEDS MAX!)
        
        expected = "Health <= 100"
        actual = f"Health: {self.player.health}"
        passed = self.player.health <= 100
        
        result = TestResult(
            "Health Limit - Max Health Check",
            passed,
            expected,
            actual,
            "" if passed else "Health exceeded maximum limit of 100"
        )
        self.results.append(result)
        return result
    
    def test_health_minimum(self) -> TestResult:
        """Test: Health should not go below zero"""
        self.setup()
        
        self.player.take_damage(150)  # Health: -50 (INVALID!)
        
        expected = "Health >= 0"
        actual = f"Health: {self.player.health}"
        passed = self.player.health >= 0
        
        result = TestResult(
            "Health Limit - Min Health Check",
            passed,
            expected,
            actual,
            "" if passed else "Health went below zero (player is dead but still active)"
        )
        self.results.append(result)
        return result
    
    def test_collision_behavior(self) -> TestResult:
        """Test: Collision detection should be reliable"""
        self.setup()
        
        # Move to known danger zone
        self.player.position = 25  # In danger zone (20-30)
        
        collisions_detected = 0
        attempts = 10
        
        for _ in range(attempts):
            collision = self.env.check_collision(self.player.position)
            if collision == "danger":
                collisions_detected += 1
        
        expected = f"10/10 collisions detected"
        actual = f"{collisions_detected}/{attempts} collisions detected"
        passed = collisions_detected == attempts
        
        result = TestResult(
            "Collision Detection - Consistency",
            passed,
            expected,
            actual,
            "" if passed else f"Collision detection failed {attempts - collisions_detected} times"
        )
        self.results.append(result)
        return result
    
    def test_reward_zone_logic(self) -> TestResult:
        """Test: Reward zones should correctly trigger rewards"""
        self.setup()
        
        # Move to reward zone
        self.player.position = 50  # In reward zone (45-55)
        
        initial_score = self.player.score
        collision = self.env.check_collision(self.player.position)
        
        if collision == "reward":
            self.player.add_score(10)
        
        expected = "Score increased in reward zone"
        actual = f"Initial: {initial_score}, Current: {self.player.score}, Collision: {collision}"
        passed = collision == "reward" and self.player.score > initial_score
        
        result = TestResult(
            "Reward Zone - Score Increase",
            passed,
            expected,
            actual,
            "" if passed else "Reward zone did not trigger correctly"
        )
        self.results.append(result)
        return result
    
    def run_all_tests(self):
        """Execute all test cases"""
        print("\n" + "="*70)
        print("RUNNING QA TEST SUITE")
        print("="*70 + "\n")
        
        self.results = []
        
        tests = [
            self.test_player_movement_boundary,
            self.test_negative_score,
            self.test_health_limits,
            self.test_health_minimum,
            self.test_collision_behavior,
            self.test_reward_zone_logic
        ]
        
        for test in tests:
            result = test()
            status = "✓ PASS" if result.passed else "✗ FAIL"
            print(f"{status} | {result.test_name}")
        
        print("\n" + "="*70)
    
    def get_summary(self) -> Dict:
        """Get test summary statistics"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r.passed)
        failed = total - passed
        
        return {
            "total_tests": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": f"{(passed/total*100):.1f}%" if total > 0 else "0%"
        }
    
    def print_detailed_report(self):
        """Print detailed test results in table format"""
        print("\n" + "="*70)
        print("DETAILED TEST REPORT")
        print("="*70 + "\n")
        
        for result in self.results:
            status = "PASS ✓" if result.passed else "FAIL ✗"
            print(f"Test: {result.test_name}")
            print(f"Status: {status}")
            print(f"Expected: {result.expected}")
            print(f"Actual: {result.actual}")
            if result.error_msg:
                print(f"Error: {result.error_msg}")
            print("-" * 70)


# ============================================================================
# PHASE 3: AI-ASSISTED RISK ASSESSMENT
# ============================================================================

class AIRiskAnalyzer:
    """Simple rule-based AI for risk assessment"""
    
    @staticmethod
    def analyze_risk(failed_count: int) -> str:
        """Determine risk level based on failed tests"""
        if failed_count >= 3:
            return "HIGH"
        elif 1 <= failed_count <= 2:
            return "MEDIUM"
        else:
            return "LOW"
    
    @staticmethod
    def generate_recommendation(risk_level: str) -> str:
        """Generate recommendations based on risk"""
        recommendations = {
            "HIGH": "⚠️  CRITICAL: Multiple test failures detected. Recommend blocking release and immediate bug fixes.",
            "MEDIUM": "⚡ WARNING: Some issues detected. Review and fix before proceeding to next phase.",
            "LOW": "✓ GOOD: All tests passed. System is ready for next testing phase."
        }
        return recommendations.get(risk_level, "Unknown risk level")


# ============================================================================
# PHASE 4: BUG REPORT GENERATOR
# ============================================================================

class BugReportGenerator:
    """Automatically generate bug reports from failed tests"""
    
    @staticmethod
    def generate_report(test_result: TestResult) -> Dict:
        """Generate structured bug report"""
        bug_id = f"BUG-{hash(test_result.test_name) % 10000:04d}"
        
        return {
            "bug_id": bug_id,
            "title": f"[{test_result.test_name}] Test Failed",
            "severity": "High" if "Health" in test_result.test_name or "Boundary" in test_result.test_name else "Medium",
            "status": "Open",
            "reported_date": test_result.timestamp,
            "steps_to_reproduce": BugReportGenerator._generate_steps(test_result),
            "expected_behavior": test_result.expected,
            "actual_behavior": test_result.actual,
            "error_message": test_result.error_msg,
            "priority": "P1" if "Health" in test_result.test_name else "P2"
        }
    
    @staticmethod
    def _generate_steps(test_result: TestResult) -> List[str]:
        """Generate reproduction steps based on test name"""
        steps_map = {
            "Boundary": [
                "1. Initialize player at starting position (50)",
                "2. Move player by +60 units",
                "3. Check if position exceeds maximum boundary (100)",
                "4. Observe that player position is out of bounds"
            ],
            "Score": [
                "1. Initialize player with score = 0",
                "2. Add negative score value (-50)",
                "3. Check current score",
                "4. Observe that score is negative"
            ],
            "Health Limit - Max": [
                "1. Initialize player with health = 100",
                "2. Apply healing (+50)",
                "3. Check current health",
                "4. Observe that health exceeds maximum (150)"
            ],
            "Health Limit - Min": [
                "1. Initialize player with health = 100",
                "2. Apply damage (150)",
                "3. Check current health",
                "4. Observe that health is negative (-50)"
            ],
            "Collision": [
                "1. Place player in known danger zone (position 25)",
                "2. Run collision detection 10 times",
                "3. Count successful detections",
                "4. Observe inconsistent collision detection"
            ],
            "Reward": [
                "1. Place player in reward zone (position 50)",
                "2. Trigger collision detection",
                "3. Check if reward was applied",
                "4. Observe that reward logic failed"
            ]
        }
        
        for key, steps in steps_map.items():
            if key in test_result.test_name:
                return steps
        
        return ["Steps not available"]
    
    @staticmethod
    def write_bug_reports(results: List[TestResult], filename: str = "bug_report.txt"):
        """Write all bug reports to file"""
        failed_results = [r for r in results if not r.passed]
        
        with open(filename, 'w') as f:
            f.write("="*70 + "\n")
            f.write("AUTOMATED BUG REPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total Bugs Found: {len(failed_results)}\n")
            f.write("="*70 + "\n\n")
            
            for result in failed_results:
                bug = BugReportGenerator.generate_report(result)
                
                f.write(f"BUG ID: {bug['bug_id']}\n")
                f.write(f"Title: {bug['title']}\n")
                f.write(f"Severity: {bug['severity']}\n")
                f.write(f"Priority: {bug['priority']}\n")
                f.write(f"Status: {bug['status']}\n")
                f.write(f"Reported: {bug['reported_date']}\n")
                f.write("\nSTEPS TO REPRODUCE:\n")
                for step in bug['steps_to_reproduce']:
                    f.write(f"  {step}\n")
                f.write(f"\nEXPECTED BEHAVIOR:\n  {bug['expected_behavior']}\n")
                f.write(f"\nACTUAL BEHAVIOR:\n  {bug['actual_behavior']}\n")
                f.write(f"\nERROR MESSAGE:\n  {bug['error_message']}\n")
                f.write("\n" + "-"*70 + "\n\n")
        
        print(f"\n✓ Bug report written to: {filename}")


# ============================================================================
# PHASE 5: OUTPUT & REPORTING
# ============================================================================

class ReportExporter:
    """Export test results in multiple formats"""
    
    @staticmethod
    def export_json(test_case: TestCase, filename: str = "report.json"):
        """Export results as JSON"""
        summary = test_case.get_summary()
        risk_level = AIRiskAnalyzer.analyze_risk(summary['failed'])
        
        report = {
            "summary": summary,
            "risk_assessment": {
                "level": risk_level,
                "recommendation": AIRiskAnalyzer.generate_recommendation(risk_level)
            },
            "test_results": [r.to_dict() for r in test_case.results],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"✓ JSON report exported to: {filename}")
    
    @staticmethod
    def print_summary(test_case: TestCase):
        """Print summary with risk assessment"""
        summary = test_case.get_summary()
        risk_level = AIRiskAnalyzer.analyze_risk(summary['failed'])
        
        print("\n" + "="*70)
        print("FINAL TEST SUMMARY")
        print("="*70)
        print(f"Total Tests: {summary['total_tests']}")
        print(f"Passed: {summary['passed']} ✓")
        print(f"Failed: {summary['failed']} ✗")
        print(f"Pass Rate: {summary['pass_rate']}")
        print(f"\nRisk Level: {risk_level}")
        print(f"{AIRiskAnalyzer.generate_recommendation(risk_level)}")
        print("="*70 + "\n")


# ============================================================================
# CLI MENU
# ============================================================================

def display_menu():
    """Display interactive CLI menu"""
    print("\n" + "="*70)
    print("GAME QA TESTING SIMULATION TOOL")
    print("="*70)
    print("\n1. Run All Tests")
    print("2. View Detailed Report")
    print("3. Export Reports (JSON + Bug Report + HTML Dashboard)")
    print("4. Run All & Export Everything")
    print("5. Generate HTML Dashboard Only")
    print("6. Exit")
    print("\n" + "="*70)


class DashboardGenerator:
    """Generate HTML dashboard for visual test results"""
    
    @staticmethod
    def generate_dashboard(test_case: TestCase, filename: str = "index.html"):
        """Create interactive HTML dashboard"""
        summary = test_case.get_summary()
        risk_level = AIRiskAnalyzer.analyze_risk(summary['failed'])
        
        # Determine risk color
        risk_colors = {
            "HIGH": "#ef4444",
            "MEDIUM": "#f59e0b",
            "LOW": "#10b981"
        }
        risk_color = risk_colors.get(risk_level, "#6b7280")
        
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>QA Test Dashboard - Game Testing Results</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        
        .header {{
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            margin-bottom: 30px;
            text-align: center;
        }}
        
        .header h1 {{
            color: #1f2937;
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header p {{
            color: #6b7280;
            font-size: 1.1em;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .stat-card {{
            background: white;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
            text-align: center;
            transition: transform 0.3s ease;
        }}
        
        .stat-card:hover {{
            transform: translateY(-5px);
        }}
        
        .stat-number {{
            font-size: 3em;
            font-weight: bold;
            margin: 10px 0;
        }}
        
        .stat-label {{
            color: #6b7280;
            font-size: 1.1em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .total {{ color: #3b82f6; }}
        .passed {{ color: #10b981; }}
        .failed {{ color: #ef4444; }}
        
        .risk-card {{
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }}
        
        .risk-badge {{
            display: inline-block;
            padding: 10px 30px;
            border-radius: 50px;
            font-size: 1.5em;
            font-weight: bold;
            color: white;
            background: {risk_color};
            margin: 15px 0;
        }}
        
        .risk-recommendation {{
            background: #f3f4f6;
            padding: 20px;
            border-radius: 10px;
            margin-top: 15px;
            border-left: 4px solid {risk_color};
        }}
        
        .results-section {{
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        }}
        
        .results-section h2 {{
            color: #1f2937;
            margin-bottom: 20px;
            font-size: 1.8em;
        }}
        
        .test-table {{
            width: 100%;
            border-collapse: collapse;
        }}
        
        .test-table th {{
            background: #f3f4f6;
            padding: 15px;
            text-align: left;
            font-weight: 600;
            color: #374151;
            border-bottom: 2px solid #e5e7eb;
        }}
        
        .test-table td {{
            padding: 15px;
            border-bottom: 1px solid #e5e7eb;
        }}
        
        .test-table tr:hover {{
            background: #f9fafb;
        }}
        
        .status-badge {{
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: 600;
            font-size: 0.9em;
        }}
        
        .status-pass {{
            background: #d1fae5;
            color: #065f46;
        }}
        
        .status-fail {{
            background: #fee2e2;
            color: #991b1b;
        }}
        
        .error-message {{
            color: #dc2626;
            font-style: italic;
            font-size: 0.9em;
            margin-top: 5px;
        }}
        
        .timestamp {{
            color: #9ca3af;
            font-size: 0.9em;
        }}
        
        .refresh-btn {{
            background: #667eea;
            color: white;
            border: none;
            padding: 12px 30px;
            border-radius: 8px;
            font-size: 1em;
            cursor: pointer;
            margin-top: 20px;
            transition: background 0.3s ease;
        }}
        
        .refresh-btn:hover {{
            background: #5568d3;
        }}
        
        .loading {{
            text-align: center;
            padding: 40px;
            color: #6b7280;
        }}
        
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(20px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        
        .fade-in {{
            animation: fadeIn 0.5s ease;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header fade-in">
            <h1>🎮 Game QA Testing Dashboard</h1>
            <p>Automated Test Results & Risk Assessment</p>
        </div>
        
        <div class="stats-grid fade-in">
            <div class="stat-card">
                <div class="stat-label">Total Tests</div>
                <div class="stat-number total" id="total-tests">-</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Passed</div>
                <div class="stat-number passed" id="passed-tests">-</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Failed</div>
                <div class="stat-number failed" id="failed-tests">-</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Pass Rate</div>
                <div class="stat-number" id="pass-rate" style="color: #8b5cf6;">-</div>
            </div>
        </div>
        
        <div class="risk-card fade-in">
            <h2>🤖 AI Risk Assessment</h2>
            <div class="risk-badge" id="risk-level">-</div>
            <div class="risk-recommendation" id="risk-recommendation">
                Loading risk analysis...
            </div>
        </div>
        
        <div class="results-section fade-in">
            <h2>📊 Detailed Test Results</h2>
            <div id="test-results">
                <div class="loading">Loading test results...</div>
            </div>
            <button class="refresh-btn" onclick="loadTestData()">🔄 Refresh Data</button>
        </div>
    </div>
    
    <script>
        async function loadTestData() {{
            try {{
                const response = await fetch('report.json');
                if (!response.ok) throw new Error('Report not found');
                
                const data = await response.json();
                
                // Update summary stats
                document.getElementById('total-tests').textContent = data.summary.total_tests;
                document.getElementById('passed-tests').textContent = data.summary.passed;
                document.getElementById('failed-tests').textContent = data.summary.failed;
                document.getElementById('pass-rate').textContent = data.summary.pass_rate;
                
                // Update risk assessment
                document.getElementById('risk-level').textContent = data.risk_assessment.level;
                document.getElementById('risk-recommendation').textContent = data.risk_assessment.recommendation;
                
                // Update risk badge color
                const riskColors = {{
                    'HIGH': '#ef4444',
                    'MEDIUM': '#f59e0b',
                    'LOW': '#10b981'
                }};
                document.getElementById('risk-level').style.background = riskColors[data.risk_assessment.level] || '#6b7280';
                document.querySelector('.risk-recommendation').style.borderLeftColor = riskColors[data.risk_assessment.level] || '#6b7280';
                
                // Generate test results table
                let tableHTML = `
                    <table class="test-table">
                        <thead>
                            <tr>
                                <th>Test Name</th>
                                <th>Status</th>
                                <th>Expected</th>
                                <th>Actual</th>
                                <th>Timestamp</th>
                            </tr>
                        </thead>
                        <tbody>
                `;
                
                data.test_results.forEach(test => {{
                    const statusClass = test.passed ? 'status-pass' : 'status-fail';
                    const statusText = test.passed ? '✓ PASS' : '✗ FAIL';
                    const errorHTML = test.error_msg ? `<div class="error-message">${{test.error_msg}}</div>` : '';
                    
                    tableHTML += `
                        <tr>
                            <td><strong>${{test.test_name}}</strong></td>
                            <td><span class="status-badge ${{statusClass}}">${{statusText}}</span></td>
                            <td>${{test.expected}}</td>
                            <td>${{test.actual}}${{errorHTML}}</td>
                            <td class="timestamp">${{test.timestamp}}</td>
                        </tr>
                    `;
                }});
                
                tableHTML += '</tbody></table>';
                document.getElementById('test-results').innerHTML = tableHTML;
                
            }} catch (error) {{
                document.getElementById('test-results').innerHTML = `
                    <div class="loading" style="color: #ef4444;">
                        ❌ Error loading report.json<br>
                        <small>Please run tests first (Option 4 in CLI)</small>
                    </div>
                `;
                console.error('Error loading test data:', error);
            }}
        }}
        
        // Load data on page load
        loadTestData();
        
        // Auto-refresh every 30 seconds
        setInterval(loadTestData, 30000);
    </script>
</body>
</html>"""
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✓ HTML Dashboard generated: {filename}")
        print(f"  → Open in browser to view visual results!")


def main():
    """Main application entry point"""
    test_case = TestCase()
    tests_run = False
    
    while True:
        display_menu()
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == "1":
            test_case.run_all_tests()
            tests_run = True
        
        elif choice == "2":
            if not tests_run:
                print("\n⚠️  Please run tests first (Option 1)")
            else:
                test_case.print_detailed_report()
                ReportExporter.print_summary(test_case)
        
        elif choice == "3":
            if not tests_run:
                print("\n⚠️  Please run tests first (Option 1)")
            else:
                ReportExporter.export_json(test_case)
                BugReportGenerator.write_bug_reports(test_case.results)
                DashboardGenerator.generate_dashboard(test_case)
                print("\n✓ All reports exported successfully!")
        
        elif choice == "4":
            test_case.run_all_tests()
            tests_run = True
            test_case.print_detailed_report()
            ReportExporter.print_summary(test_case)
            ReportExporter.export_json(test_case)
            BugReportGenerator.write_bug_reports(test_case.results)
            DashboardGenerator.generate_dashboard(test_case)
            print("\n✓ Complete test cycle finished!")
            print("\n🌐 Opening dashboard in browser...")
            
            # Auto-open dashboard in browser
            dashboard_path = os.path.abspath("index.html")
            webbrowser.open('file://' + dashboard_path)
            print("✓ Dashboard opened!")
        
        elif choice == "5":
            if tests_run:
                DashboardGenerator.generate_dashboard(test_case)
                print("\n🌐 Opening dashboard in browser...")
                dashboard_path = os.path.abspath("index.html")
                webbrowser.open('file://' + dashboard_path)
                print("✓ Dashboard opened!")
            else:
                print("\n⚠️  Please run tests first (Option 1)")
        
        elif choice == "6":
            print("\n👋 Thank you for using the QA Testing Tool!")
            break
        
        else:
            print("\n❌ Invalid choice. Please enter 1-6.")


if __name__ == "__main__":
    main()