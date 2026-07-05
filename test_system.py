"""
SYSTEM TEST - Verify all components are working
Run this after installation to test functionality
"""

import sys
import time
from pathlib import Path
from math_engine.math_system import MathSystem

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test all imports"""
    print("Testing imports...")
    
    try:
        from config import Config
        from core.ai_brain import AIBrain
        from memory.memory_system import MemorySystem
        from voice.voice_system import VoiceSystem
        from security.security_system import SecuritySystem
        from math_engine.math_system import MathSystem
        from agents.agent_system import AgentManager
        from device_sync.sync_system import DeviceSyncSystem
        from osint.osint_system import OSINTSystem
        from visualization.viz_3d import Visualization3D
        from automation.automation_system import AutomationSystem
        
        print("✓ All imports successful")
        return True
    
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

def test_config():
    """Test configuration"""
    print("\nTesting configuration...")
    
    from config import Config
    
    assert Config.BASE_DIR.exists(), "Base directory not created"
    assert Config.DATA_DIR.exists(), "Data directory not created"
    assert Config.MODELS_DIR.exists(), "Models directory not created"
    
    print("✓ Configuration OK")
    return True

def test_memory():
    """Test memory system"""
    print("\nTesting memory system...")
    
    from memory.memory_system import MemorySystem
    
    memory = MemorySystem()
    
    # Test conversation storage
    memory.store_conversation(
        user_input="Test message",
        ai_response="Test response",
        device="test_device"
    )
    
    # Test search
    results = memory.search_memory("test", top_k=1)
    assert len(results) > 0, "Memory search failed"
    
    # Test preferences
    memory.set_preference("test_key", "test_value")
    value = memory.get_preference("test_key")
    assert value == "test_value", "Preference storage failed"
    
    print("✓ Memory system OK")
    return True

def test_math():
    """Test math system"""
    print("\nTesting math system...")
    
    from math_engine.math_system import MathSystem
    
    math_sys = MathSystem()
    
    # Test equation solving
    solution = math_sys.solve_equation("x**2 - 4", "x")
    assert len(solution) > 0, "Equation solving failed"
    print(f"  Solved x^2 - 4 = 0: {solution}")
    
    # Test differentiation
    derivative = math_sys.differentiate("x**2 + 3*x", "x")
    print(f"  d/dx(x^2 + 3x) = {derivative}")
    
    # Test integration
    integral = math_sys.integrate("2*x", "x")
    print(f"  ∫2x dx = {integral}")
    
    print("✓ Math system OK")
    return True

def test_security():
    """Test security system"""
    print("\nTesting security system...")
    
    from security.security_system import SecuritySystem
    
    security = SecuritySystem()
    
    # Test firewall status check
    fw_status = security.check_firewall_status()
    print(f"  Firewall status: {fw_status}")
    
    # Test getting active connections
    connections = security.get_active_connections()
    print(f"  Active connections: {len(connections)}")
    
    print("✓ Security system OK")
    return True

def test_automation():
    """Test automation system"""
    print("\nTesting automation system...")
    
    from automation.automation_system import AutomationSystem
    
    auto = AutomationSystem()
    
    # Test system info
    info = auto.get_system_info()
    print(f"  CPU usage: {info['cpu']['usage']}%")
    print(f"  Memory usage: {info['memory']['used_percent']}%")
    
    # Test process list
    processes = auto.get_running_processes()
    print(f"  Running processes: {len(processes)}")
    
    print("✓ Automation system OK")
    return True

def test_osint():
    """Test OSINT system"""
    print("\nTesting OSINT system...")
    
    from osint.osint_system import OSINTSystem
    
    osint = OSINTSystem()
    
    # Test IP info (using a public IP)
    ip_info = osint.get_ip_info("8.8.8.8")
    if ip_info:
        print(f"  IP 8.8.8.8 info: {ip_info.get('org', 'Unknown')}")
    
    print("✓ OSINT system OK")
    return True

def test_agents():
    """Test agent system"""
    print("\nTesting agent system...")
    
    from agents.agent_system import AgentManager, AgentType
    from core.ai_brain import AIBrain
    from memory.memory_system import MemorySystem
    
    print("  Loading AI brain (this may take a moment)...")
    brain = AIBrain()
    memory = MemorySystem()
    
    agents = AgentManager(brain, memory)
    
    # Deploy test agent
    agent_id = agents.deploy_agent(
        "Test task",
        AgentType.EXECUTOR,
        auto_start=False
    )
    
    status = agents.get_agent_status(agent_id)
    assert status is not None, "Agent deployment failed"
    print(f"  Agent deployed: {agent_id}")
    
    print("✓ Agent system OK")
    return True

def test_visualization():
    """Test visualization system"""
    print("\nTesting visualization system...")
    
    from visualization.viz_3d import Visualization3D
    
    viz = Visualization3D()
    
    # Test creating a simple scatter plot
    points = [(1, 2, 3), (4, 5, 6), (7, 8, 9)]
    output = viz.create_scatter_3d(points, title="Test Plot")
    
    assert Path(output).exists(), "Visualization file not created"
    print(f"  Created visualization: {output}")
    
    print("✓ Visualization system OK")
    return True

def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("AUTONOMOUS AI SYSTEM - COMPONENT TEST")
    print("=" * 60)
    
    tests = [
        ("Imports", test_imports),
        ("Configuration", test_config),
        ("Memory System", test_memory),
        ("Math System", test_math),
        ("Security System", test_security),
        ("Automation System", test_automation),
        ("OSINT System", test_osint),
        ("Agent System", test_agents),
        ("Visualization", test_visualization)
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
                print(f"✗ {name} failed")
        except Exception as e:
            failed += 1
            print(f"✗ {name} failed with error: {e}")
        
        time.sleep(0.5)
    
    print("\n" + "=" * 60)
    print(f"RESULTS: {passed}/{len(tests)} tests passed")
    
    if failed == 0:
        print("✓ ALL SYSTEMS OPERATIONAL")
        print("\nYou can now run: python main.py")
    else:
        print(f"✗ {failed} tests failed")
        print("\nPlease check the errors above and:")
        print("1. Make sure all dependencies are installed: pip install -r requirements.txt")
        print("2. Check that models downloaded correctly")
        print("3. Review logs in .autonomous_ai/logs/")
    
    print("=" * 60)

if __name__ == "__main__":
    run_all_tests()
