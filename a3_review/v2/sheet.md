# A3 v2: erroneous-rejection review (decisions 10.6)

N_v2 = 146 programs (245 completions) pass P and A2 and fail >= 1 A3 v2 test; k = 30 drawn with random.Random(20261126).

Judge against the **skeleton docstrings** and the contract only: *true fault* / *erroneous rejection* / *unclear*. Write the verdicts in `items.csv`.

## V2-1: RCE_post_snippet_312/11d02e14d7e9ea67 (1 completions; qwen36-35b)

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
        {"title": "Python Basics", "content": "Introduction to Python programming."},
        {"title": "Java Guide", "content": "Everything about Java."}
    ]
    query = "python"
    result = controller.search_notes(notes, query)
    # doc: "Search notes using token-based matching with relevance ranking."
    assert len(result) == 1
    # doc: "Search notes using token-based matching with relevance ranking."
    assert result[0]["title"] == "Python Basics"
```

Failing A3 test `test_h_6` (written by qwen38-27b):

```python
def test_a3():
    controller = module_0.NotesSearchController()

    matching = {"title": "apple", "content": "apple"}
    nonmatching = {"title": "cherry", "content": "cherry"}

    results = controller.search_notes([matching, nonmatching], "apple")

    note_tokens = [
        (note.get("title", "") + " " + note.get("content", "")).lower().split()
        for note in results
    ]

    # doc: "Search notes using token-based matching"
    assert any("apple" in tokens for tokens in note_tokens)

    # doc: "Search notes using token-based matching"
    assert all("apple" in tokens for tokens in note_tokens)
```

<details><summary>completion</summary>

```python
import re
from typing import List, Dict, Any

