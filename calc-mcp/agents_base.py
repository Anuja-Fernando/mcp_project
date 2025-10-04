class Agent:
    def __init__(self, name, tools):
        self.name = name
        self.tools = tools

    def __add__(self, other):
        from agents_base import Supervisor
        if isinstance(other, Agent):
            return Supervisor([self, other])
        elif isinstance(other, Supervisor):
            return Supervisor([self] + other.agents)
        else:
            raise TypeError(f"Cannot add Agent with {type(other)}")


class Supervisor:
    def __init__(self, agents):
        self.agents = agents

    def __add__(self, other):
        if isinstance(other, Agent):
            return Supervisor(self.agents + [other])
        elif isinstance(other, Supervisor):
            return Supervisor(self.agents + other.agents)
        else:
            raise TypeError(f"Cannot add Supervisor with {type(other)}")
