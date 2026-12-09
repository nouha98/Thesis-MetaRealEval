# A3 v1: erroneous-rejection review (decisions 10.6)

N_v1 = 193 programs (289 completions) pass P and A2 and fail >= 1 A3 v1 test; k = 30 drawn with random.Random(20261126).

Judge against the **skeleton docstrings** and the contract only: *true fault* / *erroneous rejection* / *unclear*. Write the verdicts in `items.csv`.

## V1-1: RCE_post_snippet_312/0c895eba28f892af (1 completions; qwen38-27b)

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
from typing import Any, Dict, List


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
        for note in notes or []:
            title_tokens, content_tokens = self._process_note_content(note)
            score = self._calculate_score(query_tokens, title_tokens, content_tokens)
            if score > 0:
                scored_notes.append((score, note))

        scored_notes.sort(key=lambda item: item[0], reverse=True)
        return [note for _, note in scored_notes]

    def _process_query(self, query: str) -> List[str]:
        '''
        Tokenize and normalize the search query.
        '''
        return self._tokenize(query)

    def _process_note_content(self, note: Dict[str, Any]) -> tuple[List[str], List[str]]:
        '''
        Tokenize and normalize note title and content.
        '''
        title_tokens = self._tokenize(note.get("title", ""))
        content_tokens = self._tokenize(note.get("content", ""))
        return title_tokens, content_tokens

    def _calculate_score(
        self,
        query_tokens: List[str],
        title_tokens: List[str],
        content_tokens: List[str],
    ) -> float:
        '''
        Calculate a relevance score for a note based on query tokens.
        '''
        query_set = set(query_tokens or [])
        title_set = set(title_tokens or [])
        content_set = set(content_tokens or [])

        score = 0.0
        for token in query_set:
            if token in title_set:
                score += 3.0
            if token in content_set:
                score += 1.0

        return score

    def _tokenize(self, text: Any) -> List[str]:
        if text is None:
            return []

        if isinstance(text, (list, tuple, set)):
            text = " ".join(str(item) for item in text)

        normalized = str(text).lower()
        return re.findall(r"[^\W_]+", normalized, flags=re.UNICODE)
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-2: RCE_post_snippet_219/f76ea9c09b05251e (1 completions; gemma4-31b-it)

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

