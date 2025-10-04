# agents/div_agent.py
from agents_base import Agent
import subprocess
import json
import sys
import os
import time

def call_div(a, b):
    try:
        # Get the absolute path to the div_server script
        script_dir = os.path.dirname(os.path.abspath(__file__))
        server_path = os.path.join(script_dir, "..", "mcp_servers", "div_server.py")
        server_path = os.path.normpath(server_path)
        
        # Start the MCP server process with stdio communication
        process = subprocess.Popen(
            [sys.executable, server_path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,  # Suppress server startup messages
            text=True,
            cwd=os.path.dirname(script_dir)
        )
        
        # Give server time to start
        time.sleep(0.5)
        
        # Send initialize request
        initialize_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "div_agent", "version": "1.0.0"}
            }
        }
        
        process.stdin.write(json.dumps(initialize_request) + "\n")
        process.stdin.flush()
        
        # Read initialize response
        init_response = process.stdout.readline()
        init_data = json.loads(init_response)
        
        # Send initialized notification
        initialized_notification = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized"
        }
        
        process.stdin.write(json.dumps(initialized_notification) + "\n")
        process.stdin.flush()
        
        # Send tool call request
        call_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "div_tool",
                "arguments": {"a": int(a), "b": int(b)}
            }
        }
        
        process.stdin.write(json.dumps(call_request) + "\n")
        process.stdin.flush()
        
        # Read tool call response
        call_response = process.stdout.readline()
        call_data = json.loads(call_response)
        
        # Clean up process
        process.stdin.close()
        process.terminate()
        process.wait(timeout=2)
        
        if "error" in call_data:
            raise RuntimeError(f"MCP Server error: {call_data['error']}")
        
        # Extract the actual result from the MCP response structure
        result = call_data["result"]
        
        # The MCP server returns: {'content': [...], 'structuredContent': {'result': value}, 'isError': False}
        # We need to extract the actual integer from structuredContent.result
        if isinstance(result, dict) and "structuredContent" in result:
            actual_result = result["structuredContent"]["result"]
            return actual_result
        else:
            # Fallback for simpler response formats
            return result
        
    except Exception as e:
        if 'process' in locals():
            try:
                process.terminate()
                process.wait(timeout=2)
            except:
                pass
        raise RuntimeError(f"Error calling div_tool on MCP server: {e}")

div_agent = Agent(
    name="div_agent", 
    tools=[call_div]
)
