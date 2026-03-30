import re
import sys
import os
import importlib.util

class RingloveEngine:
    def __init__(self):
        self.memory = {}
        self.current_ns = None
        self.RED = "\033[91m"
        self.RESET = "\033[0m"
        self.keywords = {}
        self.line_pointer = 0  # Track current line index
        self.raw_lines = []    # Store lines globally for skipping
        self._load_builtins()

    def report_error(self, error_type, class_name, line_num, col):
        print(f"{self.RED}fatal{self.RESET}: {error_type}")
        print(f"    {class_name}, in line {line_num} and column {col}")
        sys.exit(1)

    def _load_builtins(self):
        # Standard Commands
        self.keywords[r"func\s+set\s*\(ID=\((\w+)\)\)"] = self._cmd_set_ns
        self.keywords[r'print\{"(.*?)",\s*ID\((\w+)\)\}'] = self._cmd_print_decl
        self.keywords[r'print\{(?:\"(.*?)\",\s*)?FromID=\((\w+)\.(\w+)\)\}'] = self._cmd_print_ref
        # New Built-in If Statement
        self.keywords[r"if\((\w+)\.(\w+)\s*==\s*\"(.*?)\"\)\s*\{"] = self._cmd_if

    def _cmd_set_ns(self, match, **kwargs):
        self.current_ns = match.group(1)
        if self.current_ns not in self.memory: self.memory[self.current_ns] = {}

    def _cmd_print_decl(self, match, **kwargs):
        val, var_name = match.groups()
        if self.current_ns: self.memory[self.current_ns][var_name] = val
        print(val)

    def _cmd_print_ref(self, match, **kwargs):
        prefix, ns, var_name = match.groups()
        stored_val = self.memory.get(ns, {}).get(var_name)
        if stored_val is None:
            self.report_error(f"UndefinedID ({ns}.{var_name})", kwargs['class_name'], self.line_pointer + 1, 0)
        print(f"{prefix} {stored_val}" if prefix else stored_val)

    def _cmd_if(self, match, **kwargs):
        ns, var_name, expected = match.groups()
        actual = self.memory.get(ns, {}).get(var_name)
        
        # If condition fails, skip lines until the closing bracket '}'
        if actual != expected:
            brace_count = 1
            while self.line_pointer < len(self.raw_lines) - 1 and brace_count > 0:
                self.line_pointer += 1
                next_line = self.raw_lines[self.line_pointer].strip()
                if "{" in next_line: brace_count += 1
                if "}" in next_line: brace_count -= 1

    def _handle_import(self, line, class_name, line_num):
        match = re.search(r"import\s+([\w\.]+)", line)
        if not match: return
        module_path = match.group(1).replace(".", "/")
        py_path = f"{module_path}.py"
        if os.path.exists(py_path):
            spec = importlib.util.spec_from_file_location("mod", py_path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            if hasattr(mod, 'init'): mod.init(self)
            return
        ri_path = f"{module_path}.ri"
        if os.path.exists(ri_path):
            with open(ri_path, 'r') as f: self.run(f.read())
            return
        self.report_error(f"ModuleNotFound", class_name, line_num, 0)

    def run(self, code):
        self.raw_lines = code.splitlines()
        self.line_pointer = 0
        current_class = "Global"
        
        while self.line_pointer < len(self.raw_lines):
            line = self.raw_lines[self.line_pointer]
            stripped = line.strip()
            
            # Skip empty lines or lone closing braces
            if not stripped or stripped == "}":
                self.line_pointer += 1
                continue
            
            if stripped.startswith("import"):
                self._handle_import(stripped, current_class, self.line_pointer + 1)
                self.line_pointer += 1
                continue

            class_match = re.search(r"class\s*\{(\w+)\}", stripped)
            if class_match:
                current_class = class_match.group(1)
                self.line_pointer += 1
                continue

            matched = False
            for pattern, func in self.keywords.items():
                m = re.search(pattern, stripped)
                if m:
                    func(m, class_name=current_class, line=self.line_pointer + 1)
                    matched = True
                    break
            
            if not matched and "class" not in stripped:
                self.report_error(f"UnknownCommand ({stripped})", current_class, self.line_pointer + 1, 0)
            
            self.line_pointer += 1

def execute(source_code):
    engine = RingloveEngine()
    engine.run(source_code)