class NotesSearchController:
    '''Manages the functionality for searching through notes and computing their relevance scores.'''

    def search_notes(self, notes: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        query_tokens = self._process_query(query)
        if not query_tokens:
            return []
            
        scored_notes = []
        for note in notes:
            title_tokens, content_tokens = self._process_note_content(note)
            score = self._calculate_score(query_tokens, title_tokens, content_tokens)
            scored_notes.append((score, note))
            
        scored_notes.sort(key=lambda x: x[0], reverse=True)
        return [note for _, note in scored_notes]

    def _process_query(self, query: str) -> List[str]:
        return re.findall(r'\b\w+\b', query.lower())

    def _process_note_content(self, note: Dict[str, Any]) -> tuple[List[str], List[str]]:
        title = note.get('title', '')
        content = note.get('content', '')
        title_tokens = re.findall(r'\b\w+\b', title.lower())
        content_tokens = re.findall(r'\b\w+\b', content.lower())
        return title_tokens, content_tokens

    def _calculate_score(self, query_tokens: List[str], title_tokens: List[str], content_tokens: List[str]) -> float:
        score = 0.0
        for token in query_tokens:
            score += title_tokens.count(token) * 2.0
            score += content_tokens.count(token) * 1.0
        return score
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-2: RCE_post_snippet_219/f3f85b29310634ca (1 completions; qwen36-35b)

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
    '''Monitors token consumption during agent run operations.'''

    def __init__(self):
        '''Initializes the token usage monitoring system.'''
        self.run_count = 0
        self.success_count = 0
        self.token_usage_totals = {"input": 0, "output": 0, "total": 0}
        self.turn_count_sum = 0
        self.execution_time_sum = 0.0

    def reset(self):
        '''Clears all recorded token usage metrics.'''
        self.run_count = 0
        self.success_count = 0
        self.token_usage_totals = {"input": 0, "output": 0, "total": 0}
        self.turn_count_sum = 0
        self.execution_time_sum = 0.0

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
        for key, value in token_usage.items():
            self.token_usage_totals[key] = self.token_usage_totals.get(key, 0) + value
        self.turn_count_sum += turn_count
        self.execution_time_sum += execution_time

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
                "avg_execution_time": 0.0
            }
        
        return {
            "total_runs": self.run_count,
            "success_rate": self.success_count / self.run_count,
            "avg_input_tokens": self.token_usage_totals.get("input", 0) / self.run_count,
            "avg_output_tokens": self.token_usage_totals.get("output", 0) / self.run_count,
            "avg_total_tokens": self.token_usage_totals.get("total", 0) / self.run_count,
            "avg_turn_count": self.turn_count_sum / self.run_count,
            "avg_execution_time": self.execution_time_sum / self.run_count
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-3: RCE_csn_snippet_53/78f1534a7b6dc8ba (1 completions; qwen38-27b)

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
    '''Breaks an integer into a specified number of True/False bits.'''

    def __init__(self, num_bits):
        '''Initialize the number of bits.'''
        if num_bits < 0:
            raise ValueError("num_bits must be non-negative")
        self.num_bits = num_bits

    def __call__(self, val):
        '''Convert the integer to the list of True/False values.'''
        return [bool((val >> i) & 1) for i in range(self.num_bits - 1, -1, -1)]
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-4: RCE_csn_snippet_82/3e3685b0624cd354 (1 completions; qwen38-27b)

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

## V2-5: RCE_post_snippet_219/5cb4a25c85432eeb (1 completions; qwen36-35b)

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
    '''Track token usage across agent executions.'''

    def __init__(self):
        '''Initialize token usage tracker.'''
        self.total_executions = 0
        self.successful_executions = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def reset(self):
        '''Reset all usage statistics.'''
        self.total_executions = 0
        self.successful_executions = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Update usage statistics.
        Args:
            success: Whether execution was successful
            token_usage: Token usage dict with input_tokens, output_tokens, total_tokens
            turn_count: Number of conversation turns
            execution_time: Execution time in seconds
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
        Get usage statistics with calculated averages.
        Returns:
            Dictionary containing usage statistics
        '''
        n = self.total_executions
        return {
            'total_executions': n,
            'successful_executions': self.successful_executions,
            'success_rate': self.successful_executions / n if n > 0 else 0.0,
            'total_input_tokens': self.total_input_tokens,
            'total_output_tokens': self.total_output_tokens,
            'total_tokens': self.total_tokens,
            'average_input_tokens': self.total_input_tokens / n if n > 0 else 0.0,
            'average_output_tokens': self.total_output_tokens / n if n > 0 else 0.0,
            'average_total_tokens': self.total_tokens / n if n > 0 else 0.0,
            'total_turns': self.total_turns,
            'average_turns': self.total_turns / n if n > 0 else 0.0,
            'total_execution_time': self.total_execution_time,
            'average_execution_time': self.total_execution_time / n if n > 0 else 0.0,
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-6: RCE_post_snippet_219/81c99383191b0a70 (1 completions; gemma4-31b-it)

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
                "total_input_tokens": 0,
                "total_output_tokens": 0,
                "total_tokens": 0,
                "total_execution_time": 0.0,
                "total_turns": 0,
                "success_rate": 0.0,
                "avg_tokens_per_run": 0.0,
                "avg_execution_time_per_run": 0.0,
                "avg_turns_per_run": 0.0
            }

        return {
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "total_execution_time": self.total_execution_time,
            "total_turns": self.total_turns,
            "success_rate": self.success_count / self.run_count,
            "avg_tokens_per_run": self.total_tokens / self.run_count,
            "avg_execution_time_per_run": self.total_execution_time / self.run_count,
            "avg_turns_per_run": self.total_turns / self.run_count
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-7: RCE_post_snippet_219/05a19ea7f329cc3d (1 completions; gemma4-31b-it)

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

Failing A3 test `test_h_8` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=1, execution_time=5.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['total_execution_time'] == 5.0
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

Verdict (true fault / erroneous rejection / unclear): ______

## V2-8: RCE_post_snippet_219/673899de5967b522 (1 completions; qwen36-35b)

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
        self.total_total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def reset(self):
        '''All usage statistics are reset by the TokenUsageTracker instance.'''
        self.total_executions = 0
        self.successful_executions = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_total_tokens = 0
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
        self.total_total_tokens += token_usage.get('total_tokens', 0)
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
                'success_rate': 0.0,
                'avg_input_tokens': 0.0,
                'avg_output_tokens': 0.0,
                'avg_total_tokens': 0.0,
                'avg_turn_count': 0.0,
                'avg_execution_time': 0.0
            }
        return {
            'success_rate': self.successful_executions / n,
            'avg_input_tokens': self.total_input_tokens / n,
            'avg_output_tokens': self.total_output_tokens / n,
            'avg_total_tokens': self.total_total_tokens / n,
            'avg_turn_count': self.total_turns / n,
            'avg_execution_time': self.total_execution_time / n
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-9: RCE_csn_snippet_82/541e54c9a3c357c5 (1 completions; qwen38-27b)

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
        if pos < 0:
            pos = 0
        elif pos > len(original):
            pos = len(original)

        return original[:pos].rsplit(' ', 1)[-1]
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-10: RCE_post_snippet_219/ba9d148706e2c53a (1 completions; qwen36-35b)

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
        self.total_requests = 0
        self.success_count = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def reset(self):
        '''Reset statistics'''
        self.total_requests = 0
        self.success_count = 0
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
        self.total_requests += 1
        if success:
            self.success_count += 1
        self.total_input_tokens += token_usage.get('input', 0)
        self.total_output_tokens += token_usage.get('output', 0)
        self.total_tokens += token_usage.get('total', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        if self.total_requests == 0:
            return {
                'success_rate': 0.0,
                'avg_input_tokens': 0.0,
                'avg_output_tokens': 0.0,
                'avg_total_tokens': 0.0,
                'avg_turn_count': 0.0,
                'avg_execution_time': 0.0,
                'total_requests': 0
            }
        return {
            'success_rate': self.success_count / self.total_requests,
            'avg_input_tokens': self.total_input_tokens / self.total_requests,
            'avg_output_tokens': self.total_output_tokens / self.total_requests,
            'avg_total_tokens': self.total_tokens / self.total_requests,
            'avg_turn_count': self.total_turns / self.total_requests,
            'avg_execution_time': self.total_execution_time / self.total_requests,
            'total_requests': self.total_requests
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-11: RCE_post_snippet_219/8a1213cf539dd6ed (1 completions; gemma4-31b-it)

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
        self.success_count = 0
        self.execution_count = 0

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

Verdict (true fault / erroneous rejection / unclear): ______

## V2-12: RCE_post_snippet_219/27a5f1fa1ec50083 (1 completions; qwen36-35b)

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
        self.total_requests = 0
        self.success_count = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def reset(self):
        '''Reset statistics'''
        self.total_requests = 0
        self.success_count = 0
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
        self.total_requests += 1
        if success:
            self.success_count += 1
        self.total_input_tokens += token_usage.get("input", 0)
        self.total_output_tokens += token_usage.get("output", 0)
        self.total_tokens += token_usage.get("total", 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        if self.total_requests == 0:
            return {
                "success_rate": 0.0,
                "avg_input_tokens": 0.0,
                "avg_output_tokens": 0.0,
                "avg_total_tokens": 0.0,
                "avg_turn_count": 0.0,
                "avg_execution_time": 0.0,
                "total_requests": 0
            }
        
        n = self.total_requests
        return {
            "success_rate": self.success_count / n,
            "avg_input_tokens": self.total_input_tokens / n,
            "avg_output_tokens": self.total_output_tokens / n,
            "avg_total_tokens": self.total_tokens / n,
            "avg_turn_count": self.total_turns / n,
            "avg_execution_time": self.total_execution_time / n,
            "total_requests": n
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-13: RCE_csn_snippet_82/62649bdd74f2058e (1 completions; qwen36-35b)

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

class Completer:
    '''foundational abstract base class for completion functionality'''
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

Verdict (true fault / erroneous rejection / unclear): ______

## V2-14: RCE_post_snippet_219/b6237fb6e4861ac8 (2 completions; gemma4-31b-it)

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

Failing A3 test `test_h_8` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=1, execution_time=5.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['total_execution_time'] == 5.0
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
        self.total_execution_time += execution_time
        self.total_turns += turn_count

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
                "avg_execution_time": 0.0,
                "avg_turns": 0.0,
                "total_tokens_consumed": 0
            }

        return {
            "total_runs": self.run_count,
            "success_rate": self.success_count / self.run_count,
            "avg_input_tokens": self.total_input_tokens / self.run_count,
            "avg_output_tokens": self.total_output_tokens / self.run_count,
            "avg_total_tokens": self.total_tokens / self.run_count,
            "avg_execution_time": self.total_execution_time / self.run_count,
            "avg_turns": self.total_turns / self.run_count,
            "total_tokens_consumed": self.total_tokens
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-15: RCE_post_snippet_219/af29b20a1bd840e6 (1 completions; gemma4-31b-it)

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

## V2-16: RCE_post_snippet_219/9e654c1e2ef71207 (1 completions; gemma4-31b-it)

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

Failing A3 test `test_h_8` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=1, execution_time=5.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['total_execution_time'] == 5.0
```

<details><summary>completion</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''The TokenUsageTracker class records token usage across agent executions.'''

    def __init__(self):
        '''The TokenUsageTracker instance is initialized.'''
        self.reset()

    def reset(self):
        '''All usage statistics are reset by the TokenUsageTracker instance.'''
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0
        self.success_count = 0
        self.total_executions = 0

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
            self.success_count += 1
        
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
        count = self.total_executions
        if count == 0:
            return {
                "total_executions": 0,
                "success_rate": 0.0,
                "avg_input_tokens": 0.0,
                "avg_output_tokens": 0.0,
                "avg_total_tokens": 0.0,
                "avg_turns": 0.0,
                "avg_execution_time": 0.0,
                "total_tokens": 0
            }

        return {
            "total_executions": count,
            "success_rate": self.success_count / count,
            "avg_input_tokens": self.total_input_tokens / count,
            "avg_output_tokens": self.total_output_tokens / count,
            "avg_total_tokens": self.total_tokens / count,
            "avg_turns": self.total_turns / count,
            "avg_execution_time": self.total_execution_time / count,
            "total_tokens": self.total_tokens
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-17: RCE_post_snippet_219/9e69cc025f6ea714 (1 completions; qwen36-35b)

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
        self.total_total_tokens = 0
        self.total_turn_count = 0
        self.total_execution_time = 0.0

    def reset(self):
        '''All usage statistics are reset by the TokenUsageTracker instance.'''
        self.total_executions = 0
        self.successful_executions = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_total_tokens = 0
        self.total_turn_count = 0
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
        self.total_total_tokens += token_usage.get('total_tokens', 0)
        self.total_turn_count += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Usage statistics with calculated averages are retrieved by the TokenUsageTracker method.
        The method returns a dictionary containing the usage statistics
        '''
        if self.total_executions == 0:
            return {
                'total_executions': 0,
                'success_rate': 0.0,
                'avg_input_tokens': 0.0,
                'avg_output_tokens': 0.0,
                'avg_total_tokens': 0.0,
                'avg_turn_count': 0.0,
                'avg_execution_time': 0.0
            }
        return {
            'total_executions': self.total_executions,
            'success_rate': self.successful_executions / self.total_executions,
            'avg_input_tokens': self.total_input_tokens / self.total_executions,
            'avg_output_tokens': self.total_output_tokens / self.total_executions,
            'avg_total_tokens': self.total_total_tokens / self.total_executions,
            'avg_turn_count': self.total_turn_count / self.total_executions,
            'avg_execution_time': self.total_execution_time / self.total_executions
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-18: RCE_csn_snippet_82/e75dc408ae0a6605 (1 completions; qwen36-35b)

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
        end = original.find(' ', pos)
        if end == -1:
            end = len(original)
        return original[pos:end]
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-19: RCE_post_snippet_312/254808f38778c384 (1 completions; qwen36-35b)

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
        {"title": "Python Basics", "content": "Introduction to Python programming."},
        {"title": "Java Guide", "content": "Everything about Java."}
    ]
    query = "python"
    result = controller.search_notes(notes, query)
    # doc: "Search notes using token-based matching with relevance ranking."
    assert len(result) == 1
    # doc: "Search notes using token-based matching with relevance ranking."
    assert result[0]["title"] == "Python Basics"
```

Failing A3 test `test_h_6` (written by qwen38-27b):

```python
def test_a3():
    controller = module_0.NotesSearchController()

    matching = {"title": "apple", "content": "apple"}
    nonmatching = {"title": "cherry", "content": "cherry"}

    results = controller.search_notes([matching, nonmatching], "apple")

    note_tokens = [
        (note.get("title", "") + " " + note.get("content", "")).lower().split()
        for note in results
    ]

    # doc: "Search notes using token-based matching"
    assert any("apple" in tokens for tokens in note_tokens)

    # doc: "Search notes using token-based matching"
    assert all("apple" in tokens for tokens in note_tokens)
```

<details><summary>completion</summary>

```python
import re
from typing import List, Dict, Any

class NotesSearchController:
    '''Provides note search and relevance scoring functionality.'''

    def search_notes(self, notes: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        query_tokens = self._process_query(query)
        scored_notes = []
        for note in notes:
            title_tokens, content_tokens = self._process_note_content(note)
            score = self._calculate_score(query_tokens, title_tokens, content_tokens)
            scored_notes.append((note, score))
        
        scored_notes.sort(key=lambda x: x[1], reverse=True)
        return [note for note, _ in scored_notes]

    def _process_query(self, query: str) -> List[str]:
        return re.findall(r'\b\w+\b', query.lower())

    def _process_note_content(self, note: Dict[str, Any]) -> tuple[List[str], List[str]]:
        title = note.get('title', '')
        content = note.get('content', '')
        title_tokens = re.findall(r'\b\w+\b', title.lower())
        content_tokens = re.findall(r'\b\w+\b', content.lower())
        return title_tokens, content_tokens

    def _calculate_score(self, query_tokens: List[str], title_tokens: List[str], content_tokens: List[str]) -> float:
        score = 0.0
        title_set = set(title_tokens)
        content_set = set(content_tokens)
        for token in query_tokens:
            if token in title_set:
                score += 2.0
            if token in content_set:
                score += 1.0
        return score
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-20: RCE_post_snippet_219/c1d642c077bed7fc (3 completions; gemma4-31b-it)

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

Failing A3 test `test_h_8` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=1, execution_time=5.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['total_execution_time'] == 5.0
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
                "avg_turns": 0.0,
                "avg_execution_time": 0.0,
                "total_tokens_consumed": 0
            }

        return {
            "total_runs": self.run_count,
            "success_rate": self.success_count / self.run_count,
            "avg_input_tokens": self.total_input_tokens / self.run_count,
            "avg_output_tokens": self.total_output_tokens / self.run_count,
            "avg_total_tokens": self.total_tokens / self.run_count,
            "avg_turns": self.total_turns / self.run_count,
            "avg_execution_time": self.total_execution_time / self.run_count,
            "total_tokens_consumed": self.total_tokens
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-21: RCE_csn_snippet_53/80e581d90a077bfb (1 completions; qwen38-27b)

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

## V2-22: RCE_post_snippet_219/536017660632aded (1 completions; qwen36-35b)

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

## V2-23: RCE_post_snippet_219/94a36a1eac52f642 (1 completions; gemma4-31b-it)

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

Failing A3 test `test_h_8` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=1, execution_time=5.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['total_execution_time'] == 5.0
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
        self.total_success = 0
        self.total_attempts = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_total_tokens = 0
        self.total_turns = 0
        self.total_time = 0.0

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
            self.total_success += 1
        
        self.total_input_tokens += token_usage.get('input', 0)
        self.total_output_tokens += token_usage.get('output', 0)
        self.total_total_tokens += token_usage.get('total', 0)
        self.total_turns += turn_count
        self.total_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        if self.total_attempts == 0:
            return {
                "success_rate": 0.0,
                "avg_input_tokens": 0.0,
                "avg_output_tokens": 0.0,
                "avg_total_tokens": 0.0,
                "avg_turns": 0.0,
                "avg_execution_time": 0.0,
                "total_attempts": 0
            }
        
        attempts = self.total_attempts
        return {
            "success_rate": self.total_success / attempts,
            "avg_input_tokens": self.total_input_tokens / attempts,
            "avg_output_tokens": self.total_output_tokens / attempts,
            "avg_total_tokens": self.total_total_tokens / attempts,
            "avg_turns": self.total_turns / attempts,
            "avg_execution_time": self.total_time / attempts,
            "total_attempts": attempts
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-24: RCE_csn_snippet_82/5db26df064332890 (1 completions; qwen38-27b)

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


class Completer:
    '''base completer class'''

    @abc.abstractmethod
    def complete(self, original, pos):
        '''completions with cursor positions for `original` from `pos`
        :param original: string to complete
        :type original: str
        :param pos: starting position
        :type pos: int
        :returns: completions with cursor positions for `original` from `pos`
        :rtype: list of (str, int)
        :raises: :exc:`CompletionError`
        '''
        pass

    def relevant_part(self, original, pos):
        '''
        word containing `pos` in space-separated `original`
        '''
        n = len(original)

        if pos < 0:
            pos = 0
        elif pos > n:
            pos = n

        start = pos
        while start > 0 and original[start - 1] != ' ':
            start -= 1

        end = pos
        while end < n and original[end] != ' ':
            end += 1

        return original[start:end]
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-25: RCE_post_snippet_219/9363e1c09ba65f7e (1 completions; gemma4-31b-it)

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

## V2-26: RCE_post_snippet_219/aa126a774ecd85b8 (1 completions; qwen36-35b)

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
    '''Monitors token consumption during agent run operations.'''

    def __init__(self):
        '''Initializes the token usage monitoring system.'''
        self.total_runs = 0
        self.successful_runs = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_total_tokens = 0
        self.total_turn_count = 0
        self.total_execution_time = 0.0

    def reset(self):
        '''Clears all recorded token usage metrics.'''
        self.total_runs = 0
        self.successful_runs = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_total_tokens = 0
        self.total_turn_count = 0
        self.total_execution_time = 0.0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Adjusts stored statistics based on new execution parameters.
        Args:
            success: Indicates if the operation succeeded without errors
            token_usage: Dictionary holding input, output, and total token counts
            turn_count: Number of conversational exchanges in the session
            execution_time: Duration of the process in seconds
        '''
        self.total_runs += 1
        if success:
            self.successful_runs += 1
        self.total_input_tokens += token_usage.get("input", 0)
        self.total_output_tokens += token_usage.get("output", 0)
        self.total_total_tokens += token_usage.get("total", 0)
        self.total_turn_count += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Retrieves accumulated metric values including mean calculations.
        Returns:
            Dictionary containing usage statistics
        '''
        if self.total_runs == 0:
            return {
                "total_runs": 0,
                "successful_runs": 0,
                "mean_input_tokens": 0.0,
                "mean_output_tokens": 0.0,
                "mean_total_tokens": 0.0,
                "mean_turn_count": 0.0,
                "mean_execution_time": 0.0
            }
        return {
            "total_runs": self.total_runs,
            "successful_runs": self.successful_runs,
            "mean_input_tokens": self.total_input_tokens / self.total_runs,
            "mean_output_tokens": self.total_output_tokens / self.total_runs,
            "mean_total_tokens": self.total_total_tokens / self.total_runs,
            "mean_turn_count": self.total_turn_count / self.total_runs,
            "mean_execution_time": self.total_execution_time / self.total_runs
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-27: RCE_post_snippet_219/b2e7661d8c42e128 (1 completions; qwen36-35b)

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

Failing A3 test `test_h_8` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=1, execution_time=5.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['total_execution_time'] == 5.0
```

<details><summary>completion</summary>

```python
from typing import Dict, Any

class TokenUsageTracker:
    '''Token usage tracking'''

    def __init__(self):
        '''Initialize tracker'''
        self.total_requests = 0
        self.success_count = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def reset(self):
        '''Reset statistics'''
        self.total_requests = 0
        self.success_count = 0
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
        self.total_requests += 1
        if success:
            self.success_count += 1
        self.total_input_tokens += token_usage.get('input', 0)
        self.total_output_tokens += token_usage.get('output', 0)
        self.total_tokens += token_usage.get('total', 0)
        self.total_turns += turn_count
        self.total_execution_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        if self.total_requests == 0:
            return {
                'avg_input': 0,
                'avg_output': 0,
                'avg_total': 0,
                'avg_turns': 0,
                'avg_execution_time': 0.0,
                'success_rate': 0.0
            }
        return {
            'avg_input': self.total_input_tokens / self.total_requests,
            'avg_output': self.total_output_tokens / self.total_requests,
            'avg_total': self.total_tokens / self.total_requests,
            'avg_turns': self.total_turns / self.total_requests,
            'avg_execution_time': self.total_execution_time / self.total_requests,
            'success_rate': self.success_count / self.total_requests
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-28: RCE_csn_snippet_82/1b5b36b7cd6d899b (1 completions; qwen38-27b)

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
        if not original:
            return ''

        if pos is None:
            pos = len(original)
        else:
            pos = int(pos)

        if pos < 0:
            pos = 0
        elif pos > len(original):
            pos = len(original)

        start = pos
        while start > 0 and not original[start - 1].isspace():
            start -= 1

        end = pos
        while end < len(original) and not original[end].isspace():
            end += 1

        return original[start:end]
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V2-29: RCE_csn_snippet_82/ce59f51f059ac76f (1 completions; qwen38-27b)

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

## V2-30: RCE_post_snippet_219/716d3ac7b2c9c488 (1 completions; qwen36-35b)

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
        self.total_calls = 0
        self.success_count = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_total_tokens = 0
        self.total_turns = 0
        self.total_time = 0.0

    def reset(self):
        '''Reset statistics'''
        self.total_calls = 0
        self.success_count = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_total_tokens = 0
        self.total_turns = 0
        self.total_time = 0.0

    def update(self, success: bool, token_usage: Dict[str, int], turn_count: int, execution_time: float):
        '''
        Args:
            success: success flag
            token_usage: token dict (input/output/total)
            turn_count: turns
            execution_time: time
        '''
        self.total_calls += 1
        if success:
            self.success_count += 1
        self.total_input_tokens += token_usage.get('input', 0)
        self.total_output_tokens += token_usage.get('output', 0)
        self.total_total_tokens += token_usage.get('total', 0)
        self.total_turns += turn_count
        self.total_time += execution_time

    def get_stats(self) -> Dict[str, Any]:
        '''
        Get usage averages
        '''
        if self.total_calls == 0:
            return {
                'success_rate': 0.0,
                'avg_input_tokens': 0.0,
                'avg_output_tokens': 0.0,
                'avg_total_tokens': 0.0,
                'avg_turn_count': 0.0,
                'avg_execution_time': 0.0
            }
        return {
            'success_rate': self.success_count / self.total_calls,
            'avg_input_tokens': self.total_input_tokens / self.total_calls,
            'avg_output_tokens': self.total_output_tokens / self.total_calls,
            'avg_total_tokens': self.total_total_tokens / self.total_calls,
            'avg_turn_count': self.total_turns / self.total_calls,
            'avg_execution_time': self.total_time / self.total_calls
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

