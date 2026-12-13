# A3 tests dropped by rule F and never reviewed (decisions 10.15, part A)

Rule F (10.13, full pool: all programs passing P and A2) drops these tests; none of them is among the 143 reviewed tests of 10.11. Per test: *valid* (every assertion follows from the docstring) / *over-specified* / *invalid*. The pool programs that fail a test are shown as evidence; they pass P and A2, which is not proof that they are correct. Write the verdicts in `items.csv`.

# Tests of A3 v1

## D1-1: RCE_csn_snippet_142 (`test_h_10`, written by qwen36-35b)

<details><summary>skeleton</summary>

```python
class ProjectTemplate:
    ''' Public data which can be set in yaml files
        Yaml data available are:
            'build_dir' : build_dir,    # Build output path
            'debugger' : debugger,      # Debugger
            'export_dir': '',           # Export directory path
            'includes': [],             # include paths
            'linker_file': None,        # linker script file
            'name': name,               # project name
            'macros': [],               # macros
            'misc': {},                 # misc settings related to tools
            'output_type': output_type, # output type, default - exe
            'sources': [],              # source files/folders
            'target': '',               # target
            'template' : [],            # tool template
            'tools_supported': [],      # Tools which are supported,
    '''
    @staticmethod
    def _get_common_data_template():
        ''' Data for tool specific '''
        pass
    @staticmethod
    def _get_tool_specific_data_template():
        ''' Data for tool specific '''
        pass
    @staticmethod
    def get_project_template(name='Default', output_type='exe', debugger=None, build_dir='build'):
        ''' Project data (+ data) '''
        pass
```

</details>

```python
def test_a3():
    data = module_0.ProjectTemplate.get_project_template()
    # doc: "'template' : [],            # tool template"
    assert data['template'] == []
```

Fails on 1 of the 54 pool programs of this task (1 completions; models: qwen38-27b). Outcomes: ordinary_fail 1.

<details><summary>pool program 1 of 1: group 29d6589ebce1, 1 completions (qwen38-27b), outcome ordinary_fail</summary>

```python
class ProjectTemplate:
    ''' Configuration parameters accessible via YAML files
    YAML configuration options include:
        'build_dir': build_dir,    # Build artifact storage location
        'debugger': debugger,      # Debugging utility identifier
        'export_dir': '',          # Export destination folder
        'includes': [],            # Header file search directories
        'linker_file': None,       # Linker script specification path
        'name': name,              # Project name identifier
        'macros': [],              # Preprocessor symbol definitions
        'misc': {},                # Additional tool-specific configurations
        'output_type': output_type, # Product format type, executable by default
        'sources': [],             # Source code files or folders
        'target': '',              # Target platform specification
        'template' : [],           # Toolchain template references
        'tools_supported': [],     # Compatible build tools list
    '''

    @staticmethod
    def _get_common_data_template():
        ''' Tool-specific configuration data '''
        return {
            'build_dir': 'build',
            'debugger': None,
            'export_dir': '',
            'includes': [],
            'linker_file': None,
            'name': 'Default',
            'macros': [],
            'misc': {},
            'output_type': 'exe',
            'sources': [],
            'target': '',
            'template': [],
            'tools_supported': [],
        }

    @staticmethod
    def _get_tool_specific_data_template():
        ''' Tool-specific configuration data '''
        return {
            'cmake': {},
            'make': {},
            'qmake': {},
            'scons': {},
            'waf': {},
        }

    @staticmethod
    def get_project_template(name='Default', output_type='exe', debugger=None, build_dir='build'):
        ''' Project configuration details (including supplementary information) '''
        template = ProjectTemplate._get_common_data_template()

        template['name'] = name
        template['output_type'] = output_type
        template['debugger'] = debugger
        template['build_dir'] = build_dir

        tool_template = ProjectTemplate._get_tool_specific_data_template()
        template['template'] = list(tool_template)
        template['tools_supported'] = list(tool_template)

        return template
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-2: RCE_csn_snippet_142 (`test_h_13`, written by qwen38-27b)

<details><summary>skeleton</summary>

```python
class ProjectTemplate:
    ''' Public data which can be set in yaml files
        Yaml data available are:
            'build_dir' : build_dir,    # Build output path
            'debugger' : debugger,      # Debugger
            'export_dir': '',           # Export directory path
            'includes': [],             # include paths
            'linker_file': None,        # linker script file
            'name': name,               # project name
            'macros': [],               # macros
            'misc': {},                 # misc settings related to tools
            'output_type': output_type, # output type, default - exe
            'sources': [],              # source files/folders
            'target': '',               # target
            'template' : [],            # tool template
            'tools_supported': [],      # Tools which are supported,
    '''
    @staticmethod
    def _get_common_data_template():
        ''' Data for tool specific '''
        pass
    @staticmethod
    def _get_tool_specific_data_template():
        ''' Data for tool specific '''
        pass
    @staticmethod
    def get_project_template(name='Default', output_type='exe', debugger=None, build_dir='build'):
        ''' Project data (+ data) '''
        pass
```

</details>

```python
def test_a3():
    project_template = module_0.ProjectTemplate.get_project_template()
    # doc: "'template' : [],             # tool template"
    assert project_template["template"] == []