Failing A3 test `test_h_6` (written by gemma4-31b-it):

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
        if self.execution_count == 0:
            return {
                "total_executions": 0,
                "success_rate": 0.0,
                "total_tokens": 0,
                "avg_tokens_per_execution": 0.0,
                "avg_turns_per_execution": 0.0,
                "avg_execution_time": 0.0
            }

        return {
            "total_executions": self.execution_count,
            "success_rate": self.success_count / self.execution_count,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "avg_tokens_per_execution": self.total_tokens / self.execution_count,
            "avg_turns_per_execution": self.total_turns / self.execution_count,
            "avg_execution_time": self.total_execution_time / self.execution_count
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-3: RCE_csn_snippet_53/78f1534a7b6dc8ba (1 completions; qwen38-27b)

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
    # The docstring states it "Breaks an integer into a specified number of True/False bits."
    # Standard bit representation for the integer 1 with 2 bits is [True, False] (LSB first).
    # The faulty implementation reverses this to [False, True].
    bits_converter = module_0.Bits(2)
    result = bits_converter(1)
    
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert result == [True, False]
```

Failing A3 test `test_h_8` (written by qwen36-35b):

```python
def test_a3():
    b = module_0.Bits(2)
    vals = b(1)
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert len(vals) == 2
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert vals[0] is True
```

Failing A3 test `test_h_10` (written by qwen38-27b):

```python
def test_a3():
    bits = module_0.Bits(2)
    # doc: "Convert the integer to the list of True/False values."
    assert bits(1) == [True, False]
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

## V1-4: RCE_post_snippet_312/9170ea97a67e5c04 (1 completions; qwen38-27b)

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
from __future__ import annotations

import re
from typing import Any, Dict, List


class NotesSearchController:
    '''Manages the functionality for searching through notes and computing their relevance scores.'''

    def search_notes(self, notes: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        '''
        Performs a search across notes via token matching and relevance-based ranking. The results are ordered according to their computed relevance scores.
        '''
        query_tokens = self._process_query(query)
        if not query_tokens:
            return []

        scored_notes = []
        for index, note in enumerate(notes):
            title_tokens, content_tokens = self._process_note_content(note)
            score = self._calculate_score(query_tokens, title_tokens, content_tokens)
            if score > 0:
                scored_notes.append((score, index, note))

        scored_notes.sort(key=lambda item: (-item[0], item[1]))
        return [note for _, _, note in scored_notes]

    def _process_query(self, query: str) -> List[str]:
        '''
        Convert the search query into tokens and apply normalization.
        '''
        if not query:
            return []
        return re.findall(r'[^\W_]+', query.lower())

    def _process_note_content(self, note: Dict[str, Any]) -> tuple[List[str], List[str]]:
        '''
        Process the note's title and content by tokenizing and normalizing them.
        '''
        title = note.get('title', '')
        content = note.get('content', '')

        title_text = '' if title is None else title if isinstance(title, str) else str(title)
        content_text = '' if content is None else content if isinstance(content, str) else str(content)

        title_tokens = re.findall(r'[^\W_]+', title_text.lower())
        content_tokens = re.findall(r'[^\W_]+', content_text.lower())

        return title_tokens, content_tokens

    def _calculate_score(self, query_tokens: List[str], title_tokens: List[str], content_tokens: List[str]) -> float:
        '''
        Determine a relevance score for a note using the tokens from the search query.
        '''
        if not query_tokens:
            return 0.0

        score = 0.0
        for token in query_tokens:
            score += (2.0 * title_tokens.count(token)) + content_tokens.count(token)

        return score
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-5: RCE_post_snippet_312/c002abc2ea1d7f8f (1 completions; qwen36-35b)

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

Failing A3 test `test_h_6` (written by qwen38-27b):

```python
def test_a3():
    controller = module_0.NotesSearchController()
    notes = [
        {'id': 1, 'title': 'alpha', 'content': 'beta'},
        {'id': 2, 'title': 'gamma', 'content': 'delta'},
    ]
    results = controller.search_notes(notes, 'alpha')
    # doc: "Search notes using token-based matching"
    assert len(results) == 1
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
            scored_notes.append((score, note))
        
        scored_notes.sort(key=lambda x: x[0], reverse=True)
        return [note for _, note in scored_notes]

    def _process_query(self, query: str) -> List[str]:
        if not query:
            return []
        return re.findall(r'\b\w+\b', query.lower())

    def _process_note_content(self, note: Dict[str, Any]) -> tuple[List[str], List[str]]:
        title = note.get('title', '')
        content = note.get('content', '')
        return self._process_query(title), self._process_query(content)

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

## V1-6: RCE_csn_snippet_82/3e3685b0624cd354 (1 completions; qwen38-27b)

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

## V1-7: RCE_post_snippet_219/5cb4a25c85432eeb (1 completions; qwen36-35b)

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

Failing A3 test `test_h_6` (written by gemma4-31b-it):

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

Failing A3 test `test_h_7` (written by gemma4-31b-it):

```python
import pytest

def test_a3():
    # Initialize tracker
    tracker = module_0.TokenUsageTracker()
    
    # Define input values
    token_usage = {'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}
    turn_count = 2
    execution_time = 1.5
    
    # Update statistics
    # doc: "Update usage statistics."
    tracker.update(True, token_usage, turn_count, execution_time)
    
    # Get stats
    # doc: "Get usage statistics with calculated averages."
    stats = tracker.get_stats()
    
    # Verify execution time is tracked and factored into statistics
    # The reference implementation stores total_execution_time and calculates avg_execution_time
    # based on the execution_time argument provided to update().
    # doc: "Get usage statistics with calculated averages."
    assert stats.get('avg_execution_time', 0.0) == execution_time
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

Failing A3 test `test_h_10` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 100, 'output_tokens': 50, 'total_tokens': 150}, turn_count=2, execution_time=3.5)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert 'avg_execution_time' in stats
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_execution_time'] == 3.5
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

## V1-8: RCE_post_snippet_219/74c84152f2bb8d15 (1 completions; gemma4-31b-it)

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

Failing A3 test `test_h_6` (written by gemma4-31b-it):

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

Failing A3 test `test_h_7` (written by gemma4-31b-it):

```python
import pytest

def test_a3():
    # Initialize tracker
    tracker = module_0.TokenUsageTracker()
    
    # Define input values
    token_usage = {'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}
    turn_count = 2
    execution_time = 1.5
    
    # Update statistics
    # doc: "Update usage statistics."
    tracker.update(True, token_usage, turn_count, execution_time)
    
    # Get stats
    # doc: "Get usage statistics with calculated averages."
    stats = tracker.get_stats()
    
    # Verify execution time is tracked and factored into statistics
    # The reference implementation stores total_execution_time and calculates avg_execution_time
    # based on the execution_time argument provided to update().
    # doc: "Get usage statistics with calculated averages."
    assert stats.get('avg_execution_time', 0.0) == execution_time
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

Failing A3 test `test_h_10` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 100, 'output_tokens': 50, 'total_tokens': 150}, turn_count=2, execution_time=3.5)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert 'avg_execution_time' in stats
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_execution_time'] == 3.5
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
        self.successful_executions = 0
        self.total_executions = 0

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
        num_execs = self.total_executions if self.total_executions > 0 else 1
        
        return {
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "total_turns": self.total_turns,
            "total_execution_time": self.total_execution_time,
            "total_executions": self.total_executions,
            "success_rate": self.successful_executions / num_execs,
            "avg_input_tokens_per_exec": self.total_input_tokens / num_execs,
            "avg_output_tokens_per_exec": self.total_output_tokens / num_execs,
            "avg_total_tokens_per_exec": self.total_tokens / num_execs,
            "avg_turns_per_exec": self.total_turns / num_execs,
            "avg_execution_time_per_exec": self.total_execution_time / num_execs,
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-9: RCE_post_snippet_312/9ca2d69eaa41c2fe (1 completions; qwen38-27b)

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
from __future__ import annotations

from typing import List, Dict, Any
import re


class NotesSearchController:
    '''Manages the functionality for searching through notes and computing their relevance scores.'''

    def search_notes(self, notes: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        '''
        Performs a search across notes via token matching and relevance-based ranking. The results are ordered according to their computed relevance scores.
        '''
        query_tokens = self._process_query(query)

        if not query_tokens:
            return []

        results: List[Dict[str, Any]] = []

        for note in notes:
            title_tokens, content_tokens = self._process_note_content(note)
            score = self._calculate_score(query_tokens, title_tokens, content_tokens)

            if score > 0:
                result = dict(note)
                result["score"] = score
                results.append(result)

        results.sort(key=lambda item: item.get("score", 0.0), reverse=True)
        return results

    def _process_query(self, query: str) -> List[str]:
        '''
        Convert the search query into tokens and apply normalization.
        '''
        if not query:
            return []

        return [token for token in re.findall(r"\w+", query.lower()) if token]

    def _process_note_content(self, note: Dict[str, Any]) -> tuple[List[str], List[str]]:
        '''
        Process the note's title and content by tokenizing and normalizing them.
        '''
        title = str(note.get("title") or "")
        content = str(note.get("content") or "")

        title_tokens = self._process_query(title)
        content_tokens = self._process_query(content)

        return title_tokens, content_tokens

    def _calculate_score(
        self,
        query_tokens: List[str],
        title_tokens: List[str],
        content_tokens: List[str]
    ) -> float:
        '''
        Determine a relevance score for a note using the tokens from the search query.
        '''
        if not query_tokens:
            return 0.0

        unique_query_tokens = set(query_tokens)
        score = 0.0

        for token in unique_query_tokens:
            if token in title_tokens:
                score += 3.0
            if token in content_tokens:
                score += 1.0

        return float(score)
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-10: RCE_post_snippet_219/05a19ea7f329cc3d (1 completions; gemma4-31b-it)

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

Failing A3 test `test_h_6` (written by gemma4-31b-it):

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

## V1-11: RCE_post_snippet_312/9bc612851a003450 (1 completions; gemma4-31b-it)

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
from typing import List, Dict, Any
import re

class NotesSearchController:
    '''Manages the functionality for searching through notes and computing their relevance scores.'''

    def search_notes(self, notes: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        '''
        Performs a search across notes via token matching and relevance-based ranking. The results are ordered according to their computed relevance scores.
        '''
        query_tokens = self._process_query(query)
        if not query_tokens:
            return []

        scored_notes = []
        for note in notes:
            title_tokens, content_tokens = self._process_note_content(note)
            score = self._calculate_score(query_tokens, title_tokens, content_tokens)
            if score > 0:
                # Create a shallow copy to avoid mutating the original note dictionary
                note_with_score = note.copy()
                note_with_score['_relevance_score'] = score
                scored_notes.append(note_with_score)

        # Sort by score in descending order
        scored_notes.sort(key=lambda x: x['_relevance_score'], reverse=True)
        return scored_notes

    def _process_query(self, query: str) -> List[str]:
        '''
        Convert the search query into tokens and apply normalization.
        '''
        if not query:
            return []
        # Normalize: lowercase and split by non-alphanumeric characters
        tokens = re.findall(r'\w+', query.lower())
        return tokens

    def _process_note_content(self, note: Dict[str, Any]) -> tuple[List[str], List[str]]:
        '''
        Process the note's title and content by tokenizing and normalizing them.
        '''
        title = note.get('title', '')
        content = note.get('content', '')
        
        title_tokens = re.findall(r'\w+', title.lower()) if title else []
        content_tokens = re.findall(r'\w+', content.lower()) if content else []
        
        return title_tokens, content_tokens

    def _calculate_score(self, query_tokens: List[str], title_tokens: List[str], content_tokens: List[str]) -> float:
        '''
        Determine a relevance score for a note using the tokens from the search query.
        Weights: Title matches are worth more than content matches.
        '''
        score = 0.0
        title_weight = 5.0
        content_weight = 1.0

        for token in query_tokens:
            # Count occurrences of query token in title and content
            score += title_tokens.count(token) * title_weight
            score += content_tokens.count(token) * content_weight
            
        return score
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-12: RCE_post_snippet_312/9b323b63683df426 (1 completions; qwen36-35b)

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

Failing A3 test `test_h_6` (written by qwen38-27b):

```python
def test_a3():
    controller = module_0.NotesSearchController()
    notes = [
        {'id': 1, 'title': 'alpha', 'content': 'beta'},
        {'id': 2, 'title': 'gamma', 'content': 'delta'},
    ]
    results = controller.search_notes(notes, 'alpha')
    # doc: "Search notes using token-based matching"
    assert len(results) == 1
```

<details><summary>completion</summary>

```python
import re
from collections import Counter
from typing import List, Dict, Any

class NotesSearchController:
    '''Handles notes search logic and scoring.'''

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
        title = str(note.get('title', ''))
        content = str(note.get('content', ''))
        title_tokens = re.findall(r'\b\w+\b', title.lower())
        content_tokens = re.findall(r'\b\w+\b', content.lower())
        return title_tokens, content_tokens

    def _calculate_score(self, query_tokens: List[str], title_tokens: List[str], content_tokens: List[str]) -> float:
        unique_query = set(query_tokens)
        title_counts = Counter(title_tokens)
        content_counts = Counter(content_tokens)
        
        score = 0.0
        for token in unique_query:
            score += title_counts[token] * 2.0
            score += content_counts[token] * 1.0
        return score
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-13: RCE_post_snippet_219/5cc29df57188174e (1 completions; qwen36-35b)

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

Failing A3 test `test_h_6` (written by gemma4-31b-it):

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
        self.total_input_tokens += token_usage.get("input_tokens", 0)
        self.total_output_tokens += token_usage.get("output_tokens", 0)
        self.total_tokens += token_usage.get("total_tokens", 0)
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
            "total_executions": n,
            "successful_executions": self.successful_executions,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_tokens,
            "total_turns": self.total_turns,
            "total_execution_time": self.total_execution_time,
            "avg_input_tokens": self.total_input_tokens / n if n > 0 else 0.0,
            "avg_output_tokens": self.total_output_tokens / n if n > 0 else 0.0,
            "avg_tokens": self.total_tokens / n if n > 0 else 0.0,
            "avg_turns": self.total_turns / n if n > 0 else 0.0,
            "avg_execution_time": self.total_execution_time / n if n > 0 else 0.0,
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-14: RCE_csn_snippet_82/541e54c9a3c357c5 (1 completions; qwen38-27b)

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
        if pos < 0:
            pos = 0
        elif pos > len(original):
            pos = len(original)

        return original[:pos].rsplit(' ', 1)[-1]
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-15: RCE_post_snippet_219/ba9d148706e2c53a (1 completions; qwen36-35b)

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

Failing A3 test `test_h_6` (written by gemma4-31b-it):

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

## V1-16: RCE_post_snippet_219/81c99383191b0a70 (1 completions; gemma4-31b-it)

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

Failing A3 test `test_h_6` (written by gemma4-31b-it):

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

Failing A3 test `test_h_7` (written by gemma4-31b-it):

```python
import pytest

def test_a3():
    # Initialize tracker
    tracker = module_0.TokenUsageTracker()
    
    # Define input values
    token_usage = {'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}
    turn_count = 2
    execution_time = 1.5
    
    # Update statistics
    # doc: "Update usage statistics."
    tracker.update(True, token_usage, turn_count, execution_time)
    
    # Get stats
    # doc: "Get usage statistics with calculated averages."
    stats = tracker.get_stats()
    
    # Verify execution time is tracked and factored into statistics
    # The reference implementation stores total_execution_time and calculates avg_execution_time
    # based on the execution_time argument provided to update().
    # doc: "Get usage statistics with calculated averages."
    assert stats.get('avg_execution_time', 0.0) == execution_time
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

Failing A3 test `test_h_10` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 100, 'output_tokens': 50, 'total_tokens': 150}, turn_count=2, execution_time=3.5)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert 'avg_execution_time' in stats
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_execution_time'] == 3.5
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

## V1-17: RCE_post_snippet_219/1ec73a5e3b368737 (1 completions; qwen36-35b)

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
        self.success_count = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_total_tokens = 0
        self.total_turns = 0
        self.total_execution_time = 0.0

    def reset(self):
        '''All usage statistics are reset by the TokenUsageTracker instance.'''
        self.total_executions = 0
        self.success_count = 0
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
            self.success_count += 1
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
                'total_executions': 0,
                'success_rate': 0.0,
                'avg_input_tokens': 0.0,
                'avg_output_tokens': 0.0,
                'avg_total_tokens': 0.0,
                'avg_turn_count': 0.0,
                'avg_execution_time': 0.0
            }
        return {
            'total_executions': n,
            'success_rate': self.success_count / n,
            'avg_input_tokens': self.total_input_tokens / n,
            'avg_output_tokens': self.total_output_tokens / n,
            'avg_total_tokens': self.total_total_tokens / n,
            'avg_turn_count': self.total_turns / n,
            'avg_execution_time': self.total_execution_time / n
        }
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-18: RCE_post_snippet_312/4b74ca0cc3b44387 (1 completions; gemma4-31b-it)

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
        if not query:
            return notes

        query_tokens = self._process_query(query)
        scored_notes = []

        for note in notes:
            title_tokens, content_tokens = self._process_note_content(note)
            score = self._calculate_score(query_tokens, title_tokens, content_tokens)
            if score > 0:
                # Store score temporarily to sort
                scored_notes.append((score, note))

        # Sort by score descending
        scored_notes.sort(key=lambda x: x[0], reverse=True)
        
        return [note for score, note in scored_notes]

    def _process_query(self, query: str) -> List[str]:
        '''
        Tokenize and normalize the search query.
        '''
        return re.findall(r'\w+', query.lower())

    def _process_note_content(self, note: Dict[str, Any]) -> tuple[List[str], List[str]]:
        '''
        Tokenize and normalize note title and content.
        '''
        title = note.get('title', '')
        content = note.get('content', '')
        
        title_tokens = re.findall(r'\w+', title.lower())
        content_tokens = re.findall(r'\w+', content.lower())
        
        return title_tokens, content_tokens

    def _calculate_score(self, query_tokens: List[str], title_tokens: List[str], content_tokens: List[str]) -> float:
        '''
        Calculate a relevance score for a note based on query tokens.
        Title matches are weighted higher than content matches.
        '''
        score = 0.0
        for token in query_tokens:
            # Weight for title match
            score += title_tokens.count(token) * 10.0
            # Weight for content match
            score += content_tokens.count(token) * 1.0
            
        return score
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-19: RCE_csn_snippet_82/62649bdd74f2058e (1 completions; qwen36-35b)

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

## V1-20: RCE_post_snippet_312/3850d877ced9679d (1 completions; qwen36-35b)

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

Failing A3 test `test_h_6` (written by qwen38-27b):

```python
def test_a3():
    controller = module_0.NotesSearchController()
    notes = [
        {'id': 1, 'title': 'alpha', 'content': 'beta'},
        {'id': 2, 'title': 'gamma', 'content': 'delta'},
    ]
    results = controller.search_notes(notes, 'alpha')
    # doc: "Search notes using token-based matching"
    assert len(results) == 1
```

<details><summary>completion</summary>

```python
import re
from collections import Counter
from typing import List, Dict, Any

class NotesSearchController:
    '''Handles notes search logic and scoring.'''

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
        title_counts = Counter(title_tokens)
        content_counts = Counter(content_tokens)
        for token in query_tokens:
            score += title_counts.get(token, 0) * 2.0
            score += content_counts.get(token, 0) * 1.0
        return score
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-21: RCE_post_snippet_312/a9b3e0ab72f66875 (1 completions; gemma4-31b-it)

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
from typing import List, Dict, Any
import re

class NotesSearchController:
    '''Provides note search and relevance scoring functionality.'''

    def search_notes(self, notes: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        '''
        Executes token-based matching with relevance ranking for notes and returns notes sorted by relevance score.
        '''
        query_tokens = self._process_query(query)
        if not query_tokens:
            return notes

        scored_notes = []
        for note in notes:
            title_tokens, content_tokens = self._process_note_content(note)
            score = self._calculate_score(query_tokens, title_tokens, content_tokens)
            if score > 0:
                # Create a copy to avoid mutating original data while adding the score
                note_with_score = note.copy()
                note_with_score['_relevance_score'] = score
                scored_notes.append(note_with_score)

        # Sort by score descending
        scored_notes.sort(key=lambda x: x['_relevance_score'], reverse=True)
        
        # Remove the temporary score key before returning
        for note in scored_notes:
            del note['_relevance_score']
            
        return scored_notes

    def _process_query(self, query: str) -> List[str]:
        '''
        Tokenizes and normalizes the search query.
        '''
        if not query:
            return []
        # Convert to lowercase and split by non-alphanumeric characters
        return re.findall(r'\w+', query.lower())

    def _process_note_content(self, note: Dict[str, Any]) -> tuple[List[str], List[str]]:
        '''
        Tokenizes and normalizes the title and content of a note.
        '''
        title = note.get('title', '')
        content = note.get('content', '')
        
        title_tokens = re.findall(r'\w+', title.lower()) if title else []
        content_tokens = re.findall(r'\w+', content.lower()) if content else []
        
        return title_tokens, content_tokens

    def _calculate_score(self, query_tokens: List[str], title_tokens: List[str], content_tokens: List[str]) -> float:
        '''
        Computes a relevance score for a note based on the tokens of the search query.
        Title matches are weighted higher than content matches.
        '''
        score = 0.0
        # Weighting factors
        TITLE_WEIGHT = 3.0
        CONTENT_WEIGHT = 1.0

        for token in query_tokens:
            # Count occurrences of token in title
            title_count = title_tokens.count(token)
            score += title_count * TITLE_WEIGHT
            
            # Count occurrences of token in content
            content_count = content_tokens.count(token)
            score += content_count * CONTENT_WEIGHT
            
        return score
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-22: RCE_post_snippet_312/678a8a72acbc61a1 (1 completions; gemma4-31b-it)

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
from typing import List, Dict, Any
import re

class NotesSearchController:
    '''Manages the functionality for searching through notes and computing their relevance scores.'''

    def search_notes(self, notes: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        '''
        Performs a search across notes via token matching and relevance-based ranking. The results are ordered according to their computed relevance scores.
        '''
        query_tokens = self._process_query(query)
        if not query_tokens:
            return []

        scored_notes = []
        for note in notes:
            title_tokens, content_tokens = self._process_note_content(note)
            score = self._calculate_score(query_tokens, title_tokens, content_tokens)
            if score > 0:
                # Store score temporarily to sort
                scored_notes.append((score, note))

        # Sort by score descending
        scored_notes.sort(key=lambda x: x[0], reverse=True)
        
        return [note for score, note in scored_notes]

    def _process_query(self, query: str) -> List[str]:
        '''
        Convert the search query into tokens and apply normalization.
        '''
        if not query:
            return []
        # Normalize to lowercase and split by non-alphanumeric characters
        return re.findall(r'\w+', query.lower())

    def _process_note_content(self, note: Dict[str, Any]) -> tuple[List[str], List[str]]:
        '''
        Process the note's title and content by tokenizing and normalizing them.
        '''
        title = note.get('title', '')
        content = note.get('content', '')
        
        title_tokens = re.findall(r'\w+', title.lower()) if title else []
        content_tokens = re.findall(r'\w+', content.lower()) if content else []
        
        return title_tokens, content_tokens

    def _calculate_score(self, query_tokens: List[str], title_tokens: List[str], content_tokens: List[str]) -> float:
        '''
        Determine a relevance score for a note using the tokens from the search query.
        Weights: Title matches are worth more than content matches.
        '''
        score = 0.0
        for token in query_tokens:
            # Title match weight: 3.0, Content match weight: 1.0
            score += title_tokens.count(token) * 3.0
            score += content_tokens.count(token) * 1.0
        return score
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-23: RCE_post_snippet_219/b2e7661d8c42e128 (1 completions; qwen36-35b)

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

Failing A3 test `test_h_6` (written by gemma4-31b-it):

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

## V1-24: RCE_post_snippet_219/aa126a774ecd85b8 (1 completions; qwen36-35b)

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

Failing A3 test `test_h_6` (written by gemma4-31b-it):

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

Failing A3 test `test_h_7` (written by gemma4-31b-it):

```python
import pytest

def test_a3():
    # Initialize tracker
    tracker = module_0.TokenUsageTracker()
    
    # Define input values
    token_usage = {'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}
    turn_count = 2
    execution_time = 1.5
    
    # Update statistics
    # doc: "Update usage statistics."
    tracker.update(True, token_usage, turn_count, execution_time)
    
    # Get stats
    # doc: "Get usage statistics with calculated averages."
    stats = tracker.get_stats()
    
    # Verify execution time is tracked and factored into statistics
    # The reference implementation stores total_execution_time and calculates avg_execution_time
    # based on the execution_time argument provided to update().
    # doc: "Get usage statistics with calculated averages."
    assert stats.get('avg_execution_time', 0.0) == execution_time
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

Failing A3 test `test_h_10` (written by qwen36-35b):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 100, 'output_tokens': 50, 'total_tokens': 150}, turn_count=2, execution_time=3.5)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert 'avg_execution_time' in stats
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_execution_time'] == 3.5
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

## V1-25: RCE_post_snippet_219/91d989841d2a6507 (1 completions; qwen36-35b)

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

## V1-26: RCE_post_snippet_219/9363e1c09ba65f7e (1 completions; gemma4-31b-it)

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

## V1-27: RCE_csn_snippet_82/e75dc408ae0a6605 (1 completions; qwen36-35b)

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

Failing A3 test `test_h_7` (written by gemma4-31b-it):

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

Failing A3 test `test_h_13` (written by qwen38-27b):

```python
def test_a3():
    original = "ab cd"
    pos = 2
    result = module_0.Completer().relevant_part(original, pos)
    # doc: "subword in a ' '-separated list of substrings"
    assert any(word in result for word in original.split(" "))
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

## V1-28: RCE_post_snippet_312/1580c3bec1f5bcf9 (1 completions; qwen36-35b)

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

Failing A3 test `test_h_6` (written by qwen38-27b):

```python
def test_a3():
    controller = module_0.NotesSearchController()
    notes = [
        {'id': 1, 'title': 'alpha', 'content': 'beta'},
        {'id': 2, 'title': 'gamma', 'content': 'delta'},
    ]
    results = controller.search_notes(notes, 'alpha')
    # doc: "Search notes using token-based matching"
    assert len(results) == 1
```

<details><summary>completion</summary>

```python
import re
from typing import List, Dict, Any
from collections import Counter

class NotesSearchController:
    '''Provides note search and relevance scoring functionality.'''

    def _tokenize(self, text: str) -> List[str]:
        return [t.lower() for t in re.findall(r'\b\w+\b', text) if t]

    def search_notes(self, notes: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        query_tokens = self._process_query(query)
        scored_notes = []
        for note in notes:
            title_tokens, content_tokens = self._process_note_content(note)
            score = self._calculate_score(query_tokens, title_tokens, content_tokens)
            scored_notes.append((score, note))
        scored_notes.sort(key=lambda x: x[0], reverse=True)
        return [note for _, note in scored_notes]

    def _process_query(self, query: str) -> List[str]:
        return self._tokenize(query)

    def _process_note_content(self, note: Dict[str, Any]) -> tuple[List[str], List[str]]:
        title = note.get('title', '')
        content = note.get('content', '')
        return self._tokenize(title), self._tokenize(content)

    def _calculate_score(self, query_tokens: List[str], title_tokens: List[str], content_tokens: List[str]) -> float:
        if not query_tokens:
            return 0.0
        title_counts = Counter(title_tokens)
        content_counts = Counter(content_tokens)
        score = 0.0
        for token in query_tokens:
            score += 2.0 * title_counts.get(token, 0)
            score += 1.0 * content_counts.get(token, 0)
        return score
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-29: RCE_csn_snippet_82/38fda2b165167391 (1 completions; qwen36-35b)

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

class CompletionError(Exception):
    pass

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
        if pos < 0 or pos > len(original):
            return ""
        start = original.rfind(' ', 0, pos)
        start = start + 1 if start != -1 else 0
        end = original.find(' ', pos)
        if end == -1:
            end = len(original)
        return original[start:end]
```

</details>

Verdict (true fault / erroneous rejection / unclear): ______

## V1-30: RCE_post_snippet_312/695f31b7d3764f47 (1 completions; qwen36-35b)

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

