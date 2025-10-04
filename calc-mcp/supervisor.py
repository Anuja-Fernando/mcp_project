# supervisor.py
import subprocess
import time
import re
import atexit # To ensure processes are terminated on exit

# Base Agent class (ensure this is in agents/agents_base.py or defined here)
# For simplicity, I'll put it here. In a real project, keep it in agents_base.py
class Agent:
    def __init__(self, name: str, tools: list):
        self.name = name
        self.tools = tools

    def __add__(self, other):
        combined_name = f"{self.name} + {other.name}"
        combined_tools = self.tools + other.tools
        return Agent(name=combined_name, tools=combined_tools)

# --- Start MCP Servers in Background ---
# Store processes so we can terminate them later
SERVER_PROCESSES = []

def start_mcp_servers():
    server_scripts = {
        "add_server": "mcp_servers/add_server.py",
        "sub_server": "mcp_servers/sub_server.py",
        "mul_server": "mcp_servers/mul_server.py",
        "div_server": "mcp_servers/div_server.py",
    }
    print("Starting MCP servers in the background...")
    for server_name, script_path in server_scripts.items():
        # Use Popen to run in background. DEVNULL suppresses stdout/stderr
        # For debugging, you might want to redirect to a file or actual stdout
        process = subprocess.Popen(
            ["python", script_path],
            stdin=subprocess.PIPE,  # Necessary for FastMCP stdio communication
            stdout=subprocess.DEVNULL, # Suppress server output to keep terminal clean
            stderr=subprocess.DEVNULL  # Suppress server errors
        )
        SERVER_PROCESSES.append(process)
        print(f"  Started {server_name} (PID: {process.pid})")

    # Give servers a moment to start up and listen
    time.sleep(2)
    print("All MCP servers are theoretically running.")

def stop_mcp_servers():
    print("\nStopping MCP servers...")
    for process in SERVER_PROCESSES:
        if process.poll() is None: # Check if process is still running
            process.terminate() # Request termination
            process.wait(timeout=5) # Wait for it to terminate
            if process.poll() is None: # If still not terminated
                process.kill() # Force kill
        print(f"  Stopped process (PID: {process.pid})")
    print("All MCP servers stopped.")

# Register the cleanup function to run when the script exits
atexit.register(stop_mcp_servers)

# --- Import Agents (these will attempt to connect to the just-started servers) ---
from agents.add_agent import add_agent
from agents.sub_agent import sub_agent
from agents.mul_agent import mul_agent
from agents.div_agent import div_agent

# Combine agents (requires __add__ method in Agent class)
supervisor_agent_group = add_agent + sub_agent + mul_agent + div_agent

OPERATOR_MAP = {
    "+": add_agent,
    "-": sub_agent,
    "*": mul_agent,
    "/": div_agent
}

OPERATOR_PRECEDENCE = {
    "+": 1, "-": 1,
    "*": 2, "/": 2
}

def run_expression(expression: str):
    expression = expression.replace(" ", "")
    tokens = re.findall(r'\d+|[+\-*/]', expression)

    output_queue = []
    operator_stack = []

    for token in tokens:
        if token.isdigit():
            output_queue.append(float(token))
        elif token in OPERATOR_PRECEDENCE:
            while (operator_stack and operator_stack[-1] in OPERATOR_PRECEDENCE and
                   OPERATOR_PRECEDENCE[operator_stack[-1]] >= OPERATOR_PRECEDENCE[token]):
                output_queue.append(operator_stack.pop())
            operator_stack.append(token)
        else:
            raise ValueError(f"Invalid token in expression: {token}")

    while operator_stack:
        output_queue.append(operator_stack.pop())

    evaluation_stack = []
    for token in output_queue:
        if isinstance(token, (int, float)):
            evaluation_stack.append(token)
        else:
            if len(evaluation_stack) < 2:
                raise ValueError("Insufficient operands for operator.")
            b = evaluation_stack.pop()
            a = evaluation_stack.pop()

            agent = OPERATOR_MAP[token]
            result = agent.tools[0](a, b) # Call the agent's specific tool
            evaluation_stack.append(result)

    if len(evaluation_stack) != 1:
        raise ValueError("Malformed expression or evaluation error.")

    final_result = evaluation_stack[0]
    return int(final_result) if final_result == int(final_result) else final_result

if __name__ == "__main__":
    start_mcp_servers() # Start all servers before taking input

    while True:
        try:
            expr = input("Enter a math expression (+, -, *, /) or 'exit' to quit: ")
            if expr.lower() == 'exit':
                break
            result = run_expression(expr)
            print(f"Result: {result}")
        except ValueError as e:
            print(f"Error: {e}")
        except RuntimeError as e:
            print(f"Agent communication error: {e}")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

    # stop_mcp_servers() # atexit will handle this when the script truly exits
    print("Exiting calculator. Goodbye!")