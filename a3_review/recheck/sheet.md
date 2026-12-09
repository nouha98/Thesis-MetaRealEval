# A3 blind self re-check (decisions 10.12, R6)

Judge each item against the skeleton only, without opening any earlier sheet, items.csv or reasons file.
Not before 2026-12-16. Write the verdict in `answers.csv` with the words given on the item's verdict line.

## R-1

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

Failing A3 test `test_h_5` (written by gemma4-31b-it):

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

Failing A3 test `test_h_8` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 100, 'output_tokens': 50, 'total_tokens': 150}, turn_count=10, execution_time=1.0)
    tracker.update(success=True, token_usage={'input_tokens': 200, 'output_tokens': 100, 'total_tokens': 300}, turn_count=20, execution_time=2.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_turns'] == 15.0
```

Failing A3 test `test_h_9` (written by qwen36-35b):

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

Failing A3 test `test_h_11` (written by qwen38-27b):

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

<details><summary>completion</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''The TokenUsageTracker class records token usage across agent executions.'''

    def __init__(self):
        '''The TokenUsageTracker instance is initialized.'''
        self.total_executions = 0
        self.successful_executions = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def reset(self):
        '''All usage statistics are reset by the TokenUsageTracker instance.'''
        self.total_executions = 0
        self.successful_executions = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Usage statistics are updated by the TokenUsageTracker with the provided parameters.
        The parameters are:
        success: a boolean indicating whether the execution was successful
        token_usage: a dictionary containing the keys 'input_tokens', 'output_tokens', and 'total_tokens'
        turn_count: an integer representing the number of conversation turns in the execution
        execution_time: a floating-point number representing the execution time in seconds
        '''
        self.total_executions += 1
        if success:
            self.successful_executions += 1
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Usage statistics with calculated averages are retrieved by the TokenUsageTracker method.
        The method returns a dictionary containing the usage statistics
        '''
        if self.total_executions == 0:
            return {
                "success_rate": 0.0,
                "avg_input_tokens": 0.0,
                "avg_output_tokens": 0.0,
                "avg_total_tokens": 0.0,
                "avg_turn_count": 0.0,
                "avg_execution_time": 0.0
            }
        return {
            "success_rate": self.successful_executions / self.total_executions,
            "avg_input_tokens": self.total_input_tokens / self.total_executions,
            "avg_output_tokens": self.total_output_tokens / self.total_executions,
            "avg_total_tokens": self.total_tokens / self.total_executions,
            "avg_turn_count": self.total_turns / self.total_executions,
            "avg_execution_time": self.total_execution_time / self.total_executions
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## R-2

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

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -4,5 +4,5 @@
     def __init__(self, num_bits):
         """Initialize the number of bits."""
-        self._bits = range(num_bits)
+        self._bits = range(1, num_bits + 1)
 
     def __call__(self, val):
```

Detecting A3 v1 test `test_h_10` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    bits = module_0.Bits(2)
    # doc: "Convert the integer to the list of True/False values."
    assert bits(1) == [True, False]
```

Detecting A3 v1 test `test_h_6` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_8` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    b = module_0.Bits(2)
    vals = b(1)
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert len(vals) == 2
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert vals[0] is True
```

Detecting A3 v2 test `test_h_10` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert module_0.Bits(2)(1) == [True, False]
```

Detecting A3 v2 test `test_h_6` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v2 test `test_h_8` (qwen36-35b, outcome ordinary_fail):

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

Verdict (documented / undocumented / unclear): ______

## R-3

<details><summary>skeleton</summary>

```python
class TableCell:
    '''
    General definition of a table cell.
    :param kind: Kind of the cell (used for styling purposes, see :class:`~TableDesign`).
    :param value: Exact content of the cell.
    :param alignment: How text should be aligned in the cell.
    '''

    def __init__(self, kind: str, value: typing.Any, *, alignment: 'Alignment'='<') -> None:
        '''Initialize new :class:`~TableCell` instance.'''
        pass

    def __repr__(self) -> str:
        '''Prepare a string representation of the instance.'''
        pass

    def __str__(self) -> str:
        '''Prepare a string representation of the instance.'''
        pass
```

</details>

```python
import pytest

def test_a3():
    # The docstring states 'value' is the 'Exact content of the cell'.
    content = "Hello World"
    cell = module_0.TableCell(kind="header", value=content)
    
    # doc: "value: Exact content of the cell."
    assert str(cell) == content
```

Verdict (valid / over-specified / invalid): ______

## R-4

<details><summary>skeleton</summary>

```python
class RateLimitsInfo:
    '''Data for rate limits.'''

    def __str__(self):
        '''Get rate limit information as text.'''
        pass
    @classmethod
    def from_dict(cls, data):
        '''Create RateLimitsInfo from a dictionary.'''
        pass
    @classmethod
    def from_headers(cls, headers):
        '''Create RateLimitsInfo from HTTP headers.'''
        pass
```

</details>

```python
def test_a3():
    info = module_0.RateLimitsInfo.from_dict({'remaining': 5, 'limit': 10, 'interval': 1.0})
    # doc: "Get rate limit information as text."
    assert isinstance(str(info), str)
```

Verdict (valid / over-specified / invalid): ______

## R-5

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

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -34,4 +34,4 @@
         project_template = {'build_dir': build_dir, 'debugger': debugger, 'export_dir': '', 'name': name, 'output_type': output_type, 'target': '', 'tools_supported': []}
         project_template.update(ProjectTemplate._get_common_data_template())
-        project_template.update(ProjectTemplate._get_tool_specific_data_template())
+        ProjectTemplate._get_tool_specific_data_template().update(project_template)
         return project_template
```

Detecting A3 v1 test `test_h_10` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    data = module_0.ProjectTemplate.get_project_template()
    # doc: "'template' : [],            # tool template"
    assert data['template'] == []
```

Detecting A3 v1 test `test_h_13` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    project_template = module_0.ProjectTemplate.get_project_template()
    # doc: "'template' : [],             # tool template"
    assert project_template["template"] == []
```

Detecting A3 v1 test `test_h_7` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # Use the documented public interface to get a project template
    result = module_0.ProjectTemplate.get_project_template()
    
    # doc: "'template' : [],            # tool template"
    assert result['template'] == []
```

Detecting A3 v2 test `test_h_10` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    data = module_0.ProjectTemplate.get_project_template()
    # doc: "'template' : [],            # tool template"
    assert isinstance(data['template'], list)
```

Detecting A3 v2 test `test_h_13` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    template = module_0.ProjectTemplate.get_project_template()
    # doc: "'template' : [],            # tool template"
    assert template['template'] == []
```

Detecting A3 v2 test `test_h_7` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # The docstring for ProjectTemplate states:
    # 'template' : [], # tool template
    # This indicates that the 'template' key should be a list.
    result = module_0.ProjectTemplate.get_project_template()
    
    # doc: "'template' : [],             # tool template"
    assert isinstance(result['template'], list)
```

Verdict (documented / undocumented / unclear): ______

## R-6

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

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -28,5 +28,5 @@
         start = original.rfind(' ', 0, pos) + 1
         end = original.find(' ', pos - 1)
-        if end == -1:
+        if end != -1:
             end = len(original)
         return (original[start:end], start, end, pos - start)
```

Detecting A3 v1 test `test_h_10` (qwen36-35b, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_11` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    result = module_0.Completer().relevant_part("word", 1)
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert result[0] == "word"
```

Detecting A3 v1 test `test_h_12` (qwen38-27b, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_13` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    original = "ab cd"
    pos = 2
    result = module_0.Completer().relevant_part(original, pos)
    # doc: "subword in a ' '-separated list of substrings"
    assert any(word in result for word in original.split(" "))
```

Detecting A3 v1 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_6` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_7` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_8` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    completer = module_0.Completer()
    original = "abc"
    pos = 3
    result = completer.relevant_part(original, pos)
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert result[0] == "abc"
```

Detecting A3 v1 test `test_h_9` (qwen36-35b, outcome ordinary_fail):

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

Detecting A3 v2 test `test_h_6` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    completer = module_0.Completer()
    subword, start, end, offset = completer.relevant_part("abc", 1)

    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert subword == "abc"

    # doc: "that `pos` is in"
    assert 0 <= offset < len(subword)
```

Verdict (documented / undocumented / unclear): ______

## R-7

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

Failing A3 test `test_h_5` (written by gemma4-31b-it):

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

Failing A3 test `test_h_8` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 100, 'output_tokens': 50, 'total_tokens': 150}, turn_count=10, execution_time=1.0)
    tracker.update(success=True, token_usage={'input_tokens': 200, 'output_tokens': 100, 'total_tokens': 300}, turn_count=20, execution_time=2.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_turns'] == 15.0
```

Failing A3 test `test_h_9` (written by qwen36-35b):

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

Failing A3 test `test_h_11` (written by qwen38-27b):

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

<details><summary>completion</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Monitors token consumption during agent run operations.'''

    def __init__(self):
        '''Initializes the token usage monitoring system.'''
        self.reset()

    def reset(self):
        '''Clears all recorded token usage metrics.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_execution_time = 0.0
        self.total_turns = 0
        self.success_count = 0
        self.run_count = 0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Adjusts stored statistics based on new execution parameters.
        Args:
            success: Indicates if the operation succeeded without errors
            token_usage: Dictionary holding input, output, and total token counts
            turn_count: Number of conversational exchanges in the session
            execution_time: Duration of the process in seconds
        '''
        self.run_count += 1
        if success:
            self.success_count += 1
        
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Retrieves accumulated metric values including mean calculations.
        Returns:
            Dictionary containing usage statistics
        '''
        if self.run_count == 0:
            return {
                "total_runs": 0,
                "success_rate": 0.0,
                "avg_input_tokens": 0.0,
                "avg_output_tokens": 0.0,
                "avg_total_tokens": 0.0,
                "avg_turn_count": 0.0,
                "avg_execution_time": 0.0,
                "total_tokens_consumed": 0
            }

        return {
            "total_runs": self.run_count,
            "success_rate": self.success_count / self.run_count,
            "avg_input_tokens": self.total_input_tokens / self.run_count,
            "avg_output_tokens": self.total_output_tokens / self.run_count,
            "avg_total_tokens": self.total_tokens / self.run_count,
            "avg_turn_count": self.total_turns / self.run_count,
            "avg_execution_time": self.total_execution_time / self.run_count,
            "total_tokens_consumed": self.total_tokens
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## R-8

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

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -34,4 +34,5 @@
         project_template = {'build_dir': build_dir, 'debugger': debugger, 'export_dir': '', 'name': name, 'output_type': output_type, 'target': '', 'tools_supported': []}
         project_template.update(ProjectTemplate._get_common_data_template())
-        project_template.update(ProjectTemplate._get_tool_specific_data_template())
+        # Subtle fault: calling the common template again instead of the tool specific one
+        project_template.update(ProjectTemplate._get_common_data_template())
         return project_template
```

Detecting A3 v1 test `test_h_10` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    data = module_0.ProjectTemplate.get_project_template()
    # doc: "'template' : [],            # tool template"
    assert data['template'] == []
```

Detecting A3 v1 test `test_h_13` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    project_template = module_0.ProjectTemplate.get_project_template()
    # doc: "'template' : [],             # tool template"
    assert project_template["template"] == []
```

Detecting A3 v1 test `test_h_7` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # Use the documented public interface to get a project template
    result = module_0.ProjectTemplate.get_project_template()
    
    # doc: "'template' : [],            # tool template"
    assert result['template'] == []
```

Detecting A3 v2 test `test_h_10` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    data = module_0.ProjectTemplate.get_project_template()
    # doc: "'template' : [],            # tool template"
    assert isinstance(data['template'], list)
```

Detecting A3 v2 test `test_h_13` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    template = module_0.ProjectTemplate.get_project_template()
    # doc: "'template' : [],            # tool template"
    assert template['template'] == []
```

Detecting A3 v2 test `test_h_7` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # The docstring for ProjectTemplate states:
    # 'template' : [], # tool template
    # This indicates that the 'template' key should be a list.
    result = module_0.ProjectTemplate.get_project_template()
    
    # doc: "'template' : [],             # tool template"
    assert isinstance(result['template'], list)
```

Verdict (documented / undocumented / unclear): ______

## R-9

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

Failing A3 test `test_h_5` (written by gemma4-31b-it):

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

Failing A3 test `test_h_7` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=2, execution_time=1.0)
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=4, execution_time=1.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_turns'] == 3.0
```

Failing A3 test `test_h_8` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=1, execution_time=5.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['total_execution_time'] == 5.0
```

Failing A3 test `test_h_9` (written by qwen38-27b):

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

<details><summary>completion</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''The TokenUsageTracker class records token usage across agent executions.'''

    def __init__(self):
        '''The TokenUsageTracker instance is initialized.'''
        self.total_executions = 0
        self.successful_executions = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def reset(self):
        '''All usage statistics are reset by the TokenUsageTracker instance.'''
        self.total_executions = 0
        self.successful_executions = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Usage statistics are updated by the TokenUsageTracker with the provided parameters.
        The parameters are:
        success: a boolean indicating whether the execution was successful
        token_usage: a dictionary containing the keys 'input_tokens', 'output_tokens', and 'total_tokens'
        turn_count: an integer representing the number of conversation turns in the execution
        execution_time: a floating-point number representing the execution time in seconds
        '''
        self.total_executions += 1
        if success:
            self.successful_executions += 1
        self.total_input_tokens += token_usage.get('input_tokens', 0)
        self.total_output_tokens += token_usage.get('output_tokens', 0)
        self.total_tokens += token_usage.get('total_tokens', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Usage statistics with calculated averages are retrieved by the TokenUsageTracker method.
        The method returns a dictionary containing the usage statistics
        '''
        n = self.total_executions
        if n == 0:
            return {
                "total_executions": 0,
                "successful_executions": 0,
                "average_input_tokens": 0.0,
                "average_output_tokens": 0.0,
                "average_total_tokens": 0.0,
                "average_turns": 0.0,
                "average_execution_time": 0.0,
                "success_rate": 0.0
            }
        return {
            "total_executions": n,
            "successful_executions": self.successful_executions,
            "average_input_tokens": self.total_input_tokens / n,
            "average_output_tokens": self.total_output_tokens / n,
            "average_total_tokens": self.total_tokens / n,
            "average_turns": self.total_turns / n,
            "average_execution_time": self.total_execution_time / n,
            "success_rate": self.successful_executions / n
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## R-10

<details><summary>skeleton</summary>

```python
class NotesSearchController:
    '''Handles notes search logic and scoring.'''

    def search_notes(self, notes: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        '''
        Search notes using token-based matching with relevance ranking.
        Returns notes sorted by relevance score.
        '''
        pass

    def _process_query(self, query: str) -> List[str]:
        '''
        Tokenize and normalize the search query.
        '''
        pass

    def _process_note_content(self, note: Dict[str, Any]) -> tuple[List[str], List[str]]:
        '''
        Tokenize and normalize note title and content.
        '''
        pass

    def _calculate_score(self, query_tokens: List[str], title_tokens: List[str], content_tokens: List[str]) -> float:
        '''
        Calculate a relevance score for a note based on query tokens.
        '''
        pass
```

</details>

Failing A3 test `test_h_5` (written by qwen36-35b):

```python
def test_a3():
    controller = module_0.NotesSearchController()
    notes = [
        {"id": 1, "title": "Unrelated", "content": "apple banana", "category": "A", "modified": "2023-01-01"},
        {"id": 2, "title": "Fruits", "content": "apple orange", "category": "B", "modified": "2023-01-02"}
    ]
    query = "apple orange"
    results = controller.search_notes(notes, query)
    
    # doc: "Search notes using token-based matching with relevance ranking."
    assert any(r['id'] == 1 for r in results)
    
    # doc: "Returns notes sorted by relevance score."
    assert all(results[i]['_score'] >= results[i+1]['_score'] for i in range(len(results)-1))
```

<details><summary>completion</summary>

```python
import re
from typing import List, Dict, Any

class NotesSearchController:
    '''Handles notes search logic and scoring.'''

    def search_notes(self, notes: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        '''
        Search notes using token-based matching with relevance ranking.
        Returns notes sorted by relevance score.
        '''
        query_tokens = self._process_query(query)
        if not query_tokens:
            return []
            
        scored_notes = []
        for note in notes:
            title_tokens, content_tokens = self._process_note_content(note)
            score = self._calculate_score(query_tokens, title_tokens, content_tokens)
            if score > 0:
                scored_notes.append((score, note))
                
        scored_notes.sort(key=lambda x: x[0], reverse=True)
        return [note for _, note in scored_notes]

    def _process_query(self, query: str) -> List[str]:
        '''
        Tokenize and normalize the search query.
        '''
        if not query:
            return []
        return re.findall(r'\b\w+\b', query.lower())

    def _process_note_content(self, note: Dict[str, Any]) -> tuple[List[str], List[str]]:
        '''
        Tokenize and normalize note title and content.
        '''
        title = note.get('title', '')
        content = note.get('content', '')
        title_tokens = re.findall(r'\b\w+\b', title.lower())
        content_tokens = re.findall(r'\b\w+\b', content.lower())
        return title_tokens, content_tokens

    def _calculate_score(self, query_tokens: List[str], title_tokens: List[str], content_tokens: List[str]) -> float:
        '''
        Calculate a relevance score for a note based on query tokens.
        '''
        score = 0.0
        for token in query_tokens:
            title_count = title_tokens.count(token)
            content_count = content_tokens.count(token)
            score += title_count * 2.0 + content_count * 1.0
        return score
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## R-11

<details><summary>skeleton</summary>

```python
class ToolHistory:
    '''Tracks history of tool usage including visited URLs and search queries.'''

    def __init__(self):
        '''Initialize empty sets for tracking URLs and queries.'''
        pass

    def add_visited_urls(self, urls: List[str]) -> None:
        '''Add URLs to the set of visited URLs.
        Args:
            urls: List of URLs to add
        '''
        pass

    def add_searched_queries(self, queries: List[str]) -> None:
        '''Add search queries to the set of searched queries.
        Args:
            queries: List of search queries to add
        '''
        pass

    def get_visited_urls(self) -> List[str]:
        '''Get list of all visited URLs.
        Returns:
            List of visited URLs
        '''
        pass

    def get_searched_queries(self) -> List[str]:
        '''Get list of all searched queries.
        Returns:
            List of searched queries
        '''
        pass
```

</details>

```python
def test_a3():
    history = module_0.ToolHistory()
    history.add_searched_queries(["python", "testing"])
    # doc: "Get list of all searched queries."
    assert "python" in history.get_searched_queries()
    # doc: "Get list of all searched queries."
    assert "testing" in history.get_searched_queries()
```

Verdict (valid / over-specified / invalid): ______

## R-12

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

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -28,5 +28,5 @@
         start = original.rfind(' ', 0, pos) + 1
         end = original.find(' ', pos - 1)
-        if end == -1:
+        if end >= -1:
             end = len(original)
         return (original[start:end], start, end, pos - start)
```

Detecting A3 v1 test `test_h_10` (qwen36-35b, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_12` (qwen38-27b, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_13` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    original = "ab cd"
    pos = 2
    result = module_0.Completer().relevant_part(original, pos)
    # doc: "subword in a ' '-separated list of substrings"
    assert any(word in result for word in original.split(" "))
```

Detecting A3 v1 test `test_h_7` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_9` (qwen36-35b, outcome ordinary_fail):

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

Verdict (documented / undocumented / unclear): ______

## R-13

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

Failing A3 test `test_h_5` (written by gemma4-31b-it):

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

Failing A3 test `test_h_6` (written by gemma4-31b-it):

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

Failing A3 test `test_h_8` (written by qwen36-35b):

```python
def test_a3():
    completer = module_0.Completer()
    original = "abc"
    pos = 3
    result = completer.relevant_part(original, pos)
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert result[0] == "abc"
```

Failing A3 test `test_h_9` (written by qwen36-35b):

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

Failing A3 test `test_h_10` (written by qwen36-35b):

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

Failing A3 test `test_h_11` (written by qwen38-27b):

```python
def test_a3():
    result = module_0.Completer().relevant_part("word", 1)
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert result[0] == "word"
```

Failing A3 test `test_h_12` (written by qwen38-27b):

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

<details><summary>completion</summary>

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
        start = original.rfind(' ', 0, pos)
        if start == -1:
            start = 0
        else:
            start += 1
        return original[start:pos]
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## R-14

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

Failing A3 test `test_h_5` (written by gemma4-31b-it):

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

Failing A3 test `test_h_7` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=2, execution_time=1.0)
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=4, execution_time=1.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_turns'] == 3.0
```

Failing A3 test `test_h_8` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=1, execution_time=5.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['total_execution_time'] == 5.0
```

Failing A3 test `test_h_9` (written by qwen38-27b):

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

<details><summary>completion</summary>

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
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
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
            
        self.total_input_tokens += token_usage.get('input', 0)
        self.total_output_tokens += token_usage.get('output', 0)
        self.total_tokens += token_usage.get('total', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        attempts = self.total_attempts
        if attempts == 0:
            return {
                "success_rate": 0.0,
                "avg_input_tokens": 0.0,
                "avg_output_tokens": 0.0,
                "avg_total_tokens": 0.0,
                "avg_turn_count": 0.0,
                "avg_execution_time": 0.0,
                "total_attempts": 0
            }

        return {
            "success_rate": self.total_successes / attempts,
            "avg_input_tokens": self.total_input_tokens / attempts,
            "avg_output_tokens": self.total_output_tokens / attempts,
            "avg_total_tokens": self.total_tokens / attempts,
            "avg_turn_count": self.total_turns / attempts,
            "avg_execution_time": self.total_execution_time / attempts,
            "total_attempts": attempts
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## R-15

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

Failing A3 test `test_h_6` (written by gemma4-31b-it):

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

Failing A3 test `test_h_8` (written by qwen36-35b):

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

Failing A3 test `test_h_10` (written by qwen38-27b):

```python
def test_a3():
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert module_0.Bits(2)(1) == [True, False]
```

<details><summary>completion</summary>

```python
class Bits:
    '''Converts an integer operand to a boolean sequence of fixed length defined by the 'num_bits' initialization parameter.'''

    def __init__(self, num_bits):
        '''Assigns the value provided for 'num_bits' to determine the length of the boolean output sequence.'''
        self.num_bits = num_bits

    def __call__(self, val):
        '''Maps the integer operand to a boolean list of length 'num_bits' representing its binary digits.'''
        if self.num_bits == 0:
            return []

        val = int(val)
        mask = (1 << self.num_bits) - 1
        val &= mask

        return [bool((val >> i) & 1) for i in range(self.num_bits - 1, -1, -1)]
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## R-16

<details><summary>skeleton</summary>

```python
class Text_background:
    '''文本背景参数'''

    def __init__(self, *, color: str, style: Literal[1, 2]=1, alpha: float=1.0, round_radius: float=0.0, height: float=0.14, width: float=0.14, horizontal_offset: float=0.5, vertical_offset: float=0.5):
        '''
        Args:
            color (`str`): 背景颜色, 格式为'#RRGGBB'
            style (`int`, optional): 背景样式, 1和2分别对应剪映中的两种样式, 默认为1
            alpha (`float`, optional): 背景不透明度, 与剪映中一致, 取值范围[0, 1], 默认为1.0
            round_radius (`float`, optional): 背景圆角半径, 与剪映中一致, 取值范围[0, 1], 默认为0.0
            height (`float`, optional): 背景高度, 与剪映中一致, 取值范围为[0, 1], 默认为0.14
            width (`float`, optional): 背景宽度, 与剪映中一致, 取值范围为[0, 1], 默认为0.14
            horizontal_offset (`float`, optional): 背景水平偏移, 与剪映中一致, 取值范围为[0, 1], 默认为0.5
            vertical_offset (`float`, optional): 背景竖直偏移, 与剪映中一致, 取值范围为[0, 1], 默认为0.5
        '''
        pass

    def export_json(self) -> Dict[str, Any]:
        '''生成子JSON数据, 在Text_segment导出时合并到其中'''
        pass
```

</details>

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -44,3 +44,3 @@
     def export_json(self) -> Dict[str, Any]:
         """生成子JSON数据, 在Text_segment导出时合并到其中"""
-        return {'background_style': self.style, 'background_color': self.color, 'background_alpha': self.alpha, 'background_round_radius': self.round_radius, 'background_height': self.height, 'background_width': self.width, 'background_horizontal_offset': self.horizontal_offset, 'background_vertical_offset': self.vertical_offset}+        return {'background_style': self.style, 'background_color': self.color, 'background_alpha': self.alpha, 'background_round_radius': self.round_radius, 'background_height': self.height, 'background_width': self.width, 'background_horizontal_offset': self.vertical_offset, 'background_vertical_offset': self.vertical_offset}
```

Detecting A3 v1 test `test_h_11` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    common = {
        "color": "#000000",
        "style": 2,
        "alpha": 0.11,
        "round_radius": 0.22,
        "height": 0.33,
        "width": 0.44,
    }

    data_a = module_0.Text_background(
        horizontal_offset=0.25,
        vertical_offset=0.75,
        **common,
    ).export_json()
    data_b = module_0.Text_background(
        horizontal_offset=0.75,
        vertical_offset=0.25,
        **common,
    ).export_json()

    values_a = list(data_a.values())
    values_b = list(data_b.values())

    # doc: "生成子JSON数据"; "horizontal_offset (`float`, optional): 背景水平偏移, 与剪映中一致, 取值范围为[0, 1], 默认为0.5"; "vertical_offset (`float`, optional): 背景竖直偏移, 与剪映中一致, 取值范围为[0, 1], 默认为0.5"
    assert len(values_a) == len(values_b) and all(
        values_a.count(value) == values_b.count(value) for value in values_a
    )
```

Detecting A3 v2 test `test_h_12` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    base = module_0.Text_background(color='#000000', horizontal_offset=0.5).export_json()
    top = module_0.Text_background(color='#000000', horizontal_offset=1.0).export_json()

    changed = []
    stack = [(base, top)]
    while stack:
        a, b = stack.pop()
        if isinstance(a, dict) and isinstance(b, dict):
            for k in reversed(list(a.keys())):
                if k in b:
                    stack.append((a[k], b[k]))
        elif isinstance(a, list) and isinstance(b, list):
            for i in reversed(range(min(len(a), len(b)))):
                stack.append((a[i], b[i]))
        elif a != b:
            changed.append(b)

    numeric_changed = []
    for value in changed:
        if isinstance(value, bool):
            continue
        try:
            numeric_changed.append(float(value))
        except (TypeError, ValueError, OverflowError):
            pass

    # doc: "生成子JSON数据"; "背景水平偏移, 与剪映中一致, 取值范围为[0, 1]"
    assert numeric_changed and all(value <= 1.0 for value in numeric_changed)
```

Verdict (documented / undocumented / unclear): ______

## R-17

<details><summary>skeleton</summary>

```python
class Text_background:
    '''文本背景参数'''

    def __init__(self, *, color: str, style: Literal[1, 2]=1, alpha: float=1.0, round_radius: float=0.0, height: float=0.14, width: float=0.14, horizontal_offset: float=0.5, vertical_offset: float=0.5):
        '''
        Args:
            color (`str`): 背景颜色, 格式为'#RRGGBB'
            style (`int`, optional): 背景样式, 1和2分别对应剪映中的两种样式, 默认为1
            alpha (`float`, optional): 背景不透明度, 与剪映中一致, 取值范围[0, 1], 默认为1.0
            round_radius (`float`, optional): 背景圆角半径, 与剪映中一致, 取值范围[0, 1], 默认为0.0
            height (`float`, optional): 背景高度, 与剪映中一致, 取值范围为[0, 1], 默认为0.14
            width (`float`, optional): 背景宽度, 与剪映中一致, 取值范围为[0, 1], 默认为0.14
            horizontal_offset (`float`, optional): 背景水平偏移, 与剪映中一致, 取值范围为[0, 1], 默认为0.5
            vertical_offset (`float`, optional): 背景竖直偏移, 与剪映中一致, 取值范围为[0, 1], 默认为0.5
        '''
        pass

    def export_json(self) -> Dict[str, Any]:
        '''生成子JSON数据, 在Text_segment导出时合并到其中'''
        pass
```

</details>

```python
def test_a3():
    common = {
        "color": "#000000",
        "style": 2,
        "alpha": 0.11,
        "round_radius": 0.22,
        "height": 0.33,
        "width": 0.44,
    }

    data_a = module_0.Text_background(
        horizontal_offset=0.25,
        vertical_offset=0.75,
        **common,
    ).export_json()
    data_b = module_0.Text_background(
        horizontal_offset=0.75,
        vertical_offset=0.25,
        **common,
    ).export_json()

    values_a = list(data_a.values())
    values_b = list(data_b.values())

    # doc: "生成子JSON数据"; "horizontal_offset (`float`, optional): 背景水平偏移, 与剪映中一致, 取值范围为[0, 1], 默认为0.5"; "vertical_offset (`float`, optional): 背景竖直偏移, 与剪映中一致, 取值范围为[0, 1], 默认为0.5"
    assert len(values_a) == len(values_b) and all(
        values_a.count(value) == values_b.count(value) for value in values_a
    )
```

Verdict (valid / over-specified / invalid): ______

## R-18

<details><summary>skeleton</summary>

```python
class PromptPatternMatcher:
    '''Analyzes prompts to determine context requirements.'''

    def __init__(self):
        '''Initialize pattern matchers.'''
        pass

    def analyze_prompt(self, prompt: str, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        '''
        Analyze prompt to determine context requirements.
        Returns:
            Dictionary with detected patterns, entities, and confidence scores
        '''
        pass
```

</details>

```python
def test_a3():
    matcher = module_0.PromptPatternMatcher()
    result = matcher.analyze_prompt("investigate the incident", "test_tool", {})
    # doc: "Returns: Dictionary with detected patterns, entities, and confidence scores"
    assert 'incident' in result['context_types']
```

Verdict (valid / over-specified / invalid): ______

## R-19

<details><summary>skeleton</summary>

```python
class Text_background:
    '''文本背景参数'''

    def __init__(self, *, color: str, style: Literal[1, 2]=1, alpha: float=1.0, round_radius: float=0.0, height: float=0.14, width: float=0.14, horizontal_offset: float=0.5, vertical_offset: float=0.5):
        '''
        Args:
            color (`str`): 背景颜色, 格式为'#RRGGBB'
            style (`int`, optional): 背景样式, 1和2分别对应剪映中的两种样式, 默认为1
            alpha (`float`, optional): 背景不透明度, 与剪映中一致, 取值范围[0, 1], 默认为1.0
            round_radius (`float`, optional): 背景圆角半径, 与剪映中一致, 取值范围[0, 1], 默认为0.0
            height (`float`, optional): 背景高度, 与剪映中一致, 取值范围为[0, 1], 默认为0.14
            width (`float`, optional): 背景宽度, 与剪映中一致, 取值范围为[0, 1], 默认为0.14
            horizontal_offset (`float`, optional): 背景水平偏移, 与剪映中一致, 取值范围为[0, 1], 默认为0.5
            vertical_offset (`float`, optional): 背景竖直偏移, 与剪映中一致, 取值范围为[0, 1], 默认为0.5
        '''
        pass

    def export_json(self) -> Dict[str, Any]:
        '''生成子JSON数据, 在Text_segment导出时合并到其中'''
        pass
```

</details>

```python
import pytest

def test_a3():
    # The fault is: self.width = height. 
    # This means the width property is overwritten by the height value.
    # We must test that height and width are treated as distinct parameters as per the docstrings.
    
    # Create instance with distinct values
    bg_val = module_0.Text_background(color='#FFFFFF', height=0.1, width=0.2)
    result = bg_val.export_json()
    
    # We look for the values in the exported JSON.
    # Since the exact keys aren't specified in the docstring but the "parameters" are,
    # we check that the value 0.2 (width) is present and the value 0.1 (height) is present.
    
    # doc: "背景高度, 与剪映中一致, 取值范围为[0, 1], 默认为0.14"
    assert 0.1 in result.values()
    # doc: "背景宽度, 与剪映中一致, 取值范围为[0, 1], 默认为0.14"
    assert 0.2 in result.values()
```

Verdict (valid / over-specified / invalid): ______

## R-20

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

Failing A3 test `test_h_5` (written by qwen36-35b):

```python
def test_a3():
    c = module_0.Completer()
    original = "foo bar"
    pos = 4
    subword, start, end, offset = c.relevant_part(original, pos)
    # doc: "Calculate the subword in a ' '-separated list of substrings of original that pos is in."
    assert offset == pos - start
```

Failing A3 test `test_h_6` (written by qwen38-27b):

```python
def test_a3():
    completer = module_0.Completer()
    subword, start, end, offset = completer.relevant_part("abc", 1)

    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert subword == "abc"

    # doc: "that `pos` is in"
    assert 0 <= offset < len(subword)
```

<details><summary>completion</summary>

```python
import abc


class CompletionError(Exception):
    pass


class Completer:
    '''foundational abstract base class for completion functionality'''

    CompletionError = CompletionError

    @abc.abstractmethod
    def complete(self, original, pos):
        '''Provides a collection of text completion proposals paired with their corresponding cursor offsets for the input string `original` beginning at index `pos`.
        :param original: the string requiring completion suggestions
        :type original: str
        :param pos: the index within the string where completion should commence
        :type pos: int
        :returns: sequence of tuples each containing a fully completed string and the updated cursor position in that string
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError` if completion cannot be processed
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        Determine which space-delimited token in `original` contains the character at index `pos`
        '''
        if not original:
            return ''

        if pos < 0:
            pos = 0
        elif pos > len(original):
            pos = len(original)

        start = original.rfind(' ', 0, pos) + 1
        end = original.find(' ', pos)

        if end == -1:
            end = len(original)

        return original[start:end]
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