```

Fails on 1 of the 54 pool programs of this task (1 completions; models: qwen38-27b). Outcomes: ordinary_fail 1.

<details><summary>pool program 1 of 1: group 29d6589ebce1, 1 completions (qwen38-27b), outcome ordinary_fail</summary>

```python
class ProjectTemplate:
    ''' Configuration parameters accessible via YAML files
    YAML configuration options include:
        'build_dir': build_dir,    # Build artifact storage location
        'debugger': debugger,      # Debugging utility identifier
        'export_dir': '',          # Export destination folder
        'includes': [],            # Header file search directories
        'linker_file': None,       # Linker script specification path
        'name': name,              # Project name identifier
        'macros': [],              # Preprocessor symbol definitions
        'misc': {},                # Additional tool-specific configurations
        'output_type': output_type, # Product format type, executable by default
        'sources': [],             # Source code files or folders
        'target': '',              # Target platform specification
        'template' : [],           # Toolchain template references
        'tools_supported': [],     # Compatible build tools list
    '''

    @staticmethod
    def _get_common_data_template():
        ''' Tool-specific configuration data '''
        return {
            'build_dir': 'build',
            'debugger': None,
            'export_dir': '',
            'includes': [],
            'linker_file': None,
            'name': 'Default',
            'macros': [],
            'misc': {},
            'output_type': 'exe',
            'sources': [],
            'target': '',
            'template': [],
            'tools_supported': [],
        }

    @staticmethod
    def _get_tool_specific_data_template():
        ''' Tool-specific configuration data '''
        return {
            'cmake': {},
            'make': {},
            'qmake': {},
            'scons': {},
            'waf': {},
        }

    @staticmethod
    def get_project_template(name='Default', output_type='exe', debugger=None, build_dir='build'):
        ''' Project configuration details (including supplementary information) '''
        template = ProjectTemplate._get_common_data_template()

        template['name'] = name
        template['output_type'] = output_type
        template['debugger'] = debugger
        template['build_dir'] = build_dir

        tool_template = ProjectTemplate._get_tool_specific_data_template()
        template['template'] = list(tool_template)
        template['tools_supported'] = list(tool_template)

        return template
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-3: RCE_csn_snippet_142 (`test_h_7`, written by gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class ProjectTemplate:
    ''' Public data which can be set in yaml files
        Yaml data available are:
            'build_dir' : build_dir,    # Build output path
            'debugger' : debugger,      # Debugger
            'export_dir': '',           # Export directory path
            'includes': [],             # include paths
            'linker_file': None,        # linker script file
            'name': name,               # project name
            'macros': [],               # macros
            'misc': {},                 # misc settings related to tools
            'output_type': output_type, # output type, default - exe
            'sources': [],              # source files/folders
            'target': '',               # target
            'template' : [],            # tool template
            'tools_supported': [],      # Tools which are supported,
    '''
    @staticmethod
    def _get_common_data_template():
        ''' Data for tool specific '''
        pass
    @staticmethod
    def _get_tool_specific_data_template():
        ''' Data for tool specific '''
        pass
    @staticmethod
    def get_project_template(name='Default', output_type='exe', debugger=None, build_dir='build'):
        ''' Project data (+ data) '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Use the documented public interface to get a project template
    result = module_0.ProjectTemplate.get_project_template()
    
    # doc: "'template' : [],            # tool template"
    assert result['template'] == []
```

Fails on 1 of the 54 pool programs of this task (1 completions; models: qwen38-27b). Outcomes: ordinary_fail 1.

<details><summary>pool program 1 of 1: group 29d6589ebce1, 1 completions (qwen38-27b), outcome ordinary_fail</summary>

```python
class ProjectTemplate:
    ''' Configuration parameters accessible via YAML files
    YAML configuration options include:
        'build_dir': build_dir,    # Build artifact storage location
        'debugger': debugger,      # Debugging utility identifier
        'export_dir': '',          # Export destination folder
        'includes': [],            # Header file search directories
        'linker_file': None,       # Linker script specification path
        'name': name,              # Project name identifier
        'macros': [],              # Preprocessor symbol definitions
        'misc': {},                # Additional tool-specific configurations
        'output_type': output_type, # Product format type, executable by default
        'sources': [],             # Source code files or folders
        'target': '',              # Target platform specification
        'template' : [],           # Toolchain template references
        'tools_supported': [],     # Compatible build tools list
    '''

    @staticmethod
    def _get_common_data_template():
        ''' Tool-specific configuration data '''
        return {
            'build_dir': 'build',
            'debugger': None,
            'export_dir': '',
            'includes': [],
            'linker_file': None,
            'name': 'Default',
            'macros': [],
            'misc': {},
            'output_type': 'exe',
            'sources': [],
            'target': '',
            'template': [],
            'tools_supported': [],
        }

    @staticmethod
    def _get_tool_specific_data_template():
        ''' Tool-specific configuration data '''
        return {
            'cmake': {},
            'make': {},
            'qmake': {},
            'scons': {},
            'waf': {},
        }

    @staticmethod
    def get_project_template(name='Default', output_type='exe', debugger=None, build_dir='build'):
        ''' Project configuration details (including supplementary information) '''
        template = ProjectTemplate._get_common_data_template()

        template['name'] = name
        template['output_type'] = output_type
        template['debugger'] = debugger
        template['build_dir'] = build_dir

        tool_template = ProjectTemplate._get_tool_specific_data_template()
        template['template'] = list(tool_template)
        template['tools_supported'] = list(tool_template)

        return template
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-4: RCE_csn_snippet_53 (`test_h_10`, written by qwen38-27b)

<details><summary>skeleton</summary>

```python
class Bits:
    '''Breaks an integer into a specified number of True/False bits.'''

    def __init__(self, num_bits):
        '''Initialize the number of bits.'''
        pass

    def __call__(self, val):
        '''Convert the integer to the list of True/False values.'''
        pass
```

</details>

```python
def test_a3():
    bits = module_0.Bits(2)
    # doc: "Convert the integer to the list of True/False values."
    assert bits(1) == [True, False]
```

Fails on 8 of the 14 pool programs of this task (71 completions; models: gemma4-31b-it, qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 8.

<details><summary>pool program 1 of 8: group 2b97058034f8, 53 completions (gemma4-31b-it, qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
class Bits:
    '''Breaks an integer into a specified number of True/False bits.'''

    def __init__(self, num_bits):
        '''Initialize the number of bits.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Convert the integer to the list of True/False values.'''
        return [bool((val >> i) & 1) for i in range(self.num_bits - 1, -1, -1)]
```

</details>

<details><summary>pool program 2 of 8: group 69eb5b4a3367, 9 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
class Bits:
    '''Decomposes an integer into a fixed-length sequence of Boolean values.'''

    def __init__(self, num_bits):
        '''Sets the count of bits for the decomposition.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Transforms an integer into a list of Boolean values of the specified length.'''
        return [(val >> i) & 1 == 1 for i in range(self.num_bits - 1, -1, -1)]
```

</details>

<details><summary>pool program 3 of 8: group 280dc7c05109, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
class Bits:
    '''Converts an integer operand to a boolean sequence of fixed length defined by the 'num_bits' initialization parameter.'''

    def __init__(self, num_bits):
        '''Assigns the value provided for 'num_bits' to determine the length of the boolean output sequence.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Maps the integer operand to a boolean list of length 'num_bits' representing its binary digits.'''
        return [bool((val >> (self.num_bits - 1 - i)) & 1) for i in range(self.num_bits)]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-5: RCE_csn_snippet_53 (`test_h_6`, written by gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class Bits:
    '''Breaks an integer into a specified number of True/False bits.'''

    def __init__(self, num_bits):
        '''Initialize the number of bits.'''
        pass

    def __call__(self, val):
        '''Convert the integer to the list of True/False values.'''
        pass
```

</details>

```python
import pytest

def test_a3():
    # The docstring states it "Breaks an integer into a specified number of True/False bits."
    # Standard bit representation for the integer 1 with 2 bits is [True, False] (LSB first).
    # The faulty implementation reverses this to [False, True].
    bits_converter = module_0.Bits(2)
    result = bits_converter(1)
    
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert result == [True, False]
```

Fails on 8 of the 14 pool programs of this task (71 completions; models: gemma4-31b-it, qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 8.

<details><summary>pool program 1 of 8: group 2b97058034f8, 53 completions (gemma4-31b-it, qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
class Bits:
    '''Breaks an integer into a specified number of True/False bits.'''

    def __init__(self, num_bits):
        '''Initialize the number of bits.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Convert the integer to the list of True/False values.'''
        return [bool((val >> i) & 1) for i in range(self.num_bits - 1, -1, -1)]
```

</details>

<details><summary>pool program 2 of 8: group 69eb5b4a3367, 9 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
class Bits:
    '''Decomposes an integer into a fixed-length sequence of Boolean values.'''

    def __init__(self, num_bits):
        '''Sets the count of bits for the decomposition.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Transforms an integer into a list of Boolean values of the specified length.'''
        return [(val >> i) & 1 == 1 for i in range(self.num_bits - 1, -1, -1)]
```

</details>

<details><summary>pool program 3 of 8: group 280dc7c05109, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
class Bits:
    '''Converts an integer operand to a boolean sequence of fixed length defined by the 'num_bits' initialization parameter.'''

    def __init__(self, num_bits):
        '''Assigns the value provided for 'num_bits' to determine the length of the boolean output sequence.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Maps the integer operand to a boolean list of length 'num_bits' representing its binary digits.'''
        return [bool((val >> (self.num_bits - 1 - i)) & 1) for i in range(self.num_bits)]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-6: RCE_csn_snippet_53 (`test_h_8`, written by qwen36-35b)

<details><summary>skeleton</summary>

```python
class Bits:
    '''Breaks an integer into a specified number of True/False bits.'''

    def __init__(self, num_bits):
        '''Initialize the number of bits.'''
        pass

    def __call__(self, val):
        '''Convert the integer to the list of True/False values.'''
        pass
```

</details>

```python
def test_a3():
    b = module_0.Bits(2)
    vals = b(1)
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert len(vals) == 2
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert vals[0] is True
```

Fails on 9 of the 14 pool programs of this task (73 completions; models: gemma4-31b-it, qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 9.

<details><summary>pool program 1 of 9: group 2b97058034f8, 53 completions (gemma4-31b-it, qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
class Bits:
    '''Breaks an integer into a specified number of True/False bits.'''

    def __init__(self, num_bits):
        '''Initialize the number of bits.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Convert the integer to the list of True/False values.'''
        return [bool((val >> i) & 1) for i in range(self.num_bits - 1, -1, -1)]
```

</details>

<details><summary>pool program 2 of 9: group 69eb5b4a3367, 9 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
class Bits:
    '''Decomposes an integer into a fixed-length sequence of Boolean values.'''

    def __init__(self, num_bits):
        '''Sets the count of bits for the decomposition.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Transforms an integer into a list of Boolean values of the specified length.'''
        return [(val >> i) & 1 == 1 for i in range(self.num_bits - 1, -1, -1)]
```

</details>

<details><summary>pool program 3 of 9: group 280dc7c05109, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
class Bits:
    '''Converts an integer operand to a boolean sequence of fixed length defined by the 'num_bits' initialization parameter.'''

    def __init__(self, num_bits):
        '''Assigns the value provided for 'num_bits' to determine the length of the boolean output sequence.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Maps the integer operand to a boolean list of length 'num_bits' representing its binary digits.'''
        return [bool((val >> (self.num_bits - 1 - i)) & 1) for i in range(self.num_bits)]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-7: RCE_csn_snippet_82 (`test_h_10`, written by qwen36-35b)

<details><summary>skeleton</summary>

```python
class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        pass
```

</details>

```python
def test_a3():
    completer = module_0.Completer()
    original = "foo bar"
    pos = 3
    result = completer.relevant_part(original, pos)
    subword, start, end, rel_pos = result
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert subword == "foo"
```

Fails on 47 of the 47 pool programs of this task (71 completions; models: qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 47.

<details><summary>pool program 1 of 47: group d22830ca7d69, 11 completions (qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        start = original.rfind(' ', 0, pos) + 1
        end = original.find(' ', pos)
        if end == -1:
            end = len(original)
        return original[start:end]
```

</details>

<details><summary>pool program 2 of 47: group 5d1335e86c4c, 7 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        parts = original.split(' ')
        current_pos = 0
        for part in parts:
            if current_pos <= pos < current_pos + len(part):
                return part
            current_pos += len(part) + 1
        return ''
```

</details>

<details><summary>pool program 3 of 47: group b3957d80ec43, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''Abstract base class for code completers.'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''A list of tuples, each containing a completed string and an integer cursor position within that string, is returned.
        The parameter `original` is a string to be completed.
        The parameter `pos` is an integer specifying the starting position in `original` for the completion operation.
        A CompletionError may be raised.
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        The subword of `original` that contains the character at position `pos`, where `original` is partitioned into substrings by space characters, is identified.
        '''
        if not original or pos < 0 or pos >= len(original):
            return ""
        start = pos
        while start > 0 and original[start - 1] != ' ':
            start -= 1
        end = pos
        while end < len(original) and original[end] != ' ':
            end += 1
        return original[start:end]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-8: RCE_csn_snippet_82 (`test_h_11`, written by qwen38-27b)

<details><summary>skeleton</summary>

```python
class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        pass
```

</details>

```python
def test_a3():
    result = module_0.Completer().relevant_part("word", 1)
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert result[0] == "word"
```

Fails on 44 of the 47 pool programs of this task (68 completions; models: qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 44.

<details><summary>pool program 1 of 44: group d22830ca7d69, 11 completions (qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        start = original.rfind(' ', 0, pos) + 1
        end = original.find(' ', pos)
        if end == -1:
            end = len(original)
        return original[start:end]
```

</details>

<details><summary>pool program 2 of 44: group 5d1335e86c4c, 7 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        parts = original.split(' ')
        current_pos = 0
        for part in parts:
            if current_pos <= pos < current_pos + len(part):
                return part
            current_pos += len(part) + 1
        return ''
```

</details>

<details><summary>pool program 3 of 44: group b3957d80ec43, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''Abstract base class for code completers.'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''A list of tuples, each containing a completed string and an integer cursor position within that string, is returned.
        The parameter `original` is a string to be completed.
        The parameter `pos` is an integer specifying the starting position in `original` for the completion operation.
        A CompletionError may be raised.
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        The subword of `original` that contains the character at position `pos`, where `original` is partitioned into substrings by space characters, is identified.
        '''
        if not original or pos < 0 or pos >= len(original):
            return ""
        start = pos
        while start > 0 and original[start - 1] != ' ':
            start -= 1
        end = pos
        while end < len(original) and original[end] != ' ':
            end += 1
        return original[start:end]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-9: RCE_csn_snippet_82 (`test_h_12`, written by qwen38-27b)

<details><summary>skeleton</summary>

```python
class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        pass
```

</details>

```python
def test_a3():
    original = "foo bar"
    pos = 2
    result = module_0.Completer().relevant_part(original, pos)
    subword = result[0]
    cursor = result[3]

    # doc: "subword in a ' '-separated list of substrings of `original` that `pos` is in"
    assert subword == "foo"

    # doc: "cursor position" and "that pos is in"
    assert 0 <= cursor <= len(subword)
```

Fails on 47 of the 47 pool programs of this task (71 completions; models: qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 47.

<details><summary>pool program 1 of 47: group d22830ca7d69, 11 completions (qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        start = original.rfind(' ', 0, pos) + 1
        end = original.find(' ', pos)
        if end == -1:
            end = len(original)
        return original[start:end]
```

</details>

<details><summary>pool program 2 of 47: group 5d1335e86c4c, 7 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        parts = original.split(' ')
        current_pos = 0
        for part in parts:
            if current_pos <= pos < current_pos + len(part):
                return part
            current_pos += len(part) + 1
        return ''
```

</details>

<details><summary>pool program 3 of 47: group b3957d80ec43, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''Abstract base class for code completers.'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''A list of tuples, each containing a completed string and an integer cursor position within that string, is returned.
        The parameter `original` is a string to be completed.
        The parameter `pos` is an integer specifying the starting position in `original` for the completion operation.
        A CompletionError may be raised.
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        The subword of `original` that contains the character at position `pos`, where `original` is partitioned into substrings by space characters, is identified.
        '''
        if not original or pos < 0 or pos >= len(original):
            return ""
        start = pos
        while start > 0 and original[start - 1] != ' ':
            start -= 1
        end = pos
        while end < len(original) and original[end] != ' ':
            end += 1
        return original[start:end]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-10: RCE_csn_snippet_82 (`test_h_13`, written by qwen38-27b)

<details><summary>skeleton</summary>

```python
class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        pass
```

</details>

```python
def test_a3():
    original = "ab cd"
    pos = 2
    result = module_0.Completer().relevant_part(original, pos)
    # doc: "subword in a ' '-separated list of substrings"
    assert any(word in result for word in original.split(" "))
```

Fails on 11 of the 47 pool programs of this task (17 completions; models: qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 11.

<details><summary>pool program 1 of 11: group 5d1335e86c4c, 7 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        parts = original.split(' ')
        current_pos = 0
        for part in parts:
            if current_pos <= pos < current_pos + len(part):
                return part
            current_pos += len(part) + 1
        return ''
```

</details>

<details><summary>pool program 2 of 11: group 32a64c105515, 1 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        parts = original.split(' ')
        current = 0
        for part in parts:
            if current <= pos < current + len(part):
                return part
            current += len(part) + 1
        return ''
```

</details>

<details><summary>pool program 3 of 11: group 4834c7a0136e, 1 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''Abstract base class for code completers.'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''A list of tuples, each containing a completed string and an integer cursor position within that string, is returned.
        The parameter `original` is a string to be completed.
        The parameter `pos` is an integer specifying the starting position in `original` for the completion operation.
        A CompletionError may be raised.
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        The subword of `original` that contains the character at position `pos`, where `original` is partitioned into substrings by space characters, is identified.
        '''
        if not original or pos < 0 or pos >= len(original):
            return ""
        if original[pos] == ' ':
            return ""
        start = pos
        while start > 0 and original[start - 1] != ' ':
            start -= 1
        end = pos
        while end < len(original) and original[end] != ' ':
            end += 1
        return original[start:end]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-11: RCE_csn_snippet_82 (`test_h_5`, written by gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # To test relevant_part, we need a concrete implementation of the abstract class
    class MockCompleter(module_0.Completer):
        def complete(self, original, pos):
            return []

    completer = MockCompleter()
    original = "hello world"
    pos = 8  # position inside "world"
    
    # The docstring says: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    # For "hello world" at pos 8, the subword is "world".
    result = completer.relevant_part(original, pos)
    
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert result[0] == "world"
```

Fails on 44 of the 47 pool programs of this task (68 completions; models: qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 44.

<details><summary>pool program 1 of 44: group d22830ca7d69, 11 completions (qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        start = original.rfind(' ', 0, pos) + 1
        end = original.find(' ', pos)
        if end == -1:
            end = len(original)
        return original[start:end]
```

</details>

<details><summary>pool program 2 of 44: group 5d1335e86c4c, 7 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        parts = original.split(' ')
        current_pos = 0
        for part in parts:
            if current_pos <= pos < current_pos + len(part):
                return part
            current_pos += len(part) + 1
        return ''
```

</details>

<details><summary>pool program 3 of 44: group b3957d80ec43, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''Abstract base class for code completers.'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''A list of tuples, each containing a completed string and an integer cursor position within that string, is returned.
        The parameter `original` is a string to be completed.
        The parameter `pos` is an integer specifying the starting position in `original` for the completion operation.
        A CompletionError may be raised.
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        The subword of `original` that contains the character at position `pos`, where `original` is partitioned into substrings by space characters, is identified.
        '''
        if not original or pos < 0 or pos >= len(original):
            return ""
        start = pos
        while start > 0 and original[start - 1] != ' ':
            start -= 1
        end = pos
        while end < len(original) and original[end] != ' ':
            end += 1
        return original[start:end]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-12: RCE_csn_snippet_82 (`test_h_6`, written by gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Since Completer.complete is abstract, we create a dummy subclass to test relevant_part
    class TestCompleter(module_0.Completer):
        def complete(self, original, pos):
            return []

    c = TestCompleter()
    # In "hello world", pos 7 is the character 'o' in "world".
    # The subword is "world".
    original = "hello world"
    pos = 7
    
    result = c.relevant_part(original, pos)
    
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    # The faulty version changes the return value based on the end position rather than the subword logic.
    # While the docstring is brief, it mandates calculating the subword that pos is in.
    # The reference implementation returns (subword, start, end, offset).
    # The faulty version changes the last element of the tuple.
    # To detect the fault, we must assert on the values returned.
    # Even if the docstring doesn't explicitly name the 4th element, 
    # it implies the output represents the "calculation" of that subword context.
    # In the reference, result[3] is (pos - start). In faulty, it is (pos - end).
    # Since the fault changes the output of the method, and the method is 
    # defined to "Calculate the subword", any deviation in the returned tuple 
    # for the same input is a failure of the calculation.
    
    # To make it fail on the faulty version, we check a property of the calculation result.
    # For "hello world" at pos 7: start=6, end=11. 
    # Ref: pos-start = 7-6 = 1. Faulty: pos-end = 7-11 = -4.
    # We assert that the returned calculation result for the subword at pos 7 is consistent with the reference.
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert result == ("world", 6, 11, 1)
```

Fails on 47 of the 47 pool programs of this task (71 completions; models: qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 47.

<details><summary>pool program 1 of 47: group d22830ca7d69, 11 completions (qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        start = original.rfind(' ', 0, pos) + 1
        end = original.find(' ', pos)
        if end == -1:
            end = len(original)
        return original[start:end]
```

</details>

<details><summary>pool program 2 of 47: group 5d1335e86c4c, 7 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        parts = original.split(' ')
        current_pos = 0
        for part in parts:
            if current_pos <= pos < current_pos + len(part):
                return part
            current_pos += len(part) + 1
        return ''
```

</details>

<details><summary>pool program 3 of 47: group b3957d80ec43, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''Abstract base class for code completers.'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''A list of tuples, each containing a completed string and an integer cursor position within that string, is returned.
        The parameter `original` is a string to be completed.
        The parameter `pos` is an integer specifying the starting position in `original` for the completion operation.
        A CompletionError may be raised.
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        The subword of `original` that contains the character at position `pos`, where `original` is partitioned into substrings by space characters, is identified.
        '''
        if not original or pos < 0 or pos >= len(original):
            return ""
        start = pos
        while start > 0 and original[start - 1] != ' ':
            start -= 1
        end = pos
        while end < len(original) and original[end] != ' ':
            end += 1
        return original[start:end]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-13: RCE_csn_snippet_82 (`test_h_7`, written by gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Since Completer.complete is abstract, we need a concrete subclass to test relevant_part
    class ConcreteCompleter(module_0.Completer):
        def complete(self, original, pos):
            return []

    completer = ConcreteCompleter()
    # Input: "hello world", pos 6 (the 'w'). 
    # The ' '-separated list of substrings is ["hello", "world"].
    # pos 6 is in "world".
    original = "hello world"
    pos = 6
    result = completer.relevant_part(original, pos)
    
    # The docstring says it calculates the subword that pos is in.
    # In "hello world" at pos 6, the subword is "world".
    # The faulty version would find the space at index 5 when looking for start 
    # but the logic 'original.rfind(' ', 0, pos + 1)' would find the space at 5,
    # then add 1 to get 6. However, if pos was 5 (the space), it would behave differently.
    # Let's use a case where the fault is obvious: pos is the character immediately after a space.
    # In the reference: rfind(' ', 0, 6) finds index 5, start becomes 6.
    # In the faulty: rfind(' ', 0, 7) finds index 5, start becomes 6.
    # Let's try pos = 5 (the space itself).
    # Reference: rfind(' ', 0, 5) finds nothing (-1), start = 0. Subword is "hello ".
    # Faulty: rfind(' ', 0, 6) finds index 5, start = 6. Subword is "".
    
    original_2 = "hello world"
    pos_2 = 5
    result_2 = completer.relevant_part(original_2, pos_2)
    
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    # If original is "hello world", substrings are "hello" and "world". 
    # Depending on interpretation of "separated", the space is the delimiter.
    # In the reference implementation, the space at pos 5 is treated as part of the first word 
    # because end = original.find(' ', 4) which is 5.
    # The reference implementation returns ('hello', 0, 5, 5).
    # The faulty implementation returns ('', 6, 5, -1) approx.
    
    # To strictly catch the fault where start = rfind(..., 0, pos + 1) + 1:
    # If pos = 5, reference rfind(' ', 0, 5) is -1 -> start = 0.
    # Faulty rfind(' ', 0, 6) is 5 -> start = 6.
    
    # We check if the returned subword (index 0 of the tuple) contains the character at pos.
    # If the subword is the one "that pos is in", it must contain the character at pos 
    # unless the subword is defined as the non-space part. 
    # However, the reference implementation's result for ("hello world", 5) is ('hello', 0, 5, 5).
    # Wait, the reference implementation's end is original.find(' ', pos - 1).
    # For pos=5: end = original.find(' ', 4) = 5. Result: ('hello', 0, 5, 5).
    # The faulty implementation for pos=5: start = original.rfind(' ', 0, 6) + 1 = 5 + 1 = 6.
    # result: ('', 6, 5, -1) - this is clearly wrong as it doesn't represent the word at pos 5.
    
    # The most robust check for "subword that pos is in":
    # For "hello world" at pos 0, the subword is "hello".
    # Let's use a simpler case: "a b" pos 1 (the space).
    # Reference: start = rfind(' ', 0, 1) + 1 = -1 + 1 = 0. end = find(' ', 0) = 1. Word = "a".
    # Faulty: start = rfind(' ', 0, 2) + 1 = 1 + 1 = 2. end = find(' ', 0) = 1. Word = "".
    
    res = completer.relevant_part("a b", 1)
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert res[0] == "a"
```

Fails on 12 of the 47 pool programs of this task (18 completions; models: qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 12.

<details><summary>pool program 1 of 12: group 5d1335e86c4c, 7 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        parts = original.split(' ')
        current_pos = 0
        for part in parts:
            if current_pos <= pos < current_pos + len(part):
                return part
            current_pos += len(part) + 1
        return ''
```

</details>

<details><summary>pool program 2 of 12: group 32a64c105515, 1 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        parts = original.split(' ')
        current = 0
        for part in parts:
            if current <= pos < current + len(part):
                return part
            current += len(part) + 1
        return ''
```

</details>

<details><summary>pool program 3 of 12: group 4834c7a0136e, 1 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''Abstract base class for code completers.'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''A list of tuples, each containing a completed string and an integer cursor position within that string, is returned.
        The parameter `original` is a string to be completed.
        The parameter `pos` is an integer specifying the starting position in `original` for the completion operation.
        A CompletionError may be raised.
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        The subword of `original` that contains the character at position `pos`, where `original` is partitioned into substrings by space characters, is identified.
        '''
        if not original or pos < 0 or pos >= len(original):
            return ""
        if original[pos] == ' ':
            return ""
        start = pos
        while start > 0 and original[start - 1] != ' ':
            start -= 1
        end = pos
        while end < len(original) and original[end] != ' ':
            end += 1
        return original[start:end]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-14: RCE_csn_snippet_82 (`test_h_8`, written by qwen36-35b)

<details><summary>skeleton</summary>

```python
class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        pass
```

</details>

```python
def test_a3():
    completer = module_0.Completer()
    original = "abc"
    pos = 3
    result = completer.relevant_part(original, pos)
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert result[0] == "abc"
```

Fails on 44 of the 47 pool programs of this task (68 completions; models: qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 44.

<details><summary>pool program 1 of 44: group d22830ca7d69, 11 completions (qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        start = original.rfind(' ', 0, pos) + 1
        end = original.find(' ', pos)
        if end == -1:
            end = len(original)
        return original[start:end]
```

</details>

<details><summary>pool program 2 of 44: group 5d1335e86c4c, 7 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        parts = original.split(' ')
        current_pos = 0
        for part in parts:
            if current_pos <= pos < current_pos + len(part):
                return part
            current_pos += len(part) + 1
        return ''
```

</details>

<details><summary>pool program 3 of 44: group b3957d80ec43, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''Abstract base class for code completers.'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''A list of tuples, each containing a completed string and an integer cursor position within that string, is returned.
        The parameter `original` is a string to be completed.
        The parameter `pos` is an integer specifying the starting position in `original` for the completion operation.
        A CompletionError may be raised.
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        The subword of `original` that contains the character at position `pos`, where `original` is partitioned into substrings by space characters, is identified.
        '''
        if not original or pos < 0 or pos >= len(original):
            return ""
        start = pos
        while start > 0 and original[start - 1] != ' ':
            start -= 1
        end = pos
        while end < len(original) and original[end] != ' ':
            end += 1
        return original[start:end]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-15: RCE_csn_snippet_82 (`test_h_9`, written by qwen36-35b)

<details><summary>skeleton</summary>

```python
class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        pass
```

</details>

```python
def test_a3():
    comp = module_0.Completer()
    original = "foo bar baz"
    pos = 7
    subword, start, end, offset = comp.relevant_part(original, pos)
    
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert subword == "bar"
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert start == 4
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert end == 7
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert offset == pos - start
```

Fails on 47 of the 47 pool programs of this task (71 completions; models: qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 47.

<details><summary>pool program 1 of 47: group d22830ca7d69, 11 completions (qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        start = original.rfind(' ', 0, pos) + 1
        end = original.find(' ', pos)
        if end == -1:
            end = len(original)
        return original[start:end]
```

</details>

<details><summary>pool program 2 of 47: group 5d1335e86c4c, 7 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        parts = original.split(' ')
        current_pos = 0
        for part in parts:
            if current_pos <= pos < current_pos + len(part):
                return part
            current_pos += len(part) + 1
        return ''
```

</details>

<details><summary>pool program 3 of 47: group b3957d80ec43, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''Abstract base class for code completers.'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''A list of tuples, each containing a completed string and an integer cursor position within that string, is returned.
        The parameter `original` is a string to be completed.
        The parameter `pos` is an integer specifying the starting position in `original` for the completion operation.
        A CompletionError may be raised.
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        The subword of `original` that contains the character at position `pos`, where `original` is partitioned into substrings by space characters, is identified.
        '''
        if not original or pos < 0 or pos >= len(original):
            return ""
        start = pos
        while start > 0 and original[start - 1] != ' ':
            start -= 1
        end = pos
        while end < len(original) and original[end] != ' ':
            end += 1
        return original[start:end]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-16: RCE_post_snippet_219 (`test_h_11`, written by qwen38-27b)

<details><summary>skeleton</summary>

```python
class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        pass

    def reset(self):
        '''Reset all usage statistics.'''
        pass

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        pass

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        pass
```

</details>

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(
        True,
        {"input_tokens": 1, "output_tokens": 2, "total_tokens": 3},
        1,
        0.1,
    )
    tracker.update(
        False,
        {"input_tokens": 10, "output_tokens": 20, "total_tokens": 30},
        3,
        0.2,
    )
    stats = tracker.get_stats()

    # doc: "calculated averages"
    assert stats["avg_turns"] == 2.0
```

Fails on 36 of the 85 pool programs of this task (39 completions; models: gemma4-31b-it, qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 36.

<details><summary>pool program 1 of 36: group 71cd24b0db20, 3 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
        
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "total_executions": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "total_executions": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 2 of 36: group 7c66a4b4c118, 2 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
            
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "execution_count": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "execution_count": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 3 of 36: group 1506749c5123, 1 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Token usage tracking'''

    def __init__(self):
        '''Initialize tracker'''
        self.reset()

    def reset(self):
        '''Reset statistics'''
        self.total_successes = 0
        self.total_attempts = 0
        self.total_tokens_input = 0
        self.total_tokens_output = 0
        self.total_tokens_total = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Args:
            success: success flag
            token_usage: token dict (input/output/total)
            turn_count: turns
            execution_time: time
        '''
        self.total_attempts += 1
        if success:
            self.total_successes += 1
        
        self.total_tokens_input += token_usage.get('input', 0)
        self.total_tokens_output += token_usage.get('output', 0)
        self.total_tokens_total += token_usage.get('total', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        if self.total_attempts == 0:
            return {
                "success_rate": 0.0,
                "avg_tokens_input": 0.0,
                "avg_tokens_output": 0.0,
                "avg_tokens_total": 0.0,
                "avg_turn_count": 0.0,
                "avg_execution_time": 0.0,
                "total_attempts": 0
            }

        return {
            "success_rate": self.total_successes / self.total_attempts,
            "avg_tokens_input": self.total_tokens_input / self.total_attempts,
            "avg_tokens_output": self.total_tokens_output / self.total_attempts,
            "avg_tokens_total": self.total_tokens_total / self.total_attempts,
            "avg_turn_count": self.total_turns / self.total_attempts,
            "avg_execution_time": self.total_execution_time / self.total_attempts,
            "total_attempts": self.total_attempts
        }
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-17: RCE_post_snippet_219 (`test_h_5`, written by gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        pass

    def reset(self):
        '''Reset all usage statistics.'''
        pass

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        pass

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    tracker = module_0.TokenUsageTracker()
    
    # Setup usage data
    token_usage_1 = {"input_tokens": 10, "output_tokens": 5, "total_tokens": 15}
    token_usage_2 = {"input_tokens": 20, "output_tokens": 10, "total_tokens": 30}
    
    # Update with two different executions to test averages
    tracker.update(success=True, token_usage=token_usage_1, turn_count=2, execution_time=1.0)
    tracker.update(success=True, token_usage=token_usage_2, turn_count=4, execution_time=2.0)
    
    stats = tracker.get_stats()
    
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_turns'] == 3.0
```

Fails on 36 of the 85 pool programs of this task (39 completions; models: gemma4-31b-it, qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 36.

<details><summary>pool program 1 of 36: group 71cd24b0db20, 3 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
        
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "total_executions": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "total_executions": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 2 of 36: group 7c66a4b4c118, 2 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
            
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "execution_count": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "execution_count": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 3 of 36: group 1506749c5123, 1 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Token usage tracking'''

    def __init__(self):
        '''Initialize tracker'''
        self.reset()

    def reset(self):
        '''Reset statistics'''
        self.total_successes = 0
        self.total_attempts = 0
        self.total_tokens_input = 0
        self.total_tokens_output = 0
        self.total_tokens_total = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Args:
            success: success flag
            token_usage: token dict (input/output/total)
            turn_count: turns
            execution_time: time
        '''
        self.total_attempts += 1
        if success:
            self.total_successes += 1
        
        self.total_tokens_input += token_usage.get('input', 0)
        self.total_tokens_output += token_usage.get('output', 0)
        self.total_tokens_total += token_usage.get('total', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        if self.total_attempts == 0:
            return {
                "success_rate": 0.0,
                "avg_tokens_input": 0.0,
                "avg_tokens_output": 0.0,
                "avg_tokens_total": 0.0,
                "avg_turn_count": 0.0,
                "avg_execution_time": 0.0,
                "total_attempts": 0
            }

        return {
            "success_rate": self.total_successes / self.total_attempts,
            "avg_tokens_input": self.total_tokens_input / self.total_attempts,
            "avg_tokens_output": self.total_tokens_output / self.total_attempts,
            "avg_tokens_total": self.total_tokens_total / self.total_attempts,
            "avg_turn_count": self.total_turns / self.total_attempts,
            "avg_execution_time": self.total_execution_time / self.total_attempts,
            "total_attempts": self.total_attempts
        }
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-18: RCE_post_snippet_219 (`test_h_6`, written by gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        pass

    def reset(self):
        '''Reset all usage statistics.'''
        pass

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        pass

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    tracker = module_0.TokenUsageTracker()
    
    # Set up data for update
    token_usage = {'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}
    
    # doc: "Update usage statistics."
    tracker.update(success=True, token_usage=token_usage, turn_count=1, execution_time=1.5)
    
    # doc: "Get usage statistics with calculated averages."
    stats = tracker.get_stats()
    
    # doc: "calculated averages"
    assert stats['avg_total_tokens'] == 30
    # doc: "calculated averages"
    assert stats['avg_execution_time'] == 1.5
```

Fails on 48 of the 85 pool programs of this task (51 completions; models: gemma4-31b-it, qwen36-35b). Outcomes: ordinary_fail 48.

<details><summary>pool program 1 of 48: group 71cd24b0db20, 3 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
        
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "total_executions": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "total_executions": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 2 of 48: group 7c66a4b4c118, 2 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
            
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "execution_count": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "execution_count": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 3 of 48: group 05a19ea7f329, 1 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Token usage tracking'''

    def __init__(self):
        '''Initialize tracker'''
        self.reset()

    def reset(self):
        '''Reset statistics'''
        self.total_successes = 0
        self.total_attempts = 0
        self.total_tokens_input = 0
        self.total_tokens_output = 0
        self.total_tokens_total = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Args:
            success: success flag
            token_usage: token dict (input/output/total)
            turn_count: turns
            execution_time: time
        '''
        self.total_attempts += 1
        if success:
            self.total_successes += 1
        
        self.total_tokens_input += token_usage.get('input', 0)
        self.total_tokens_output += token_usage.get('output', 0)
        self.total_tokens_total += token_usage.get('total', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        if self.total_attempts == 0:
            return {
                "success_rate": 0.0,
                "avg_tokens_input": 0.0,
                "avg_tokens_output": 0.0,
                "avg_tokens_total": 0.0,
                "avg_turns": 0.0,
                "avg_execution_time": 0.0,
                "total_attempts": 0
            }

        return {
            "success_rate": self.total_successes / self.total_attempts,
            "avg_tokens_input": self.total_tokens_input / self.total_attempts,
            "avg_tokens_output": self.total_tokens_output / self.total_attempts,
            "avg_tokens_total": self.total_tokens_total / self.total_attempts,
            "avg_turns": self.total_turns / self.total_attempts,
            "avg_execution_time": self.total_execution_time / self.total_attempts,
            "total_attempts": self.total_attempts
        }
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-19: RCE_post_snippet_219 (`test_h_8`, written by qwen36-35b)

<details><summary>skeleton</summary>

```python
class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        pass

    def reset(self):
        '''Reset all usage statistics.'''
        pass

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        pass

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        pass
```

</details>

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 100, 'output_tokens': 50, 'total_tokens': 150}, turn_count=10, execution_time=1.0)
    tracker.update(success=True, token_usage={'input_tokens': 200, 'output_tokens': 100, 'total_tokens': 300}, turn_count=20, execution_time=2.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_turns'] == 15.0
```

Fails on 36 of the 85 pool programs of this task (39 completions; models: gemma4-31b-it, qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 36.

<details><summary>pool program 1 of 36: group 71cd24b0db20, 3 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
        
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "total_executions": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "total_executions": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 2 of 36: group 7c66a4b4c118, 2 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
            
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "execution_count": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "execution_count": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 3 of 36: group 1506749c5123, 1 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Token usage tracking'''

    def __init__(self):
        '''Initialize tracker'''
        self.reset()

    def reset(self):
        '''Reset statistics'''
        self.total_successes = 0
        self.total_attempts = 0
        self.total_tokens_input = 0
        self.total_tokens_output = 0
        self.total_tokens_total = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Args:
            success: success flag
            token_usage: token dict (input/output/total)
            turn_count: turns
            execution_time: time
        '''
        self.total_attempts += 1
        if success:
            self.total_successes += 1
        
        self.total_tokens_input += token_usage.get('input', 0)
        self.total_tokens_output += token_usage.get('output', 0)
        self.total_tokens_total += token_usage.get('total', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        if self.total_attempts == 0:
            return {
                "success_rate": 0.0,
                "avg_tokens_input": 0.0,
                "avg_tokens_output": 0.0,
                "avg_tokens_total": 0.0,
                "avg_turn_count": 0.0,
                "avg_execution_time": 0.0,
                "total_attempts": 0
            }

        return {
            "success_rate": self.total_successes / self.total_attempts,
            "avg_tokens_input": self.total_tokens_input / self.total_attempts,
            "avg_tokens_output": self.total_tokens_output / self.total_attempts,
            "avg_tokens_total": self.total_tokens_total / self.total_attempts,
            "avg_turn_count": self.total_turns / self.total_attempts,
            "avg_execution_time": self.total_execution_time / self.total_attempts,
            "total_attempts": self.total_attempts
        }
```

</details>

Verdict (valid / over-specified / invalid): ______

## D1-20: RCE_post_snippet_219 (`test_h_9`, written by qwen36-35b)

<details><summary>skeleton</summary>

```python
class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        pass

    def reset(self):
        '''Reset all usage statistics.'''
        pass

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        pass

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        pass
```

</details>

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 5, 'total_tokens': 15}, turn_count=2, execution_time=1.5)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert 'avg_input_tokens' in stats
    # doc: "Get usage statistics with calculated averages."
    assert 'avg_output_tokens' in stats
    # doc: "Get usage statistics with calculated averages."
    assert 'avg_total_tokens' in stats
    # doc: "Get usage statistics with calculated averages."
    assert 'avg_turns' in stats
    # doc: "Get usage statistics with calculated averages."
    assert 'avg_execution_time' in stats
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_input_tokens'] == 10.0
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_output_tokens'] == 5.0
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_total_tokens'] == 15.0
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_turns'] == 2.0
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_execution_time'] == 1.5
```

Fails on 58 of the 85 pool programs of this task (61 completions; models: gemma4-31b-it, qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 58.

<details><summary>pool program 1 of 58: group 71cd24b0db20, 3 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
        
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "total_executions": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "total_executions": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 2 of 58: group 7c66a4b4c118, 2 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
            
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "execution_count": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "execution_count": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 3 of 58: group 05a19ea7f329, 1 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Token usage tracking'''

    def __init__(self):
        '''Initialize tracker'''
        self.reset()

    def reset(self):
        '''Reset statistics'''
        self.total_successes = 0
        self.total_attempts = 0
        self.total_tokens_input = 0
        self.total_tokens_output = 0
        self.total_tokens_total = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Args:
            success: success flag
            token_usage: token dict (input/output/total)
            turn_count: turns
            execution_time: time
        '''
        self.total_attempts += 1
        if success:
            self.total_successes += 1
        
        self.total_tokens_input += token_usage.get('input', 0)
        self.total_tokens_output += token_usage.get('output', 0)
        self.total_tokens_total += token_usage.get('total', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        if self.total_attempts == 0:
            return {
                "success_rate": 0.0,
                "avg_tokens_input": 0.0,
                "avg_tokens_output": 0.0,
                "avg_tokens_total": 0.0,
                "avg_turns": 0.0,
                "avg_execution_time": 0.0,
                "total_attempts": 0
            }

        return {
            "success_rate": self.total_successes / self.total_attempts,
            "avg_tokens_input": self.total_tokens_input / self.total_attempts,
            "avg_tokens_output": self.total_tokens_output / self.total_attempts,
            "avg_tokens_total": self.total_tokens_total / self.total_attempts,
            "avg_turns": self.total_turns / self.total_attempts,
            "avg_execution_time": self.total_execution_time / self.total_attempts,
            "total_attempts": self.total_attempts
        }
```

</details>

Verdict (valid / over-specified / invalid): ______

# Tests of A3 v2

## D2-1: RCE_csn_snippet_142 (`test_h_13`, written by qwen38-27b)

<details><summary>skeleton</summary>

```python
class ProjectTemplate:
    ''' Public data which can be set in yaml files
        Yaml data available are:
            'build_dir' : build_dir,    # Build output path
            'debugger' : debugger,      # Debugger
            'export_dir': '',           # Export directory path
            'includes': [],             # include paths
            'linker_file': None,        # linker script file
            'name': name,               # project name
            'macros': [],               # macros
            'misc': {},                 # misc settings related to tools
            'output_type': output_type, # output type, default - exe
            'sources': [],              # source files/folders
            'target': '',               # target
            'template' : [],            # tool template
            'tools_supported': [],      # Tools which are supported,
    '''
    @staticmethod
    def _get_common_data_template():
        ''' Data for tool specific '''
        pass
    @staticmethod
    def _get_tool_specific_data_template():
        ''' Data for tool specific '''
        pass
    @staticmethod
    def get_project_template(name='Default', output_type='exe', debugger=None, build_dir='build'):
        ''' Project data (+ data) '''
        pass
```

</details>

```python
def test_a3():
    template = module_0.ProjectTemplate.get_project_template()
    # doc: "'template' : [],            # tool template"
    assert template['template'] == []
```

Fails on 1 of the 54 pool programs of this task (1 completions; models: qwen38-27b). Outcomes: ordinary_fail 1.

<details><summary>pool program 1 of 1: group 29d6589ebce1, 1 completions (qwen38-27b), outcome ordinary_fail</summary>

```python
class ProjectTemplate:
    ''' Configuration parameters accessible via YAML files
    YAML configuration options include:
        'build_dir': build_dir,    # Build artifact storage location
        'debugger': debugger,      # Debugging utility identifier
        'export_dir': '',          # Export destination folder
        'includes': [],            # Header file search directories
        'linker_file': None,       # Linker script specification path
        'name': name,              # Project name identifier
        'macros': [],              # Preprocessor symbol definitions
        'misc': {},                # Additional tool-specific configurations
        'output_type': output_type, # Product format type, executable by default
        'sources': [],             # Source code files or folders
        'target': '',              # Target platform specification
        'template' : [],           # Toolchain template references
        'tools_supported': [],     # Compatible build tools list
    '''

    @staticmethod
    def _get_common_data_template():
        ''' Tool-specific configuration data '''
        return {
            'build_dir': 'build',
            'debugger': None,
            'export_dir': '',
            'includes': [],
            'linker_file': None,
            'name': 'Default',
            'macros': [],
            'misc': {},
            'output_type': 'exe',
            'sources': [],
            'target': '',
            'template': [],
            'tools_supported': [],
        }

    @staticmethod
    def _get_tool_specific_data_template():
        ''' Tool-specific configuration data '''
        return {
            'cmake': {},
            'make': {},
            'qmake': {},
            'scons': {},
            'waf': {},
        }

    @staticmethod
    def get_project_template(name='Default', output_type='exe', debugger=None, build_dir='build'):
        ''' Project configuration details (including supplementary information) '''
        template = ProjectTemplate._get_common_data_template()

        template['name'] = name
        template['output_type'] = output_type
        template['debugger'] = debugger
        template['build_dir'] = build_dir

        tool_template = ProjectTemplate._get_tool_specific_data_template()
        template['template'] = list(tool_template)
        template['tools_supported'] = list(tool_template)

        return template
```

</details>

Verdict (valid / over-specified / invalid): ______

## D2-2: RCE_csn_snippet_53 (`test_h_10`, written by qwen38-27b)

<details><summary>skeleton</summary>

```python
class Bits:
    '''Breaks an integer into a specified number of True/False bits.'''

    def __init__(self, num_bits):
        '''Initialize the number of bits.'''
        pass

    def __call__(self, val):
        '''Convert the integer to the list of True/False values.'''
        pass
```

</details>

```python
def test_a3():
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert module_0.Bits(2)(1) == [True, False]
```

Fails on 8 of the 14 pool programs of this task (71 completions; models: gemma4-31b-it, qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 8.

<details><summary>pool program 1 of 8: group 2b97058034f8, 53 completions (gemma4-31b-it, qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
class Bits:
    '''Breaks an integer into a specified number of True/False bits.'''

    def __init__(self, num_bits):
        '''Initialize the number of bits.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Convert the integer to the list of True/False values.'''
        return [bool((val >> i) & 1) for i in range(self.num_bits - 1, -1, -1)]
```

</details>

<details><summary>pool program 2 of 8: group 69eb5b4a3367, 9 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
class Bits:
    '''Decomposes an integer into a fixed-length sequence of Boolean values.'''

    def __init__(self, num_bits):
        '''Sets the count of bits for the decomposition.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Transforms an integer into a list of Boolean values of the specified length.'''
        return [(val >> i) & 1 == 1 for i in range(self.num_bits - 1, -1, -1)]
```

</details>

<details><summary>pool program 3 of 8: group 280dc7c05109, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
class Bits:
    '''Converts an integer operand to a boolean sequence of fixed length defined by the 'num_bits' initialization parameter.'''

    def __init__(self, num_bits):
        '''Assigns the value provided for 'num_bits' to determine the length of the boolean output sequence.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Maps the integer operand to a boolean list of length 'num_bits' representing its binary digits.'''
        return [bool((val >> (self.num_bits - 1 - i)) & 1) for i in range(self.num_bits)]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D2-3: RCE_csn_snippet_53 (`test_h_6`, written by gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class Bits:
    '''Breaks an integer into a specified number of True/False bits.'''

    def __init__(self, num_bits):
        '''Initialize the number of bits.'''
        pass

    def __call__(self, val):
        '''Convert the integer to the list of True/False values.'''
        pass
```

</details>

```python
import pytest

def test_a3():
    # The docstring says it "Breaks an integer into a specified number of True/False bits."
    b = module_0.Bits(2)
    val = 1
    result = b(val)
    
    # doc: "Convert the integer to the list of True/False values."
    assert len(result) == 2
    # doc: "Convert the integer to the list of True/False values."
    assert all(isinstance(x, bool) for x in result)
    
    # To catch the reversal fault, we check a specific bit pattern.
    # Reference (LSB first): [True, False]
    # Faulty (Reversed): [False, True]
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert result == [True, False]
```

Fails on 9 of the 14 pool programs of this task (73 completions; models: gemma4-31b-it, qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 9.

<details><summary>pool program 1 of 9: group 2b97058034f8, 53 completions (gemma4-31b-it, qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
class Bits:
    '''Breaks an integer into a specified number of True/False bits.'''

    def __init__(self, num_bits):
        '''Initialize the number of bits.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Convert the integer to the list of True/False values.'''
        return [bool((val >> i) & 1) for i in range(self.num_bits - 1, -1, -1)]
```

</details>

<details><summary>pool program 2 of 9: group 69eb5b4a3367, 9 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
class Bits:
    '''Decomposes an integer into a fixed-length sequence of Boolean values.'''

    def __init__(self, num_bits):
        '''Sets the count of bits for the decomposition.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Transforms an integer into a list of Boolean values of the specified length.'''
        return [(val >> i) & 1 == 1 for i in range(self.num_bits - 1, -1, -1)]
```

</details>

<details><summary>pool program 3 of 9: group 280dc7c05109, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
class Bits:
    '''Converts an integer operand to a boolean sequence of fixed length defined by the 'num_bits' initialization parameter.'''

    def __init__(self, num_bits):
        '''Assigns the value provided for 'num_bits' to determine the length of the boolean output sequence.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Maps the integer operand to a boolean list of length 'num_bits' representing its binary digits.'''
        return [bool((val >> (self.num_bits - 1 - i)) & 1) for i in range(self.num_bits)]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D2-4: RCE_csn_snippet_53 (`test_h_8`, written by qwen36-35b)

<details><summary>skeleton</summary>

```python
class Bits:
    '''Breaks an integer into a specified number of True/False bits.'''

    def __init__(self, num_bits):
        '''Initialize the number of bits.'''
        pass

    def __call__(self, val):
        '''Convert the integer to the list of True/False values.'''
        pass
```

</details>

```python
def test_a3():
    b = module_0.Bits(4)
    out = b(5)
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert len(out) == 4
    # doc: "Convert the integer to the list of True/False values."
    assert out[0] == True
    # doc: "Convert the integer to the list of True/False values."
    assert out[1] == False
    # doc: "Convert the integer to the list of True/False values."
    assert out[2] == True
    # doc: "Convert the integer to the list of True/False values."
    assert out[3] == False
```

Fails on 8 of the 14 pool programs of this task (71 completions; models: gemma4-31b-it, qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 8.

<details><summary>pool program 1 of 8: group 2b97058034f8, 53 completions (gemma4-31b-it, qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
class Bits:
    '''Breaks an integer into a specified number of True/False bits.'''

    def __init__(self, num_bits):
        '''Initialize the number of bits.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Convert the integer to the list of True/False values.'''
        return [bool((val >> i) & 1) for i in range(self.num_bits - 1, -1, -1)]
```

</details>

<details><summary>pool program 2 of 8: group 69eb5b4a3367, 9 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
class Bits:
    '''Decomposes an integer into a fixed-length sequence of Boolean values.'''

    def __init__(self, num_bits):
        '''Sets the count of bits for the decomposition.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Transforms an integer into a list of Boolean values of the specified length.'''
        return [(val >> i) & 1 == 1 for i in range(self.num_bits - 1, -1, -1)]
```

</details>

<details><summary>pool program 3 of 8: group 280dc7c05109, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
class Bits:
    '''Converts an integer operand to a boolean sequence of fixed length defined by the 'num_bits' initialization parameter.'''

    def __init__(self, num_bits):
        '''Assigns the value provided for 'num_bits' to determine the length of the boolean output sequence.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Maps the integer operand to a boolean list of length 'num_bits' representing its binary digits.'''
        return [bool((val >> (self.num_bits - 1 - i)) & 1) for i in range(self.num_bits)]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D2-5: RCE_csn_snippet_82 (`test_h_5`, written by qwen36-35b)

<details><summary>skeleton</summary>

```python
class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        pass
```

</details>

```python
def test_a3():
    c = module_0.Completer()
    original = "foo bar"
    pos = 4
    subword, start, end, offset = c.relevant_part(original, pos)
    # doc: "Calculate the subword in a ' '-separated list of substrings of original that pos is in."
    assert offset == pos - start
```

Fails on 47 of the 47 pool programs of this task (71 completions; models: qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 47.

<details><summary>pool program 1 of 47: group d22830ca7d69, 11 completions (qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        start = original.rfind(' ', 0, pos) + 1
        end = original.find(' ', pos)
        if end == -1:
            end = len(original)
        return original[start:end]
```

</details>

<details><summary>pool program 2 of 47: group 5d1335e86c4c, 7 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        parts = original.split(' ')
        current_pos = 0
        for part in parts:
            if current_pos <= pos < current_pos + len(part):
                return part
            current_pos += len(part) + 1
        return ''
```

</details>

<details><summary>pool program 3 of 47: group b3957d80ec43, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''Abstract base class for code completers.'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''A list of tuples, each containing a completed string and an integer cursor position within that string, is returned.
        The parameter `original` is a string to be completed.
        The parameter `pos` is an integer specifying the starting position in `original` for the completion operation.
        A CompletionError may be raised.
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        The subword of `original` that contains the character at position `pos`, where `original` is partitioned into substrings by space characters, is identified.
        '''
        if not original or pos < 0 or pos >= len(original):
            return ""
        start = pos
        while start > 0 and original[start - 1] != ' ':
            start -= 1
        end = pos
        while end < len(original) and original[end] != ' ':
            end += 1
        return original[start:end]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D2-6: RCE_csn_snippet_82 (`test_h_6`, written by qwen38-27b)

<details><summary>skeleton</summary>

```python
class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        pass
```

</details>

```python
def test_a3():
    completer = module_0.Completer()
    subword, start, end, offset = completer.relevant_part("abc", 1)

    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert subword == "abc"

    # doc: "that `pos` is in"
    assert 0 <= offset < len(subword)
```

Fails on 47 of the 47 pool programs of this task (71 completions; models: qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 47.

<details><summary>pool program 1 of 47: group d22830ca7d69, 11 completions (qwen36-35b, qwen38-27b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        start = original.rfind(' ', 0, pos) + 1
        end = original.find(' ', pos)
        if end == -1:
            end = len(original)
        return original[start:end]
```

</details>

<details><summary>pool program 2 of 47: group 5d1335e86c4c, 7 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''base class for completers'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''returns a list of completions and cursor positions for the string
        `original` from position `pos` on.
        :param original: the string to complete
        :type original: str
        :param pos: starting position to complete from
        :type pos: int
        :returns: pairs of completed string and cursor position in the
                  new string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Calculate the subword in a ' '-separated list of substrings of
        `original` that `pos` is in.
        '''
        parts = original.split(' ')
        current_pos = 0
        for part in parts:
            if current_pos <= pos < current_pos + len(part):
                return part
            current_pos += len(part) + 1
        return ''
```

</details>

<details><summary>pool program 3 of 47: group b3957d80ec43, 4 completions (qwen36-35b), outcome ordinary_fail</summary>

```python
import abc

class Completer:
    '''Abstract base class for code completers.'''
    @abc.abstractmethod
    def complete(self, original, pos):
        '''A list of tuples, each containing a completed string and an integer cursor position within that string, is returned.
        The parameter `original` is a string to be completed.
        The parameter `pos` is an integer specifying the starting position in `original` for the completion operation.
        A CompletionError may be raised.
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        The subword of `original` that contains the character at position `pos`, where `original` is partitioned into substrings by space characters, is identified.
        '''
        if not original or pos < 0 or pos >= len(original):
            return ""
        start = pos
        while start > 0 and original[start - 1] != ' ':
            start -= 1
        end = pos
        while end < len(original) and original[end] != ' ':
            end += 1
        return original[start:end]
```

</details>

Verdict (valid / over-specified / invalid): ______

## D2-7: RCE_post_snippet_219 (`test_h_5`, written by gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        pass

    def reset(self):
        '''Reset all usage statistics.'''
        pass

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        pass

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    tracker = module_0.TokenUsageTracker()
    
    # Update statistics multiple times to allow for average calculation
    # Docstring for update: "Update usage statistics."
    tracker.update(True, {"input_tokens": 10, "output_tokens": 10, "total_tokens": 20}, 2, 1.0)
    tracker.update(True, {"input_tokens": 10, "output_tokens": 10, "total_tokens": 20}, 4, 1.0)
    
    # Docstring for get_stats: "Get usage statistics with calculated averages."
    stats = tracker.get_stats()
    
    # The docstring explicitly mentions "calculated averages". 
    # For 2 turns and 4 turns, the average is (2+4)/2 = 3.
    # The faulty version multiplies (6 * 2 = 12), which is not a calculated average.
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_turns'] == 3.0
```

Fails on 36 of the 85 pool programs of this task (39 completions; models: gemma4-31b-it, qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 36.

<details><summary>pool program 1 of 36: group 71cd24b0db20, 3 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
        
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "total_executions": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "total_executions": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 2 of 36: group 7c66a4b4c118, 2 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
            
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "execution_count": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "execution_count": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 3 of 36: group 1506749c5123, 1 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Token usage tracking'''

    def __init__(self):
        '''Initialize tracker'''
        self.reset()

    def reset(self):
        '''Reset statistics'''
        self.total_successes = 0
        self.total_attempts = 0
        self.total_tokens_input = 0
        self.total_tokens_output = 0
        self.total_tokens_total = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Args:
            success: success flag
            token_usage: token dict (input/output/total)
            turn_count: turns
            execution_time: time
        '''
        self.total_attempts += 1
        if success:
            self.total_successes += 1
        
        self.total_tokens_input += token_usage.get('input', 0)
        self.total_tokens_output += token_usage.get('output', 0)
        self.total_tokens_total += token_usage.get('total', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        if self.total_attempts == 0:
            return {
                "success_rate": 0.0,
                "avg_tokens_input": 0.0,
                "avg_tokens_output": 0.0,
                "avg_tokens_total": 0.0,
                "avg_turn_count": 0.0,
                "avg_execution_time": 0.0,
                "total_attempts": 0
            }

        return {
            "success_rate": self.total_successes / self.total_attempts,
            "avg_tokens_input": self.total_tokens_input / self.total_attempts,
            "avg_tokens_output": self.total_tokens_output / self.total_attempts,
            "avg_tokens_total": self.total_tokens_total / self.total_attempts,
            "avg_turn_count": self.total_turns / self.total_attempts,
            "avg_execution_time": self.total_execution_time / self.total_attempts,
            "total_attempts": self.total_attempts
        }
```

</details>

Verdict (valid / over-specified / invalid): ______

## D2-8: RCE_post_snippet_219 (`test_h_7`, written by qwen36-35b)

<details><summary>skeleton</summary>

```python
class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        pass

    def reset(self):
        '''Reset all usage statistics.'''
        pass

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        pass

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        pass
```

</details>

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=2, execution_time=1.0)
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=4, execution_time=1.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_turns'] == 3.0
```

Fails on 36 of the 85 pool programs of this task (39 completions; models: gemma4-31b-it, qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 36.

<details><summary>pool program 1 of 36: group 71cd24b0db20, 3 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
        
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "total_executions": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "total_executions": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 2 of 36: group 7c66a4b4c118, 2 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
            
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "execution_count": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "execution_count": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 3 of 36: group 1506749c5123, 1 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Token usage tracking'''

    def __init__(self):
        '''Initialize tracker'''
        self.reset()

    def reset(self):
        '''Reset statistics'''
        self.total_successes = 0
        self.total_attempts = 0
        self.total_tokens_input = 0
        self.total_tokens_output = 0
        self.total_tokens_total = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Args:
            success: success flag
            token_usage: token dict (input/output/total)
            turn_count: turns
            execution_time: time
        '''
        self.total_attempts += 1
        if success:
            self.total_successes += 1
        
        self.total_tokens_input += token_usage.get('input', 0)
        self.total_tokens_output += token_usage.get('output', 0)
        self.total_tokens_total += token_usage.get('total', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        if self.total_attempts == 0:
            return {
                "success_rate": 0.0,
                "avg_tokens_input": 0.0,
                "avg_tokens_output": 0.0,
                "avg_tokens_total": 0.0,
                "avg_turn_count": 0.0,
                "avg_execution_time": 0.0,
                "total_attempts": 0
            }

        return {
            "success_rate": self.total_successes / self.total_attempts,
            "avg_tokens_input": self.total_tokens_input / self.total_attempts,
            "avg_tokens_output": self.total_tokens_output / self.total_attempts,
            "avg_tokens_total": self.total_tokens_total / self.total_attempts,
            "avg_turn_count": self.total_turns / self.total_attempts,
            "avg_execution_time": self.total_execution_time / self.total_attempts,
            "total_attempts": self.total_attempts
        }
```

</details>

Verdict (valid / over-specified / invalid): ______

## D2-9: RCE_post_snippet_219 (`test_h_9`, written by qwen38-27b)

<details><summary>skeleton</summary>

```python
class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        pass

    def reset(self):
        '''Reset all usage statistics.'''
        pass

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        pass

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        pass
```

</details>

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.reset()

    tracker.update(
        True,
        {"input_tokens": 10, "output_tokens": 5, "total_tokens": 15},
        1,
        0.1,
    )
    tracker.update(
        True,
        {"input_tokens": 20, "output_tokens": 5, "total_tokens": 25},
        3,
        0.2,
    )

    stats = tracker.get_stats()

    # doc: "Dictionary containing usage statistics"
    assert isinstance(stats, dict)

    # doc: "Get usage statistics with calculated averages."
    assert stats["avg_turns"] == 2
```

Fails on 36 of the 85 pool programs of this task (39 completions; models: gemma4-31b-it, qwen36-35b, qwen38-27b). Outcomes: ordinary_fail 36.

<details><summary>pool program 1 of 36: group 71cd24b0db20, 3 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
        
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "total_executions": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "total_executions": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 2 of 36: group 7c66a4b4c118, 2 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.reset()

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.execution_count = 0
        self.success_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
        '''
        self.execution_count += 1
        if success:
            self.success_count += 1
            
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        count = self.execution_count
        if count == 0:
            return {
                "execution_count": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "execution_count": count,
            "success_rate": self.success_count / count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / count,
            "avg_turns_per_execution": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count
        }
```

</details>

<details><summary>pool program 3 of 36: group 1506749c5123, 1 completions (gemma4-31b-it), outcome ordinary_fail</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Token usage tracking'''

    def __init__(self):
        '''Initialize tracker'''
        self.reset()

    def reset(self):
        '''Reset statistics'''
        self.total_successes = 0
        self.total_attempts = 0
        self.total_tokens_input = 0
        self.total_tokens_output = 0
        self.total_tokens_total = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Args:
            success: success flag
            token_usage: token dict (input/output/total)
            turn_count: turns
            execution_time: time
        '''
        self.total_attempts += 1
        if success:
            self.total_successes += 1
        
        self.total_tokens_input += token_usage.get('input', 0)
        self.total_tokens_output += token_usage.get('output', 0)
        self.total_tokens_total += token_usage.get('total', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        if self.total_attempts == 0:
            return {
                "success_rate": 0.0,
                "avg_tokens_input": 0.0,
                "avg_tokens_output": 0.0,
                "avg_tokens_total": 0.0,
                "avg_turn_count": 0.0,
                "avg_execution_time": 0.0,
                "total_attempts": 0
            }

        return {
            "success_rate": self.total_successes / self.total_attempts,
            "avg_tokens_input": self.total_tokens_input / self.total_attempts,
            "avg_tokens_output": self.total_tokens_output / self.total_attempts,
            "avg_tokens_total": self.total_tokens_total / self.total_attempts,
            "avg_turn_count": self.total_turns / self.total_attempts,
            "avg_execution_time": self.total_execution_time / self.total_attempts,
            "total_attempts": self.total_attempts
        }
```

</details>

Verdict (valid / over-specified / invalid): ______

