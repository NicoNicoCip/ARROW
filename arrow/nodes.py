from .token import *

class Node():
    def __init__(self, token: Token):
        self.token = token
        
    def to_string(self):
        return self.token.to_string()

class NodeGroup():
    def __init__(self, token: Token = None, left_node: Node = None, right_node: Node = None):
        self.token = token
        self.left_node = left_node
        self.right_node = right_node
        
    def to_string(self):
        return f"[{self.left_node.to_string()} <- {self.token.to_string()} -> {self.right_node.to_string()}]"

class NodeDeclare():
    def __init__(self, token: Token = None, name: Token = None, args: [NodeGroup | Node] = []):
        self.token = token
        self.name = name
        self.args = args
    
    def to_string(self):
        args_str = ", ".join([a.to_string() for a in self.args])
        return f"({self.token.to_string()} {self.name.to_string()} {args_str})"
    
class NodeFunDef():
    def __init__(self, token: Token = None, name: Token = None, args: [NodeGroup | Node] = [], body = []):
        self.token = token
        self.name = name
        self.args = args
        self.body = body
    
    def to_string(self):
        args_str = ", ".join([a.to_string() for a in self.args])
        body_str = "\n".join([a.to_string() for a in self.body])
        return f"({self.token.to_string()} ({self.name.to_string()} {args_str})\n{body_str}\nend )"

class NodeCall():
    def __init__(self, token: Token = None, args: [NodeGroup | Node] = []):
        self.token = token
        self.args = args
    
    def to_string(self):
        args_str = ", ".join([a.to_string() for a in self.args])
        return f"({self.token.to_string()} ({args_str}))"

class NodeTuple():
    def __init__(self, token: Token = None, items: list = []):
        self.token = token
        self.items = items
    
    def to_string(self):
        items_str = ", ".join([a.to_string() for a in self.items])
        return f"({items_str})"

class NodeArray():
    def __init__(self, token: Token = None, items: list = []):
        self.token = token
        self.items = items
    
    def to_string(self):
        items_str = ", ".join([a.to_string() for a in self.items])
        return f"[{items_str}]"
    
class NodeDict():
    def __init__(self, token: Token = None, keys: list = [], values: list = []):
        self.token = token
        self.keys = keys
        self.values = values
    
    def to_string(self):
        pairs = [f"{k.to_string()}: {v.to_string()}" for k, v in zip(self.keys, self.values)]
        return "{" + ", ".join(pairs) + "}"
    
class NodeIndex():
    def __init__(self, token: Token = None, index = None):
        self.token = token
        self.index = index
        
    def to_string(self):
        return f"{self.token.to_string()}[{self.index.to_string()}]"

class NodeMember():
    def __init__(self, token: Token = None, member = None):
        self.token = token
        self.member = member
        
    def to_string(self):
        return f"{self.token.to_string()}.{self.member.to_string()}"