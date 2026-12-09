# A3 test validity (decisions 10.6, secondary b)

30 targets drawn with random.Random(20261127) from the targets with >= 1 admitted test in either version. Per test: *valid* (every assertion follows from the docstring) / *over-specified* / *invalid*. Write the verdicts in `items.csv`.

# Tests of A3 v1

## T1-1: RCE_csn_snippet_142 (qwen38-27b)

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
    # doc: "Yaml data available are: 'sources': []"
    assert template["sources"] == []
```

Verdict (valid / over-specified / invalid): ______

## T1-2: RCE_csn_snippet_142 (gemma4-31b-it)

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
    # Setup inputs within the documented domain
    name = 'TestProject'
    output_type = 'bin'
    debugger = 'gdb'
    build_dir = 'out'
    
    result = module_0.ProjectTemplate.get_project_template(
        name=name, 
        output_type=output_type, 
        debugger=debugger, 
        build_dir=build_dir
    )
    
    # doc: "'sources': [],              # source files/folders"
    assert result['sources'] == []
    
    # doc: "'build_dir' : build_dir,    # Build output path"
    assert result['build_dir'] == build_dir
    
    # doc: "'name': name,               # project name"
    assert result['name'] == name
    
    # doc: "'output_type': output_type, # output type, default - exe"
    assert result['output_type'] == output_type
    
    # doc: "'debugger' : debugger,      # Debugger"
    assert result['debugger'] == debugger
```

Verdict (valid / over-specified / invalid): ______

## T1-3: RCE_csn_snippet_142 (qwen36-35b)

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
    project_data = module_0.ProjectTemplate.get_project_template()
    # doc: "'sources': [],              # source files/folders"
    assert project_data['sources'] == []
```

Verdict (valid / over-specified / invalid): ______

## T1-4: RCE_post_snippet_68 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class AgentState:
    '''Represents an Agent's stateful information outside of context provided to a model.
    Provides a key-value store for agent state with JSON serialization validation and persistence support.
    Key features:
    - JSON serialization validation on assignment
    - Get/set/delete operations
    '''

    def __init__(self, initial_state: Optional[Dict[str, Any]]=None):
        '''Initialize AgentState.'''
        pass

    def set(self, key: str, value: Any) -> None:
        '''Set a value in the state.
        Args:
            key: The key to store the value under
            value: The value to store (must be JSON serializable)
        Raises:
            ValueError: If key is invalid, or if value is not JSON serializable
        '''
        pass

    def get(self, key: Optional[str]=None) -> Any:
        '''Get a value or entire state.
        Args:
            key: The key to retrieve (if None, returns entire state object)
        Returns:
            The stored value, entire state dict, or None if not found
        '''
        pass

    def delete(self, key: str) -> None:
        '''Delete a specific key from the state.
        Args:
            key: The key to delete
        '''
        pass

    def _validate_key(self, key: str) -> None:
        '''Validate that a key is valid.
        Args:
            key: The key to validate
        Raises:
            ValueError: If key is invalid
        '''
        pass

    def _validate_json_serializable(self, value: Any) -> None:
        '''Validate that a value is JSON serializable.
        Args:
            value: The value to validate
        Raises:
            ValueError: If value is not JSON serializable
        '''
        pass
```

</details>

```python
def test_a3():
    state = module_0.AgentState()
    raised = False
    try:
        state.set("key", 1j)
    except ValueError:
        raised = True
    # doc: "Raises: ValueError: If key is invalid, or if value is not JSON serializable"
    assert raised
```

Verdict (valid / over-specified / invalid): ______

## T1-5: RCE_post_snippet_153 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class ConditionalTracker:
    '''Utility for tracking conditional contexts in Makefiles.'''

    def __init__(self) -> None:
        '''Initialize the conditional tracker.'''
        pass

    def process_line(self, line: str, line_index: int) -> tuple:
        '''Process a line and return the conditional context the line is IN.
        Args:
            line: The line to process
            line_index: Index of the line (for debugging)
        Returns:
            Tuple representing the conditional context the line is IN
        '''
        pass

    def reset(self) -> None:
        '''Reset the tracker state.'''
        pass
    @staticmethod
    def are_mutually_exclusive(context1: tuple, context2: tuple) -> bool:
        '''Check if two conditional contexts are mutually exclusive.
        Two contexts are mutually exclusive if they differ at any conditional level,
        which means they're in different branches of some conditional block.
        Args:
            context1: First conditional context
            context2: Second conditional context
        Returns:
            True if contexts are mutually exclusive
        '''
        pass
```

</details>

```python
def test_a3():
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level"
    assert module_0.ConditionalTracker.are_mutually_exclusive((0,), (1,)) is True
```

Verdict (valid / over-specified / invalid): ______

## T1-6: RCE_post_snippet_153 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class ConditionalTracker:
    '''Utility for tracking conditional contexts in Makefiles.'''

    def __init__(self) -> None:
        '''Initialize the conditional tracker.'''
        pass

    def process_line(self, line: str, line_index: int) -> tuple:
        '''Process a line and return the conditional context the line is IN.
        Args:
            line: The line to process
            line_index: Index of the line (for debugging)
        Returns:
            Tuple representing the conditional context the line is IN
        '''
        pass

    def reset(self) -> None:
        '''Reset the tracker state.'''
        pass
    @staticmethod
    def are_mutually_exclusive(context1: tuple, context2: tuple) -> bool:
        '''Check if two conditional contexts are mutually exclusive.
        Two contexts are mutually exclusive if they differ at any conditional level,
        which means they're in different branches of some conditional block.
        Args:
            context1: First conditional context
            context2: Second conditional context
        Returns:
            True if contexts are mutually exclusive
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Two contexts are mutually exclusive if they differ at any conditional level
    # We use tuples that differ only at the very last element
    ctx1 = (0,)
    ctx2 = (1,)
    
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level"
    assert module_0.ConditionalTracker.are_mutually_exclusive(ctx1, ctx2) is True
```

Verdict (valid / over-specified / invalid): ______

## T1-7: RCE_post_snippet_153 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class ConditionalTracker:
    '''Utility for tracking conditional contexts in Makefiles.'''

    def __init__(self) -> None:
        '''Initialize the conditional tracker.'''
        pass

    def process_line(self, line: str, line_index: int) -> tuple:
        '''Process a line and return the conditional context the line is IN.
        Args:
            line: The line to process
            line_index: Index of the line (for debugging)
        Returns:
            Tuple representing the conditional context the line is IN
        '''
        pass

    def reset(self) -> None:
        '''Reset the tracker state.'''
        pass
    @staticmethod
    def are_mutually_exclusive(context1: tuple, context2: tuple) -> bool:
        '''Check if two conditional contexts are mutually exclusive.
        Two contexts are mutually exclusive if they differ at any conditional level,
        which means they're in different branches of some conditional block.
        Args:
            context1: First conditional context
            context2: Second conditional context
        Returns:
            True if contexts are mutually exclusive
        '''
        pass
```

</details>

```python
def test_a3():
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level"
    assert module_0.ConditionalTracker.are_mutually_exclusive((1,), (2,)) is True
```

Verdict (valid / over-specified / invalid): ______

## T1-8: RCE_post_snippet_155 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class PatternUtils:
    '''Common pattern matching utilities used across formatting rules.'''
    @staticmethod
    def contains_assignment(line: str) -> bool:
        '''
        Check if line contains an assignment operator.
        Args:
            line: The line to check
        Returns:
            True if line contains assignment operators
        '''
        pass
    @staticmethod
    def apply_assignment_spacing(line: str, use_spaces: bool=True) -> str:
        '''
        Apply consistent spacing around assignment operators.
        Args:
            line: The line to format
            use_spaces: Whether to use spaces around operators
        Returns:
            The formatted line
        '''
        pass
    @staticmethod
    def format_target_colon(line: str, space_before: bool=False, space_after: bool=True) -> Optional[str]:
        '''
        Format colon spacing in target definitions.
        Args:
            line: The line to format
            space_before: Whether to add space before colon
            space_after: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def format_pattern_rule(line: str, space_after_colon: bool=True) -> Optional[str]:
        '''
        Format spacing in pattern rules.
        Args:
            line: The line to format
            space_after_colon: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def is_conditional_directive(line: str) -> bool:
        '''
        Check if line is a conditional directive.
        Args:
            line: The line to check
        Returns:
            True if this is a conditional directive
        '''
        pass
    @staticmethod
    def get_conditional_indent_level(line: str) -> int:
        '''
        Get the appropriate indentation level for conditional directives.
        Args:
            line: The conditional directive line
        Returns:
            Number of spaces for indentation
        '''
        pass
```

</details>

```python
def test_a3():
    formatted = module_0.PatternUtils.format_target_colon("target:dep", space_before=True, space_after=True)
    # doc: "space_before: Whether to add space before colon"
    assert formatted is not None
    # doc: "space_before: Whether to add space before colon"
    assert " :" in formatted
```

Verdict (valid / over-specified / invalid): ______

## T1-9: RCE_post_snippet_155 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class PatternUtils:
    '''Common pattern matching utilities used across formatting rules.'''
    @staticmethod
    def contains_assignment(line: str) -> bool:
        '''
        Check if line contains an assignment operator.
        Args:
            line: The line to check
        Returns:
            True if line contains assignment operators
        '''
        pass
    @staticmethod
    def apply_assignment_spacing(line: str, use_spaces: bool=True) -> str:
        '''
        Apply consistent spacing around assignment operators.
        Args:
            line: The line to format
            use_spaces: Whether to use spaces around operators
        Returns:
            The formatted line
        '''
        pass
    @staticmethod
    def format_target_colon(line: str, space_before: bool=False, space_after: bool=True) -> Optional[str]:
        '''
        Format colon spacing in target definitions.
        Args:
            line: The line to format
            space_before: Whether to add space before colon
            space_after: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def format_pattern_rule(line: str, space_after_colon: bool=True) -> Optional[str]:
        '''
        Format spacing in pattern rules.
        Args:
            line: The line to format
            space_after_colon: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def is_conditional_directive(line: str) -> bool:
        '''
        Check if line is a conditional directive.
        Args:
            line: The line to check
        Returns:
            True if this is a conditional directive
        '''
        pass
    @staticmethod
    def get_conditional_indent_level(line: str) -> int:
        '''
        Get the appropriate indentation level for conditional directives.
        Args:
            line: The conditional directive line
        Returns:
            Number of spaces for indentation
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Testing format_target_colon with space_before=True
    line = "target:deps"
    # We expect a space before the colon since space_before=True
    # Result should be "target : deps" (given space_after=True is default)
    result = module_0.PatternUtils.format_target_colon(line, space_before=True, space_after=True)
    
    # doc: "Returns: Formatted line or None if no changes needed"
    assert result is not None
    # doc: "space_before: Whether to add space before colon"
    assert " :" in result
```

Verdict (valid / over-specified / invalid): ______

## T1-10: RCE_post_snippet_155 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class PatternUtils:
    '''Common pattern matching utilities used across formatting rules.'''
    @staticmethod
    def contains_assignment(line: str) -> bool:
        '''
        Check if line contains an assignment operator.
        Args:
            line: The line to check
        Returns:
            True if line contains assignment operators
        '''
        pass
    @staticmethod
    def apply_assignment_spacing(line: str, use_spaces: bool=True) -> str:
        '''
        Apply consistent spacing around assignment operators.
        Args:
            line: The line to format
            use_spaces: Whether to use spaces around operators
        Returns:
            The formatted line
        '''
        pass
    @staticmethod
    def format_target_colon(line: str, space_before: bool=False, space_after: bool=True) -> Optional[str]:
        '''
        Format colon spacing in target definitions.
        Args:
            line: The line to format
            space_before: Whether to add space before colon
            space_after: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def format_pattern_rule(line: str, space_after_colon: bool=True) -> Optional[str]:
        '''
        Format spacing in pattern rules.
        Args:
            line: The line to format
            space_after_colon: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def is_conditional_directive(line: str) -> bool:
        '''
        Check if line is a conditional directive.
        Args:
            line: The line to check
        Returns:
            True if this is a conditional directive
        '''
        pass
    @staticmethod
    def get_conditional_indent_level(line: str) -> int:
        '''
        Get the appropriate indentation level for conditional directives.
        Args:
            line: The conditional directive line
        Returns:
            Number of spaces for indentation
        '''
        pass
```

</details>

```python
def test_a3():
    # doc: "space_before: Whether to add space before colon"
    result = module_0.PatternUtils.format_target_colon("target:dep", space_before=True, space_after=False)
    # doc: "Returns: Formatted line or None if no changes needed"
    assert result is not None
    # doc: "space_before: Whether to add space before colon"
    assert " :" in result
```

Verdict (valid / over-specified / invalid): ______

## T1-11: RCE_post_snippet_340 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class Fix:
    '''Class representing a fixed state variable in the optimization problem.
    A fixed state variable is one that is constrained to a specific value
    and cannot be optimized.
    Attributes:
        value: The fixed value that the state variable must take.
    '''

    def __init__(self, value):
        '''Initialize a new fixed state variable.
        Args:
            value: The fixed value that the state variable must take.
        '''
        pass

    def __repr__(self):
        '''Get a string representation of this fixed state variable.
        Returns:
            str: A string representation showing the fixed value.
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    val = 10
    f = module_0.Fix(val)
    
    # doc: "Attributes: value: The fixed value that the state variable must take."
    assert f.value == val
    
    # doc: "Returns: str: A string representation showing the fixed value."
    assert str(f) == f"Fix({val})"
```

Verdict (valid / over-specified / invalid): ______

## T1-12: RCE_post_snippet_340 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class Fix:
    '''Class representing a fixed state variable in the optimization problem.
    A fixed state variable is one that is constrained to a specific value
    and cannot be optimized.
    Attributes:
        value: The fixed value that the state variable must take.
    '''

    def __init__(self, value):
        '''Initialize a new fixed state variable.
        Args:
            value: The fixed value that the state variable must take.
        '''
        pass

    def __repr__(self):
        '''Get a string representation of this fixed state variable.
        Returns:
            str: A string representation showing the fixed value.
        '''
        pass
```

</details>

```python
def test_a3():
    obj = module_0.Fix(5)
    # doc: "value: The fixed value that the state variable must take."
    assert obj.value == 5
    # doc: "value: The fixed value that the state variable must take."
    assert type(obj.value) is int
```

Verdict (valid / over-specified / invalid): ______

## T1-13: RCE_post_snippet_340 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class Fix:
    '''Class representing a fixed state variable in the optimization problem.
    A fixed state variable is one that is constrained to a specific value
    and cannot be optimized.
    Attributes:
        value: The fixed value that the state variable must take.
    '''

    def __init__(self, value):
        '''Initialize a new fixed state variable.
        Args:
            value: The fixed value that the state variable must take.
        '''
        pass

    def __repr__(self):
        '''Get a string representation of this fixed state variable.
        Returns:
            str: A string representation showing the fixed value.
        '''
        pass
```

</details>

```python
def test_a3():
    BadFloat = type('BadFloat', (float,), {'__float__': lambda self: 999.0})
    value = BadFloat(1.0)
    fix = module_0.Fix(value)
    # doc: "value: The fixed value that the state variable must take."
    assert fix.value == value
```

Verdict (valid / over-specified / invalid): ______

## T1-14: RCE_csn_snippet_220 (gemma4-31b-it)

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
import pytest

def test_a3():
    # Create a dictionary with rate limit data
    data = {'interval': 60, 'limit': 100, 'remaining': 50, 'reset': 1600000000}
    
    # doc: "Create RateLimitsInfo from a dictionary."
    info = module_0.RateLimitsInfo.from_dict(data)
    
    # doc: "Get rate limit information as text."
    text = str(info)
    # doc: "Get rate limit information as text."
    assert 'Remaining: 50/100' in text
```

Verdict (valid / over-specified / invalid): ______

## T1-15: RCE_csn_snippet_220 (qwen36-35b)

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

## T1-16: RCE_csn_snippet_220 (qwen38-27b)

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
    info = module_0.RateLimitsInfo.from_dict({
        "interval": 1.0,
        "limit": 10,
        "remaining": 1
    })
    text = str(info)
    # doc: "Get rate limit information as text."
    assert isinstance(text, str)
```

Verdict (valid / over-specified / invalid): ______

## T1-17: RCE_csn_snippet_280 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class SystemFieldContext:
    '''Base class for a system field context.
    A system field context is created once you access a field's attribute on
    a class. As the system field may be defined on a super class, this context
    allows us to know from which class the field was accessed.
    Normally you should subclass this class, and implement methods the methods
    on it that requires you to know the record class.
        '''

    def __init__(self, field, record_cls):
        '''Initialise the field context.'''
        pass
    @property
    def field(self):
        '''Access the field to prevent it from being overwritten.'''
        pass
    @property
    def record_cls(self):
        '''Record class to prevent it from being overwritten.'''
        pass
```

</details>

```python
def test_a3():
    field = object()
    record_cls = object()
    ctx = module_0.SystemFieldContext(field, record_cls)

    # doc: "Access the field to prevent it from being overwritten."
    assert ctx.field is field

    # doc: "Record class to prevent it from being overwritten."
    assert ctx.record_cls is record_cls
```

Verdict (valid / over-specified / invalid): ______

## T1-18: RCE_csn_snippet_280 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class SystemFieldContext:
    '''Base class for a system field context.
    A system field context is created once you access a field's attribute on
    a class. As the system field may be defined on a super class, this context
    allows us to know from which class the field was accessed.
    Normally you should subclass this class, and implement methods the methods
    on it that requires you to know the record class.
        '''

    def __init__(self, field, record_cls):
        '''Initialise the field context.'''
        pass
    @property
    def field(self):
        '''Access the field to prevent it from being overwritten.'''
        pass
    @property
    def record_cls(self):
        '''Record class to prevent it from being overwritten.'''
        pass
```

</details>

```python
import pytest

def test_a3():
    field_val = "some_field"
    cls_val = "some_class"
    ctx = module_0.SystemFieldContext(field_val, cls_val)
    
    # doc: "Access the field to prevent it from being overwritten."
    assert ctx.field == field_val
    
    # doc: "Record class to prevent it from being overwritten."
    assert ctx.record_cls == cls_val
```

Verdict (valid / over-specified / invalid): ______

## T1-19: RCE_csn_snippet_280 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class SystemFieldContext:
    '''Base class for a system field context.
    A system field context is created once you access a field's attribute on
    a class. As the system field may be defined on a super class, this context
    allows us to know from which class the field was accessed.
    Normally you should subclass this class, and implement methods the methods
    on it that requires you to know the record class.
        '''

    def __init__(self, field, record_cls):
        '''Initialise the field context.'''
        pass
    @property
    def field(self):
        '''Access the field to prevent it from being overwritten.'''
        pass
    @property
    def record_cls(self):
        '''Record class to prevent it from being overwritten.'''
        pass
```

</details>

```python
def test_a3():
    field = "test_field"
    record_cls = "TestClass"
    ctx = module_0.SystemFieldContext(field, record_cls)
    # doc: "Access the field to prevent it from being overwritten."
    assert ctx.field is field
```

Verdict (valid / over-specified / invalid): ______

## T1-20: RCE_post_snippet_155 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class PatternUtils:
    '''Common pattern matching utilities used across formatting rules.'''
    @staticmethod
    def contains_assignment(line: str) -> bool:
        '''
        Check if line contains an assignment operator.
        Args:
            line: The line to check
        Returns:
            True if line contains assignment operators
        '''
        pass
    @staticmethod
    def apply_assignment_spacing(line: str, use_spaces: bool=True) -> str:
        '''
        Apply consistent spacing around assignment operators.
        Args:
            line: The line to format
            use_spaces: Whether to use spaces around operators
        Returns:
            The formatted line
        '''
        pass
    @staticmethod
    def format_target_colon(line: str, space_before: bool=False, space_after: bool=True) -> Optional[str]:
        '''
        Format colon spacing in target definitions.
        Args:
            line: The line to format
            space_before: Whether to add space before colon
            space_after: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def format_pattern_rule(line: str, space_after_colon: bool=True) -> Optional[str]:
        '''
        Format spacing in pattern rules.
        Args:
            line: The line to format
            space_after_colon: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def is_conditional_directive(line: str) -> bool:
        '''
        Check if line is a conditional directive.
        Args:
            line: The line to check
        Returns:
            True if this is a conditional directive
        '''
        pass
    @staticmethod
    def get_conditional_indent_level(line: str) -> int:
        '''
        Get the appropriate indentation level for conditional directives.
        Args:
            line: The conditional directive line
        Returns:
            Number of spaces for indentation
        '''
        pass
```

</details>

```python
def test_a3():
    line = "foo :bar"
    formatted = module_0.PatternUtils.format_target_colon(
        line,
        space_before=False,
        space_after=True,
    )
    # doc: "Formatted line or None if no changes needed"
    assert formatted is not None
```

Verdict (valid / over-specified / invalid): ______

## T1-21: RCE_post_snippet_155 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class PatternUtils:
    '''Common pattern matching utilities used across formatting rules.'''
    @staticmethod
    def contains_assignment(line: str) -> bool:
        '''
        Check if line contains an assignment operator.
        Args:
            line: The line to check
        Returns:
            True if line contains assignment operators
        '''
        pass
    @staticmethod
    def apply_assignment_spacing(line: str, use_spaces: bool=True) -> str:
        '''
        Apply consistent spacing around assignment operators.
        Args:
            line: The line to format
            use_spaces: Whether to use spaces around operators
        Returns:
            The formatted line
        '''
        pass
    @staticmethod
    def format_target_colon(line: str, space_before: bool=False, space_after: bool=True) -> Optional[str]:
        '''
        Format colon spacing in target definitions.
        Args:
            line: The line to format
            space_before: Whether to add space before colon
            space_after: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def format_pattern_rule(line: str, space_after_colon: bool=True) -> Optional[str]:
        '''
        Format spacing in pattern rules.
        Args:
            line: The line to format
            space_after_colon: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def is_conditional_directive(line: str) -> bool:
        '''
        Check if line is a conditional directive.
        Args:
            line: The line to check
        Returns:
            True if this is a conditional directive
        '''
        pass
    @staticmethod
    def get_conditional_indent_level(line: str) -> int:
        '''
        Get the appropriate indentation level for conditional directives.
        Args:
            line: The conditional directive line
        Returns:
            Number of spaces for indentation
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # To detect the fault `if new_line < line:`, we need a case where 
    # the formatted line is lexicographically GREATER than the original line.
    # Space (ASCII 32) is smaller than most characters.
    # If the original line is "a:b", the formatted line is "a: b".
    # ' ' (32) < 'b' (98), so "a: b" < "a:b". This would pass on the faulty version.
    
    # We need the original line to have a character that is smaller than the space 
    # or we need to add a space before the colon (space_before=True).
    # If original is "a:b", and space_before=True, new_line is "a : b".
    # "a : b" vs "a:b" -> ' ' (32) < ':' (58). So "a : b" < "a:b". Still passes.
    
    # Let's try a case where the original line has a character that is smaller than a space? 
    # No, space is almost the smallest.
    # Let's look at the faulty logic again: `if new_line < line: return new_line`
    # To FAIL the faulty version, we need `new_line > line`.
    # Example: original line = "target: ", space_after = False.
    # result = "target:"
    # "target:" is lexicographically smaller than "target: ".
    # "target:" < "target: " is True. This would be returned by faulty.
    
    # Example: original line = "target:", space_after = True.
    # result = "target: " (if deps_part is empty, reference says deps_part = '').
    # Actually, reference: if not deps_part.strip(): deps_part = ''.
    # So "target:" -> "target:". No change.
    
    # Let's use a case where we REMOVE a space.
    # Original: "target:  deps" (two spaces)
    # Formatted (space_after=True): "target: deps" (one space)
    # "target: deps" vs "target:  deps"
    # Compare at index 8: 'd' (100) vs ' ' (32).
    # 'd' > ' ', so "target: deps" > "target:  deps".
    # The faulty version `if new_line < line` will return None.
    # The reference version `if new_line != line` will return "target: deps".
    
    line = "target:  deps"
    
    # doc: "Format colon spacing in target definitions."
    # doc: "Returns: Formatted line or None if no changes needed"
    result = module_0.PatternUtils.format_target_colon(line, space_before=False, space_after=True)
    
    # doc: "Returns: Formatted line or None if no changes needed"
    assert result == "target: deps"
```

Verdict (valid / over-specified / invalid): ______

## T1-22: RCE_post_snippet_155 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class PatternUtils:
    '''Common pattern matching utilities used across formatting rules.'''
    @staticmethod
    def contains_assignment(line: str) -> bool:
        '''
        Check if line contains an assignment operator.
        Args:
            line: The line to check
        Returns:
            True if line contains assignment operators
        '''
        pass
    @staticmethod
    def apply_assignment_spacing(line: str, use_spaces: bool=True) -> str:
        '''
        Apply consistent spacing around assignment operators.
        Args:
            line: The line to format
            use_spaces: Whether to use spaces around operators
        Returns:
            The formatted line
        '''
        pass
    @staticmethod
    def format_target_colon(line: str, space_before: bool=False, space_after: bool=True) -> Optional[str]:
        '''
        Format colon spacing in target definitions.
        Args:
            line: The line to format
            space_before: Whether to add space before colon
            space_after: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def format_pattern_rule(line: str, space_after_colon: bool=True) -> Optional[str]:
        '''
        Format spacing in pattern rules.
        Args:
            line: The line to format
            space_after_colon: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def is_conditional_directive(line: str) -> bool:
        '''
        Check if line is a conditional directive.
        Args:
            line: The line to check
        Returns:
            True if this is a conditional directive
        '''
        pass
    @staticmethod
    def get_conditional_indent_level(line: str) -> int:
        '''
        Get the appropriate indentation level for conditional directives.
        Args:
            line: The conditional directive line
        Returns:
            Number of spaces for indentation
        '''
        pass
```

</details>

```python
def test_a3():
    result = module_0.PatternUtils.format_target_colon("a:\tbc", space_after=True)
    # doc: "Returns: Formatted line or None if no changes needed"
    assert result == "a: bc"
```

Verdict (valid / over-specified / invalid): ______

## T1-23: RCE_post_snippet_219 (qwen36-35b)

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
    tracker.update(success=True, token_usage={'input_tokens': 100, 'output_tokens': 50, 'total_tokens': 150}, turn_count=2, execution_time=3.5)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert 'avg_execution_time' in stats
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_execution_time'] == 3.5
```

Verdict (valid / over-specified / invalid): ______

## T1-24: RCE_post_snippet_219 (qwen38-27b)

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
    usage = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}

    tracker_one = module_0.TokenUsageTracker()
    tracker_two = module_0.TokenUsageTracker()

    tracker_one.update(True, usage, 1, 1.0)
    tracker_two.update(True, usage, 1, 2.0)

    # doc: "Update usage statistics" / "execution_time: Execution time in seconds"
    assert tracker_one.get_stats() != tracker_two.get_stats()
```

Verdict (valid / over-specified / invalid): ______

## T1-25: RCE_post_snippet_219 (gemma4-31b-it)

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

Verdict (valid / over-specified / invalid): ______

## T1-26: RCE_post_snippet_132 (qwen38-27b)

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
    # doc: "width (`float`, optional): 背景宽度, 与剪映中一致, 取值范围为[0, 1], 默认为0.14"
    assert (
        module_0.Text_background(color="#000000", height=0.1, width=0.2).export_json()
        != module_0.Text_background(color="#000000", height=0.1, width=0.3).export_json()
    )
```

Verdict (valid / over-specified / invalid): ______

## T1-27: RCE_post_snippet_132 (gemma4-31b-it)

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
    # The docstring states width is a parameter that can be set to a value in [0, 1]
    # and height is a parameter that can be set to a value in [0, 1].
    # To distinguish them, we set them to different values.
    bg = module_0.Text_background(color='#FFFFFF', height=0.1, width=0.2)
    
    # The docstring for export_json says it "生成子JSON数据" (generates sub-JSON data).
    # We verify that the exported data respects the specific width and height provided.
    res = bg.export_json()
    
    # doc: "背景高度, 与剪映中一致, 取值范围为[0, 1]"
    assert res.get('background_height') == 0.1
    # doc: "背景宽度, 与剪映中一致, 取值范围为[0, 1]"
    assert res.get('background_width') == 0.2
```

Verdict (valid / over-specified / invalid): ______

## T1-28: RCE_post_snippet_132 (qwen36-35b)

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
    bg = module_0.Text_background(color="#000000", height=0.2, width=0.3)
    # doc: "width (`float`, optional): 背景宽度, 与剪映中一致, 取值范围为[0, 1], 默认为0.14"
    assert bg.width == 0.3
```

Verdict (valid / over-specified / invalid): ______

## T1-29: RCE_post_snippet_153 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class ConditionalTracker:
    '''Utility for tracking conditional contexts in Makefiles.'''

    def __init__(self) -> None:
        '''Initialize the conditional tracker.'''
        pass

    def process_line(self, line: str, line_index: int) -> tuple:
        '''Process a line and return the conditional context the line is IN.
        Args:
            line: The line to process
            line_index: Index of the line (for debugging)
        Returns:
            Tuple representing the conditional context the line is IN
        '''
        pass

    def reset(self) -> None:
        '''Reset the tracker state.'''
        pass
    @staticmethod
    def are_mutually_exclusive(context1: tuple, context2: tuple) -> bool:
        '''Check if two conditional contexts are mutually exclusive.
        Two contexts are mutually exclusive if they differ at any conditional level,
        which means they're in different branches of some conditional block.
        Args:
            context1: First conditional context
            context2: Second conditional context
        Returns:
            True if contexts are mutually exclusive
        '''
        pass
```

</details>

```python
def test_a3():
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level"
    assert module_0.ConditionalTracker.are_mutually_exclusive((), (0,)) is False
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level"
    assert module_0.ConditionalTracker.are_mutually_exclusive((0,), ()) is False
```

Verdict (valid / over-specified / invalid): ______

## T1-30: RCE_post_snippet_153 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class ConditionalTracker:
    '''Utility for tracking conditional contexts in Makefiles.'''

    def __init__(self) -> None:
        '''Initialize the conditional tracker.'''
        pass

    def process_line(self, line: str, line_index: int) -> tuple:
        '''Process a line and return the conditional context the line is IN.
        Args:
            line: The line to process
            line_index: Index of the line (for debugging)
        Returns:
            Tuple representing the conditional context the line is IN
        '''
        pass

    def reset(self) -> None:
        '''Reset the tracker state.'''
        pass
    @staticmethod
    def are_mutually_exclusive(context1: tuple, context2: tuple) -> bool:
        '''Check if two conditional contexts are mutually exclusive.
        Two contexts are mutually exclusive if they differ at any conditional level,
        which means they're in different branches of some conditional block.
        Args:
            context1: First conditional context
            context2: Second conditional context
        Returns:
            True if contexts are mutually exclusive
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    tracker = module_0.ConditionalTracker()
    # "Two contexts are mutually exclusive if they differ at any conditional level"
    # An empty tuple represents no conditional level. 
    # A context with levels differs from an empty one, but the logic 
    # "differ at any conditional level" implies we need a shared level 
    # index where values differ.
    
    ctx1 = ()
    ctx2 = (0,)
    
    # The docstring says "differ at any conditional level". 
    # If one context is empty, they cannot differ "at any conditional level" 
    # because there is no level index i that exists in both to be different, 
    # or rather, the condition for mutual exclusivity (being in different branches 
    # of some conditional block) requires both to be in a block.
    # The faulty implementation returns True when one is empty, but the reference 
    # returns False.
    # According to "Two contexts are mutually exclusive if they differ at any conditional level",
    # an empty context and a non-empty context do not differ at a shared level.
    
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level"
    assert module_0.ConditionalTracker.are_mutually_exclusive(ctx1, ctx2) is False
```

Verdict (valid / over-specified / invalid): ______

## T1-31: RCE_post_snippet_153 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class ConditionalTracker:
    '''Utility for tracking conditional contexts in Makefiles.'''

    def __init__(self) -> None:
        '''Initialize the conditional tracker.'''
        pass

    def process_line(self, line: str, line_index: int) -> tuple:
        '''Process a line and return the conditional context the line is IN.
        Args:
            line: The line to process
            line_index: Index of the line (for debugging)
        Returns:
            Tuple representing the conditional context the line is IN
        '''
        pass

    def reset(self) -> None:
        '''Reset the tracker state.'''
        pass
    @staticmethod
    def are_mutually_exclusive(context1: tuple, context2: tuple) -> bool:
        '''Check if two conditional contexts are mutually exclusive.
        Two contexts are mutually exclusive if they differ at any conditional level,
        which means they're in different branches of some conditional block.
        Args:
            context1: First conditional context
            context2: Second conditional context
        Returns:
            True if contexts are mutually exclusive
        '''
        pass
```

</details>

```python
def test_a3():
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level"
    assert module_0.ConditionalTracker.are_mutually_exclusive((), (1,)) == False
```

Verdict (valid / over-specified / invalid): ______

## T1-32: RCE_csn_snippet_162 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class WebVTTCommentBlock:
    '''Representation of a comment block.'''

    def __init__(self, text: str):
        '''
        Initialize.
        :param text: comment text
        '''
        pass
    @classmethod
    def is_valid(cls, lines: typing.Sequence[str]) -> bool:
        '''
        Validate the lines for a match of a comment block.
        :param lines: the lines to be validated
        :returns: true for a matching comment block
        '''
        pass
    @classmethod
    def from_lines(cls, lines: typing.Iterable[str]) -> 'WebVTTCommentBlock':
        '''
        Create a `WebVTTCommentBlock` from lines of text.
        :param lines: the lines of text
        :returns: `WebVTTCommentBlock` instance
        '''
        pass
    @staticmethod
    def format_lines(lines: str) -> typing.List[str]:
        '''
        Return the lines for a comment block.
        :param lines: comment lines
        :returns: list of lines for a comment block
        '''
        pass
```

</details>

```python
def test_a3():
    lines = module_0.WebVTTCommentBlock.format_lines("single line")

    # doc: "Return the lines for a comment block"
    assert len(lines) == 1

    # doc: "true for a matching comment block"
    assert module_0.WebVTTCommentBlock.is_valid(lines)
```

Verdict (valid / over-specified / invalid): ______

## T1-33: RCE_csn_snippet_162 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class WebVTTCommentBlock:
    '''Representation of a comment block.'''

    def __init__(self, text: str):
        '''
        Initialize.
        :param text: comment text
        '''
        pass
    @classmethod
    def is_valid(cls, lines: typing.Sequence[str]) -> bool:
        '''
        Validate the lines for a match of a comment block.
        :param lines: the lines to be validated
        :returns: true for a matching comment block
        '''
        pass
    @classmethod
    def from_lines(cls, lines: typing.Iterable[str]) -> 'WebVTTCommentBlock':
        '''
        Create a `WebVTTCommentBlock` from lines of text.
        :param lines: the lines of text
        :returns: `WebVTTCommentBlock` instance
        '''
        pass
    @staticmethod
    def format_lines(lines: str) -> typing.List[str]:
        '''
        Return the lines for a comment block.
        :param lines: comment lines
        :returns: list of lines for a comment block
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Testing format_lines to ensure it returns a list of lines for a comment block.
    lines_input = "This is a comment"
    result = module_0.WebVTTCommentBlock.format_lines(lines_input)
    
    # doc: "Return the lines for a comment block."
    assert isinstance(result, list)
    # doc: "Return the lines for a comment block."
    assert result[0].startswith('NOTE')
    # doc: "Return the lines for a comment block."
    assert lines_input in result[0]
```

Verdict (valid / over-specified / invalid): ______

## T1-34: RCE_csn_snippet_162 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class WebVTTCommentBlock:
    '''Representation of a comment block.'''

    def __init__(self, text: str):
        '''
        Initialize.
        :param text: comment text
        '''
        pass
    @classmethod
    def is_valid(cls, lines: typing.Sequence[str]) -> bool:
        '''
        Validate the lines for a match of a comment block.
        :param lines: the lines to be validated
        :returns: true for a matching comment block
        '''
        pass
    @classmethod
    def from_lines(cls, lines: typing.Iterable[str]) -> 'WebVTTCommentBlock':
        '''
        Create a `WebVTTCommentBlock` from lines of text.
        :param lines: the lines of text
        :returns: `WebVTTCommentBlock` instance
        '''
        pass
    @staticmethod
    def format_lines(lines: str) -> typing.List[str]:
        '''
        Return the lines for a comment block.
        :param lines: comment lines
        :returns: list of lines for a comment block
        '''
        pass
```

</details>

```python
def test_a3():
    result = module_0.WebVTTCommentBlock.format_lines("test")
    # doc: "Return the lines for a comment block."
    assert len(result) == 1
```

Verdict (valid / over-specified / invalid): ______

## T1-35: RCE_csn_snippet_280 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class SystemFieldContext:
    '''Base class for a system field context.
    A system field context is created once you access a field's attribute on
    a class. As the system field may be defined on a super class, this context
    allows us to know from which class the field was accessed.
    Normally you should subclass this class, and implement methods the methods
    on it that requires you to know the record class.
        '''

    def __init__(self, field, record_cls):
        '''Initialise the field context.'''
        pass
    @property
    def field(self):
        '''Access the field to prevent it from being overwritten.'''
        pass
    @property
    def record_cls(self):
        '''Record class to prevent it from being overwritten.'''
        pass
```

</details>

```python
import pytest

def test_a3():
    field_val = "my_field"
    record_cls_val = "MyRecordClass"
    ctx = module_0.SystemFieldContext(field_val, record_cls_val)
    
    # doc: "Access the field to prevent it from being overwritten."
    assert ctx.field == field_val
    
    # doc: "Record class to prevent it from being overwritten."
    assert ctx.record_cls == record_cls_val
```

Verdict (valid / over-specified / invalid): ______

## T1-36: RCE_csn_snippet_280 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class SystemFieldContext:
    '''Base class for a system field context.
    A system field context is created once you access a field's attribute on
    a class. As the system field may be defined on a super class, this context
    allows us to know from which class the field was accessed.
    Normally you should subclass this class, and implement methods the methods
    on it that requires you to know the record class.
        '''

    def __init__(self, field, record_cls):
        '''Initialise the field context.'''
        pass
    @property
    def field(self):
        '''Access the field to prevent it from being overwritten.'''
        pass
    @property
    def record_cls(self):
        '''Record class to prevent it from being overwritten.'''
        pass
```

</details>

```python
def test_a3():
    class DummyRecordCls:
        pass

    dummy_field = "some_field"
    ctx = module_0.SystemFieldContext(dummy_field, DummyRecordCls)

    # doc: "Access the field to prevent it from being overwritten."
    assert ctx.field is dummy_field

    # doc: "Record class to prevent it from being overwritten."
    assert ctx.record_cls is DummyRecordCls
```

Verdict (valid / over-specified / invalid): ______

## T1-37: RCE_csn_snippet_280 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class SystemFieldContext:
    '''Base class for a system field context.
    A system field context is created once you access a field's attribute on
    a class. As the system field may be defined on a super class, this context
    allows us to know from which class the field was accessed.
    Normally you should subclass this class, and implement methods the methods
    on it that requires you to know the record class.
        '''

    def __init__(self, field, record_cls):
        '''Initialise the field context.'''
        pass
    @property
    def field(self):
        '''Access the field to prevent it from being overwritten.'''
        pass
    @property
    def record_cls(self):
        '''Record class to prevent it from being overwritten.'''
        pass
```

</details>

```python
def test_a3():
    field = "field_value"
    record_cls = "record_cls_value"
    context = module_0.SystemFieldContext(field, record_cls)
    # doc: "Record class to prevent it from being overwritten."
    assert context.record_cls == record_cls
```

Verdict (valid / over-specified / invalid): ______

## T1-38: RCE_post_snippet_249 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class Message:
    '''消息类'''

    def __init__(self, role: str, content: str):
        '''
        初始化消息
        Args:
            role: 消息角色（"system", "user", "assistant"）
            content: 消息内容
        '''
        pass

    def to_dict(self) -> Dict[str, str]:
        '''转换为字典格式'''
        pass
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'Message':
        '''从字典创建消息'''
        pass
```

</details>

```python
def test_a3():
    msg = module_0.Message('user', 'test content')
    d = msg.to_dict()
    # doc: "转换为字典格式"
    assert d['content'] == 'test content'
```

Verdict (valid / over-specified / invalid): ______

## T1-39: RCE_post_snippet_249 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class Message:
    '''消息类'''

    def __init__(self, role: str, content: str):
        '''
        初始化消息
        Args:
            role: 消息角色（"system", "user", "assistant"）
            content: 消息内容
        '''
        pass

    def to_dict(self) -> Dict[str, str]:
        '''转换为字典格式'''
        pass
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'Message':
        '''从字典创建消息'''
        pass
```

</details>

```python
def test_a3():
    msg = module_0.Message("user", "hello")
    converted = msg.to_dict()
    # doc: "转换为字典格式"
    assert isinstance(converted, dict)
    # doc: "content: 消息内容"
    assert converted["content"] == "hello"
```

Verdict (valid / over-specified / invalid): ______

## T1-40: RCE_post_snippet_249 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class Message:
    '''消息类'''

    def __init__(self, role: str, content: str):
        '''
        初始化消息
        Args:
            role: 消息角色（"system", "user", "assistant"）
            content: 消息内容
        '''
        pass

    def to_dict(self) -> Dict[str, str]:
        '''转换为字典格式'''
        pass
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'Message':
        '''从字典创建消息'''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Setup inputs based on documented domain
    role = "user"
    content = "Hello, world!"
    data = {"role": role, "content": content}
    
    # Test the round-trip conversion between Message and dict
    # doc: "从字典创建消息"
    msg = module_0.Message.from_dict(data)
    
    # doc: "转换为字典格式"
    result_dict = msg.to_dict()
    
    # The docstrings imply that to_dict should represent the message created from the dict
    # and since the constructor specifies 'role' and 'content', the dictionary format must preserve these.
    # doc: "转换为字典格式"
    assert result_dict == data
```

Verdict (valid / over-specified / invalid): ______

## T1-41: RCE_csn_snippet_125 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class FenwickMin:
    '''maintains a tree to allow quick updates and queries
    of a virtual table t
    '''

    def __init__(self, size):
        '''stores a table t and allows updates and queries
        of prefix sums in logarithmic time.
        :param size: length of the table
        '''
        pass

    def prefixMin(self, a):
        '''
        :param int a: index in t, negative a will return infinity
        :returns: min(t[0], ... ,t[a])
        '''
        pass

    def update(self, a, val):
        '''
        :param int a: index in t
        :param val: a value
        :modifies: sets t[a] to the minimum of t[a] and val
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Initialize FenwickMin with size 5
    fm = module_0.FenwickMin(5)
    
    # Update index 0 to value 10
    fm.update(0, 10)
    
    # doc: ":returns: min(t[0], ... ,t[a])"
    assert fm.prefixMin(0) == 10
```

Verdict (valid / over-specified / invalid): ______

## T1-42: RCE_csn_snippet_125 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class FenwickMin:
    '''maintains a tree to allow quick updates and queries
    of a virtual table t
    '''

    def __init__(self, size):
        '''stores a table t and allows updates and queries
        of prefix sums in logarithmic time.
        :param size: length of the table
        '''
        pass

    def prefixMin(self, a):
        '''
        :param int a: index in t, negative a will return infinity
        :returns: min(t[0], ... ,t[a])
        '''
        pass

    def update(self, a, val):
        '''
        :param int a: index in t
        :param val: a value
        :modifies: sets t[a] to the minimum of t[a] and val
        '''
        pass
```

</details>

```python
def test_a3():
    obj = module_0.FenwickMin(1)
    obj.update(0, 5)
    # doc: ":returns: min(t[0], ... ,t[a])"
    assert obj.prefixMin(0) == 5
```

Verdict (valid / over-specified / invalid): ______

## T1-43: RCE_csn_snippet_125 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class FenwickMin:
    '''maintains a tree to allow quick updates and queries
    of a virtual table t
    '''

    def __init__(self, size):
        '''stores a table t and allows updates and queries
        of prefix sums in logarithmic time.
        :param size: length of the table
        '''
        pass

    def prefixMin(self, a):
        '''
        :param int a: index in t, negative a will return infinity
        :returns: min(t[0], ... ,t[a])
        '''
        pass

    def update(self, a, val):
        '''
        :param int a: index in t
        :param val: a value
        :modifies: sets t[a] to the minimum of t[a] and val
        '''
        pass
```

</details>

```python
def test_a3():
    f = module_0.FenwickMin(1)

    # doc: "negative a will return infinity"
    assert f.prefixMin(-1) == float('inf')

    f.update(0, 0)

    # doc: "sets t[a] to the minimum of t[a] and val"
    # doc: ":returns: min(t[0], ... ,t[a])"
    assert f.prefixMin(0) <= 0
```

Verdict (valid / over-specified / invalid): ______

## T1-44: RCE_post_snippet_256 (qwen36-35b)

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
    result = matcher.analyze_prompt("Investigate the incident", "test_tool", {})
    # doc: "Returns: Dictionary with detected patterns, entities, and confidence scores"
    assert result['confidence'] > 0.0
```

Verdict (valid / over-specified / invalid): ______

## T1-45: RCE_post_snippet_256 (qwen38-27b)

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
    result = matcher.analyze_prompt("", "tool", {})
    # doc: "detected patterns"
    assert not result["context_types"]
```

Verdict (valid / over-specified / invalid): ______

## T1-46: RCE_post_snippet_249 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class Message:
    '''消息类'''

    def __init__(self, role: str, content: str):
        '''
        初始化消息
        Args:
            role: 消息角色（"system", "user", "assistant"）
            content: 消息内容
        '''
        pass

    def to_dict(self) -> Dict[str, str]:
        '''转换为字典格式'''
        pass
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'Message':
        '''从字典创建消息'''
        pass
```

</details>

```python
def test_a3():
    data = {'role': 'user', 'content': 'hello'}
    # doc: "从字典创建消息" "转换为字典格式"
    assert module_0.Message.from_dict(data).to_dict() == data
```

Verdict (valid / over-specified / invalid): ______

## T1-47: RCE_post_snippet_249 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class Message:
    '''消息类'''

    def __init__(self, role: str, content: str):
        '''
        初始化消息
        Args:
            role: 消息角色（"system", "user", "assistant"）
            content: 消息内容
        '''
        pass

    def to_dict(self) -> Dict[str, str]:
        '''转换为字典格式'''
        pass
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'Message':
        '''从字典创建消息'''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Initialize a message with valid roles as per docstring
    role = "user"
    content = "Hello world"
    msg = module_0.Message(role, content)
    
    # doc: "转换为字典格式"
    data = msg.to_dict()
    
    # doc: "从字典创建消息"
    msg_from = module_0.Message.from_dict(data)
    
    # doc: "转换为字典格式"
    assert msg_from.to_dict() == data
```

Verdict (valid / over-specified / invalid): ______

## T1-48: RCE_post_snippet_249 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class Message:
    '''消息类'''

    def __init__(self, role: str, content: str):
        '''
        初始化消息
        Args:
            role: 消息角色（"system", "user", "assistant"）
            content: 消息内容
        '''
        pass

    def to_dict(self) -> Dict[str, str]:
        '''转换为字典格式'''
        pass
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'Message':
        '''从字典创建消息'''
        pass
```

</details>

```python
def test_a3():
    data = {'role': 'assistant', 'content': 'test'}
    msg = module_0.Message.from_dict(data)
    # doc: "从字典创建消息"
    assert msg.to_dict() == data
    # doc: "转换为字典格式"
```

Verdict (valid / over-specified / invalid): ______

## T1-49: RCE_csn_snippet_162 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class WebVTTCommentBlock:
    '''Representation of a comment block.'''

    def __init__(self, text: str):
        '''
        Initialize.
        :param text: comment text
        '''
        pass
    @classmethod
    def is_valid(cls, lines: typing.Sequence[str]) -> bool:
        '''
        Validate the lines for a match of a comment block.
        :param lines: the lines to be validated
        :returns: true for a matching comment block
        '''
        pass
    @classmethod
    def from_lines(cls, lines: typing.Iterable[str]) -> 'WebVTTCommentBlock':
        '''
        Create a `WebVTTCommentBlock` from lines of text.
        :param lines: the lines of text
        :returns: `WebVTTCommentBlock` instance
        '''
        pass
    @staticmethod
    def format_lines(lines: str) -> typing.List[str]:
        '''
        Return the lines for a comment block.
        :param lines: comment lines
        :returns: list of lines for a comment block
        '''
        pass
```

</details>

```python
def test_a3():
    comment_lines = "first\nsecond"
    formatted = module_0.WebVTTCommentBlock.format_lines(comment_lines)

    # doc: ":returns: list of lines for a comment block"
    assert isinstance(formatted, list)

    # doc: "list of lines for a comment block"
    assert all(isinstance(line, str) and "\n" not in line for line in formatted)
```

Verdict (valid / over-specified / invalid): ______

## T1-50: RCE_csn_snippet_162 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class WebVTTCommentBlock:
    '''Representation of a comment block.'''

    def __init__(self, text: str):
        '''
        Initialize.
        :param text: comment text
        '''
        pass
    @classmethod
    def is_valid(cls, lines: typing.Sequence[str]) -> bool:
        '''
        Validate the lines for a match of a comment block.
        :param lines: the lines to be validated
        :returns: true for a matching comment block
        '''
        pass
    @classmethod
    def from_lines(cls, lines: typing.Iterable[str]) -> 'WebVTTCommentBlock':
        '''
        Create a `WebVTTCommentBlock` from lines of text.
        :param lines: the lines of text
        :returns: `WebVTTCommentBlock` instance
        '''
        pass
    @staticmethod
    def format_lines(lines: str) -> typing.List[str]:
        '''
        Return the lines for a comment block.
        :param lines: comment lines
        :returns: list of lines for a comment block
        '''
        pass
```

</details>

```python
def test_a3():
    text = "hello\nworld"
    formatted = module_0.WebVTTCommentBlock.format_lines(text)
    # doc: "Return the lines for a comment block."
    assert formatted[0] == 'NOTE'
```

Verdict (valid / over-specified / invalid): ______

## T1-51: RCE_post_snippet_194 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class ConstantDelayRetryPolicy:
    '''Retry at a fixed interval up to a maximum number of attempts.
    Examples:
        ```python
        @step(retry_policy=ConstantDelayRetryPolicy(delay=5, maximum_attempts=10))
        async def flaky(self, ev: StartEvent) -> StopEvent:
            ...
        ```
    '''

    def __init__(self, maximum_attempts: int=3, delay: float=5) -> None:
        '''
        Initialize the policy.
        Args:
            maximum_attempts (int): Maximum consecutive attempts. Defaults to 3.
            delay (float): Seconds to wait between attempts. Defaults to 5.
        '''
        pass

    def next(self, elapsed_time: float, attempts: int, error: Exception) -> float | None:
        '''Return the fixed delay while attempts remain; otherwise `None`.'''
        pass
```

</details>

```python
def test_a3():
    policy = module_0.ConstantDelayRetryPolicy()
    result = policy.next(elapsed_time=0.0, attempts=0, error=ValueError())
    # doc: "Return the fixed delay while attempts remain; otherwise `None`."
    assert result == 5.0
```

Verdict (valid / over-specified / invalid): ______

## T1-52: RCE_post_snippet_194 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class ConstantDelayRetryPolicy:
    '''Retry at a fixed interval up to a maximum number of attempts.
    Examples:
        ```python
        @step(retry_policy=ConstantDelayRetryPolicy(delay=5, maximum_attempts=10))
        async def flaky(self, ev: StartEvent) -> StopEvent:
            ...
        ```
    '''

    def __init__(self, maximum_attempts: int=3, delay: float=5) -> None:
        '''
        Initialize the policy.
        Args:
            maximum_attempts (int): Maximum consecutive attempts. Defaults to 3.
            delay (float): Seconds to wait between attempts. Defaults to 5.
        '''
        pass

    def next(self, elapsed_time: float, attempts: int, error: Exception) -> float | None:
        '''Return the fixed delay while attempts remain; otherwise `None`.'''
        pass
```

</details>

```python
def test_a3():
    policy = module_0.ConstantDelayRetryPolicy(maximum_attempts=3, delay=5.0)
    # doc: "Return the fixed delay while attempts remain"
    assert policy.next(0.0, 1, Exception()) == 5.0
```

Verdict (valid / over-specified / invalid): ______

## T1-53: RCE_post_snippet_194 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class ConstantDelayRetryPolicy:
    '''Retry at a fixed interval up to a maximum number of attempts.
    Examples:
        ```python
        @step(retry_policy=ConstantDelayRetryPolicy(delay=5, maximum_attempts=10))
        async def flaky(self, ev: StartEvent) -> StopEvent:
            ...
        ```
    '''

    def __init__(self, maximum_attempts: int=3, delay: float=5) -> None:
        '''
        Initialize the policy.
        Args:
            maximum_attempts (int): Maximum consecutive attempts. Defaults to 3.
            delay (float): Seconds to wait between attempts. Defaults to 5.
        '''
        pass

    def next(self, elapsed_time: float, attempts: int, error: Exception) -> float | None:
        '''Return the fixed delay while attempts remain; otherwise `None`.'''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Initialize with known values
    policy = module_0.ConstantDelayRetryPolicy(maximum_attempts=3, delay=5.0)
    
    # doc: "Return the fixed delay while attempts remain"
    assert policy.next(elapsed_time=0.0, attempts=1, error=Exception()) == 5.0
    
    # doc: "Return the fixed delay while attempts remain; otherwise `None`."
    assert policy.next(elapsed_time=0.0, attempts=3, error=Exception()) is None
```

Verdict (valid / over-specified / invalid): ______

## T1-54: RCE_csn_snippet_178 (gemma4-31b-it)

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

## T1-55: RCE_csn_snippet_178 (qwen36-35b)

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
def test_a3():
    cell = module_0.TableCell(kind="data", value="test_value", alignment="<")
    # doc: ":param value: Exact content of the cell."
    assert str(cell) == "test_value"
```

Verdict (valid / over-specified / invalid): ______

## T1-56: RCE_csn_snippet_178 (qwen38-27b)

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
def test_a3():
    cell = module_0.TableCell("body", "hello")
    # doc: "Exact content of the cell."
    assert str(cell) == "hello"
```

Verdict (valid / over-specified / invalid): ______

## T1-57: RCE_post_snippet_285 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class Block:
    '''Represents a block in the Gemini response.
    Blocks are discrete chunks of content with different types
    (text, code, HTML, etc.) returned in a Gemini conversation response.
    '''

    def __init__(self, block_type: str, content: str, title: Optional[str]=None):
        '''Initialize a response block.
        Args:
            block_type: The type of the block ('TEXT', 'CODE', 'HTML', etc.)
            content: The content of the block
            title: Optional title for the block (may be present in CODE blocks)
        '''
        pass

    def __repr__(self) -> str:
        '''Return string representation of the block.
        Returns:
            String representation of the block with its type
            and title if present
        '''
        pass
```

</details>

```python
def test_a3():
    block = module_0.Block("CODE", "", "MyTitle")
    rendered = str(block)

    # doc: "String representation of the block with its type"
    assert "CODE" in rendered

    # doc: "and title if present"
    assert "MyTitle" in rendered
```

Verdict (valid / over-specified / invalid): ______

## T1-58: RCE_post_snippet_285 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class Block:
    '''Represents a block in the Gemini response.
    Blocks are discrete chunks of content with different types
    (text, code, HTML, etc.) returned in a Gemini conversation response.
    '''

    def __init__(self, block_type: str, content: str, title: Optional[str]=None):
        '''Initialize a response block.
        Args:
            block_type: The type of the block ('TEXT', 'CODE', 'HTML', etc.)
            content: The content of the block
            title: Optional title for the block (may be present in CODE blocks)
        '''
        pass

    def __repr__(self) -> str:
        '''Return string representation of the block.
        Returns:
            String representation of the block with its type
            and title if present
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # The docstring for __repr__ states it should return a string representation
    # "with its type and title if present". 
    # We test a block where the title is NOT present (None).
    block = module_0.Block(block_type='TEXT', content='Hello', title=None)
    representation = block.__repr__()
    
    # doc: "String representation of the block with its type and title if present"
    assert 'title' not in representation
```

Verdict (valid / over-specified / invalid): ______

## T1-59: RCE_post_snippet_285 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class Block:
    '''Represents a block in the Gemini response.
    Blocks are discrete chunks of content with different types
    (text, code, HTML, etc.) returned in a Gemini conversation response.
    '''

    def __init__(self, block_type: str, content: str, title: Optional[str]=None):
        '''Initialize a response block.
        Args:
            block_type: The type of the block ('TEXT', 'CODE', 'HTML', etc.)
            content: The content of the block
            title: Optional title for the block (may be present in CODE blocks)
        '''
        pass

    def __repr__(self) -> str:
        '''Return string representation of the block.
        Returns:
            String representation of the block with its type
            and title if present
        '''
        pass
```

</details>

```python
def test_a3():
    block = module_0.Block("CODE", "", "TestTitle")
    representation = str(block)
    # doc: "String representation of the block with its type and title if present"
    assert "TestTitle" in representation
```

Verdict (valid / over-specified / invalid): ______

## T1-60: RCE_post_snippet_155 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class PatternUtils:
    '''Common pattern matching utilities used across formatting rules.'''
    @staticmethod
    def contains_assignment(line: str) -> bool:
        '''
        Check if line contains an assignment operator.
        Args:
            line: The line to check
        Returns:
            True if line contains assignment operators
        '''
        pass
    @staticmethod
    def apply_assignment_spacing(line: str, use_spaces: bool=True) -> str:
        '''
        Apply consistent spacing around assignment operators.
        Args:
            line: The line to format
            use_spaces: Whether to use spaces around operators
        Returns:
            The formatted line
        '''
        pass
    @staticmethod
    def format_target_colon(line: str, space_before: bool=False, space_after: bool=True) -> Optional[str]:
        '''
        Format colon spacing in target definitions.
        Args:
            line: The line to format
            space_before: Whether to add space before colon
            space_after: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def format_pattern_rule(line: str, space_after_colon: bool=True) -> Optional[str]:
        '''
        Format spacing in pattern rules.
        Args:
            line: The line to format
            space_after_colon: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def is_conditional_directive(line: str) -> bool:
        '''
        Check if line is a conditional directive.
        Args:
            line: The line to check
        Returns:
            True if this is a conditional directive
        '''
        pass
    @staticmethod
    def get_conditional_indent_level(line: str) -> int:
        '''
        Get the appropriate indentation level for conditional directives.
        Args:
            line: The conditional directive line
        Returns:
            Number of spaces for indentation
        '''
        pass
```

</details>

```python
def test_a3():
    # doc: "Returns: Formatted line or None if no changes needed"
    assert module_0.PatternUtils.format_target_colon("all:", False, True) is None
```

Verdict (valid / over-specified / invalid): ______

## T1-61: RCE_post_snippet_155 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class PatternUtils:
    '''Common pattern matching utilities used across formatting rules.'''
    @staticmethod
    def contains_assignment(line: str) -> bool:
        '''
        Check if line contains an assignment operator.
        Args:
            line: The line to check
        Returns:
            True if line contains assignment operators
        '''
        pass
    @staticmethod
    def apply_assignment_spacing(line: str, use_spaces: bool=True) -> str:
        '''
        Apply consistent spacing around assignment operators.
        Args:
            line: The line to format
            use_spaces: Whether to use spaces around operators
        Returns:
            The formatted line
        '''
        pass
    @staticmethod
    def format_target_colon(line: str, space_before: bool=False, space_after: bool=True) -> Optional[str]:
        '''
        Format colon spacing in target definitions.
        Args:
            line: The line to format
            space_before: Whether to add space before colon
            space_after: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def format_pattern_rule(line: str, space_after_colon: bool=True) -> Optional[str]:
        '''
        Format spacing in pattern rules.
        Args:
            line: The line to format
            space_after_colon: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def is_conditional_directive(line: str) -> bool:
        '''
        Check if line is a conditional directive.
        Args:
            line: The line to check
        Returns:
            True if this is a conditional directive
        '''
        pass
    @staticmethod
    def get_conditional_indent_level(line: str) -> int:
        '''
        Get the appropriate indentation level for conditional directives.
        Args:
            line: The conditional directive line
        Returns:
            Number of spaces for indentation
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Testing format_target_colon behavior regarding spacing.
    line = "target:"
    
    # doc: "Format colon spacing in target definitions."
    # doc: "Returns: Formatted line or None if no changes needed"
    result = module_0.PatternUtils.format_target_colon(line, space_before=False, space_after=True)
    
    # In the reference implementation, "target:" remains unchanged, returning None.
    # The faulty implementation returns "target: ", which adds an trailing space 
    # not present in the original line and not required by the specification 
    # when there are no dependencies.
    # doc: "Returns: Formatted line or None if no changes needed"
    assert result != "target: "
```

Verdict (valid / over-specified / invalid): ______

## T1-62: RCE_post_snippet_256 (qwen36-35b)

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

## T1-63: RCE_post_snippet_256 (qwen38-27b)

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
    result = matcher.analyze_prompt(
        "incident investigation forensic compliance monitoring",
        "search",
        {}
    )

    # doc: "Dictionary with detected patterns, entities, and confidence scores"
    assert isinstance(result, dict)

    # doc: "Analyze prompt to determine context requirements, confidence scores"
    assert any(
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and value > 0
        for value in result.values()
    )
```

Verdict (valid / over-specified / invalid): ______

## T1-64: RCE_post_snippet_165 (qwen36-35b)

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
    history.add_searched_queries(["test_query"])
    result = history.get_searched_queries()
    # doc: "Add search queries to the set of searched queries."
    assert "test_query" in result
```

Verdict (valid / over-specified / invalid): ______

## T1-65: RCE_post_snippet_165 (qwen38-27b)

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

## T1-66: RCE_post_snippet_165 (gemma4-31b-it)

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
import pytest

def test_a3():
    history = module_0.ToolHistory()
    urls = ["https://example.com", "https://test.com"]
    queries = ["python pytest", "tool history"]
    
    history.add_visited_urls(urls)
    history.add_searched_queries(queries)
    
    # doc: "Get list of all visited URLs."
    assert set(history.get_visited_urls()) == set(urls)
    # doc: "Get list of all searched queries."
    assert set(history.get_searched_queries()) == set(queries)
```

Verdict (valid / over-specified / invalid): ______

## T1-67: RCE_post_snippet_132 (qwen38-27b)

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

## T1-68: RCE_post_snippet_132 (gemma4-31b-it)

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
    # Use a value for vertical_offset that distinguishes between (v * 2 - 1) and (v * 2 * 1).
    # For v=0.5, reference result is 0.0, faulty result is 1.0.
    bg = module_0.Text_background(color='#FFFFFF', vertical_offset=0.5)
    result = bg.export_json()
    
    # doc: "vertical_offset (`float`, optional): 背景竖直偏移, 与剪映中一致, 取值范围为[0, 1], 默认为0.5"
    assert result['background_vertical_offset'] == 0.0
```

Verdict (valid / over-specified / invalid): ______

## T1-69: RCE_post_snippet_132 (qwen36-35b)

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
    obj = module_0.Text_background(color="#000000", vertical_offset=0.0)
    data = obj.export_json()
    # doc: "生成子JSON数据, 在Text_segment导出时合并到其中"
    assert isinstance(data, dict)
    # doc: "vertical_offset (`float`, optional): 背景竖直偏移, 与剪映中一致, 取值范围为[0, 1], 默认为0.5"
    assert data['background_vertical_offset'] == -1.0
```

Verdict (valid / over-specified / invalid): ______

## T1-70: RCE_csn_snippet_160 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class SBVCueBlock:
    '''Representation of a cue timing block.'''

    def __init__(self, start: str, end: str, payload: typing.Sequence[str]):
        '''
        Initialize.
        :param start: start time
        :param end: end time
        :param payload: caption text
        '''
        pass
    @classmethod
    def is_valid(cls, lines: typing.Sequence[str]) -> bool:
        '''
        Validate the lines for a match of a cue time block.
        :param lines: the lines to be validated
        :returns: true for a matching cue time block
        '''
        pass
    @classmethod
    def from_lines(cls, lines: typing.Sequence[str]) -> 'SBVCueBlock':
        '''
        Create a `SBVCueBlock` from lines of text.
        :param lines: the lines of text
        :returns: `SBVCueBlock` instance
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Use a standard cue time block format as implied by the reference/context
    lines = ["0:00:01.000,0:00:02.000", "Caption text"]
    
    # The docstring for is_valid says it returns "true for a matching cue time block"
    # A block with a timing line and a payload line is a matching cue time block.
    # The faulty version requires len(lines) > 2, but 2 lines should be sufficient.
    # doc: "returns: true for a matching cue time block"
    assert module_0.SBVCueBlock.is_valid(lines) is True
```

Verdict (valid / over-specified / invalid): ______

## T1-71: RCE_csn_snippet_160 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class SBVCueBlock:
    '''Representation of a cue timing block.'''

    def __init__(self, start: str, end: str, payload: typing.Sequence[str]):
        '''
        Initialize.
        :param start: start time
        :param end: end time
        :param payload: caption text
        '''
        pass
    @classmethod
    def is_valid(cls, lines: typing.Sequence[str]) -> bool:
        '''
        Validate the lines for a match of a cue time block.
        :param lines: the lines to be validated
        :returns: true for a matching cue time block
        '''
        pass
    @classmethod
    def from_lines(cls, lines: typing.Sequence[str]) -> 'SBVCueBlock':
        '''
        Create a `SBVCueBlock` from lines of text.
        :param lines: the lines of text
        :returns: `SBVCueBlock` instance
        '''
        pass
```

</details>

```python
def test_a3():
    lines = ["00:00:01.000,00:00:02.000", "Caption"]
    # doc: "Validate the lines for a match of a cue time block."
    # doc: ":returns: true for a matching cue time block"
    assert module_0.SBVCueBlock.is_valid(lines)
```

Verdict (valid / over-specified / invalid): ______

## T1-72: RCE_csn_snippet_160 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class SBVCueBlock:
    '''Representation of a cue timing block.'''

    def __init__(self, start: str, end: str, payload: typing.Sequence[str]):
        '''
        Initialize.
        :param start: start time
        :param end: end time
        :param payload: caption text
        '''
        pass
    @classmethod
    def is_valid(cls, lines: typing.Sequence[str]) -> bool:
        '''
        Validate the lines for a match of a cue time block.
        :param lines: the lines to be validated
        :returns: true for a matching cue time block
        '''
        pass
    @classmethod
    def from_lines(cls, lines: typing.Sequence[str]) -> 'SBVCueBlock':
        '''
        Create a `SBVCueBlock` from lines of text.
        :param lines: the lines of text
        :returns: `SBVCueBlock` instance
        '''
        pass
```

</details>

```python
def test_a3():
    lines = ["00:00:00.000,00:00:01.000", "caption"]
    # doc: "true for a matching cue time block"
    assert module_0.SBVCueBlock.is_valid(lines) is True
```

Verdict (valid / over-specified / invalid): ______

## T1-73: RCE_post_snippet_194 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class ConstantDelayRetryPolicy:
    '''Retry at a fixed interval up to a maximum number of attempts.
    Examples:
        ```python
        @step(retry_policy=ConstantDelayRetryPolicy(delay=5, maximum_attempts=10))
        async def flaky(self, ev: StartEvent) -> StopEvent:
            ...
        ```
    '''

    def __init__(self, maximum_attempts: int=3, delay: float=5) -> None:
        '''
        Initialize the policy.
        Args:
            maximum_attempts (int): Maximum consecutive attempts. Defaults to 3.
            delay (float): Seconds to wait between attempts. Defaults to 5.
        '''
        pass

    def next(self, elapsed_time: float, attempts: int, error: Exception) -> float | None:
        '''Return the fixed delay while attempts remain; otherwise `None`.'''
        pass
```

</details>

```python
def test_a3():
    policy = module_0.ConstantDelayRetryPolicy(maximum_attempts=3, delay=5.0)

    # doc: "Return the fixed delay while attempts remain"
    assert policy.next(0.0, 1, None) == 5.0

    # doc: "otherwise `None`."
    assert policy.next(0.0, 3, None) is None
```

Verdict (valid / over-specified / invalid): ______

## T1-74: RCE_post_snippet_194 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class ConstantDelayRetryPolicy:
    '''Retry at a fixed interval up to a maximum number of attempts.
    Examples:
        ```python
        @step(retry_policy=ConstantDelayRetryPolicy(delay=5, maximum_attempts=10))
        async def flaky(self, ev: StartEvent) -> StopEvent:
            ...
        ```
    '''

    def __init__(self, maximum_attempts: int=3, delay: float=5) -> None:
        '''
        Initialize the policy.
        Args:
            maximum_attempts (int): Maximum consecutive attempts. Defaults to 3.
            delay (float): Seconds to wait between attempts. Defaults to 5.
        '''
        pass

    def next(self, elapsed_time: float, attempts: int, error: Exception) -> float | None:
        '''Return the fixed delay while attempts remain; otherwise `None`.'''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Initialize with specific values to verify behavior
    policy = module_0.ConstantDelayRetryPolicy(maximum_attempts=3, delay=5.0)
    
    # Case 1: Attempts remain (1 < 3)
    # doc: "Return the fixed delay while attempts remain"
    assert policy.next(elapsed_time=0.0, attempts=1, error=Exception()) == 5.0
    
    # Case 2: Attempts exhausted (3 >= 3)
    # doc: "otherwise `None`"
    assert policy.next(elapsed_time=0.0, attempts=3, error=Exception()) is None
```

Verdict (valid / over-specified / invalid): ______

## T1-75: RCE_post_snippet_194 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class ConstantDelayRetryPolicy:
    '''Retry at a fixed interval up to a maximum number of attempts.
    Examples:
        ```python
        @step(retry_policy=ConstantDelayRetryPolicy(delay=5, maximum_attempts=10))
        async def flaky(self, ev: StartEvent) -> StopEvent:
            ...
        ```
    '''

    def __init__(self, maximum_attempts: int=3, delay: float=5) -> None:
        '''
        Initialize the policy.
        Args:
            maximum_attempts (int): Maximum consecutive attempts. Defaults to 3.
            delay (float): Seconds to wait between attempts. Defaults to 5.
        '''
        pass

    def next(self, elapsed_time: float, attempts: int, error: Exception) -> float | None:
        '''Return the fixed delay while attempts remain; otherwise `None`.'''
        pass
```

</details>

```python
def test_a3():
    policy = module_0.ConstantDelayRetryPolicy(maximum_attempts=3, delay=5.0)
    
    # doc: "Return the fixed delay while attempts remain"
    assert policy.next(0.0, 0, Exception()) == 5.0
    
    # doc: "otherwise `None`"
    assert policy.next(0.0, 3, Exception()) is None
```

Verdict (valid / over-specified / invalid): ______

## T1-76: RCE_post_snippet_312 (qwen36-35b)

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

Verdict (valid / over-specified / invalid): ______

## T1-77: RCE_post_snippet_312 (qwen38-27b)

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

Verdict (valid / over-specified / invalid): ______

## T1-78: RCE_csn_snippet_115 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class Variable:
    '''Helper class for variable definition.
    Using this class is optional, since any hashable object,
    including plain strings and integers, may be used as variables.
    '''

    def __init__(self, name):
        '''Initialization method.
        Args:
            name (string): Generic variable name for problem-specific
                purposes
        '''
        pass

    def __repr__(self):
        '''Represents itself with the name attribute.'''
        pass
```

</details>

```python
def test_a3():
    class NameStr(str):
        def __str__(self):
            return "changed"

    v = module_0.Variable(NameStr("original"))
    # doc: "Represents itself with the name attribute."
    assert str(v) == "original"
```

Verdict (valid / over-specified / invalid): ______

## T1-79: RCE_csn_snippet_125 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class FenwickMin:
    '''maintains a tree to allow quick updates and queries
    of a virtual table t
    '''

    def __init__(self, size):
        '''stores a table t and allows updates and queries
        of prefix sums in logarithmic time.
        :param size: length of the table
        '''
        pass

    def prefixMin(self, a):
        '''
        :param int a: index in t, negative a will return infinity
        :returns: min(t[0], ... ,t[a])
        '''
        pass

    def update(self, a, val):
        '''
        :param int a: index in t
        :param val: a value
        :modifies: sets t[a] to the minimum of t[a] and val
        '''
        pass
```

</details>

```python
def test_a3():
    fenwick = module_0.FenwickMin(1)
    fenwick.update(0, 0)
    result = fenwick.prefixMin(0)
    # doc: "sets t[a] to the minimum of t[a] and val" and "returns min(t[0], ... ,t[a])"
    assert result <= 0
```

Verdict (valid / over-specified / invalid): ______

## T1-80: RCE_csn_snippet_125 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class FenwickMin:
    '''maintains a tree to allow quick updates and queries
    of a virtual table t
    '''

    def __init__(self, size):
        '''stores a table t and allows updates and queries
        of prefix sums in logarithmic time.
        :param size: length of the table
        '''
        pass

    def prefixMin(self, a):
        '''
        :param int a: index in t, negative a will return infinity
        :returns: min(t[0], ... ,t[a])
        '''
        pass

    def update(self, a, val):
        '''
        :param int a: index in t
        :param val: a value
        :modifies: sets t[a] to the minimum of t[a] and val
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # doc: ":param size: length of the table"
    fm = module_0.FenwickMin(1)
    
    # doc: ":modifies: sets t[a] to the minimum of t[a] and val"
    fm.update(0, 5)
    
    # doc: ":returns: min(t[0], ... ,t[a])"
    assert fm.prefixMin(0) == 5
```

Verdict (valid / over-specified / invalid): ______

## T1-81: RCE_csn_snippet_125 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class FenwickMin:
    '''maintains a tree to allow quick updates and queries
    of a virtual table t
    '''

    def __init__(self, size):
        '''stores a table t and allows updates and queries
        of prefix sums in logarithmic time.
        :param size: length of the table
        '''
        pass

    def prefixMin(self, a):
        '''
        :param int a: index in t, negative a will return infinity
        :returns: min(t[0], ... ,t[a])
        '''
        pass

    def update(self, a, val):
        '''
        :param int a: index in t
        :param val: a value
        :modifies: sets t[a] to the minimum of t[a] and val
        '''
        pass
```

</details>

```python
def test_a3():
    obj = module_0.FenwickMin(1)
    obj.update(0, 42)
    # doc: "prefixMin(a): :returns: min(t[0], ... ,t[a])"
    assert obj.prefixMin(0) == 42
```

Verdict (valid / over-specified / invalid): ______

# Tests of A3 v2

## T2-82: RCE_csn_snippet_142 (qwen38-27b)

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
    template = module_0.ProjectTemplate.get_project_template(
        name='Default',
        output_type='exe',
        debugger=None,
        build_dir='build',
    )
    # doc: "'sources': [],              # source files/folders"
    assert template['sources'] == []
```

Verdict (valid / over-specified / invalid): ______

## T2-83: RCE_csn_snippet_142 (gemma4-31b-it)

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
    # Call the public method with default parameters
    template = module_0.ProjectTemplate.get_project_template()
    
    # doc: "'sources': [],              # source files/folders"
    assert template['sources'] == []
```

Verdict (valid / over-specified / invalid): ______

## T2-84: RCE_csn_snippet_142 (qwen36-35b)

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
    # doc: "'sources': [],              # source files/folders"
    assert data['sources'] == []
```

Verdict (valid / over-specified / invalid): ______

## T2-85: RCE_post_snippet_153 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class ConditionalTracker:
    '''Utility for tracking conditional contexts in Makefiles.'''

    def __init__(self) -> None:
        '''Initialize the conditional tracker.'''
        pass

    def process_line(self, line: str, line_index: int) -> tuple:
        '''Process a line and return the conditional context the line is IN.
        Args:
            line: The line to process
            line_index: Index of the line (for debugging)
        Returns:
            Tuple representing the conditional context the line is IN
        '''
        pass

    def reset(self) -> None:
        '''Reset the tracker state.'''
        pass
    @staticmethod
    def are_mutually_exclusive(context1: tuple, context2: tuple) -> bool:
        '''Check if two conditional contexts are mutually exclusive.
        Two contexts are mutually exclusive if they differ at any conditional level,
        which means they're in different branches of some conditional block.
        Args:
            context1: First conditional context
            context2: Second conditional context
        Returns:
            True if contexts are mutually exclusive
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    tracker = module_0.ConditionalTracker()
    
    # The docstring for are_mutually_exclusive states:
    # "Two contexts are mutually exclusive if they differ at any conditional level"
    
    # Case 1: Contexts differ at the first level
    ctx1 = (1,)
    ctx2 = (2,)
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level"
    assert tracker.are_mutually_exclusive(ctx1, ctx2) is True
    
    # Case 2: Contexts are identical (should not be mutually exclusive)
    ctx3 = (1, 1)
    ctx4 = (1, 1)
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level"
    assert tracker.are_mutually_exclusive(ctx3, ctx4) is False
```

Verdict (valid / over-specified / invalid): ______

## T2-86: RCE_post_snippet_153 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class ConditionalTracker:
    '''Utility for tracking conditional contexts in Makefiles.'''

    def __init__(self) -> None:
        '''Initialize the conditional tracker.'''
        pass

    def process_line(self, line: str, line_index: int) -> tuple:
        '''Process a line and return the conditional context the line is IN.
        Args:
            line: The line to process
            line_index: Index of the line (for debugging)
        Returns:
            Tuple representing the conditional context the line is IN
        '''
        pass

    def reset(self) -> None:
        '''Reset the tracker state.'''
        pass
    @staticmethod
    def are_mutually_exclusive(context1: tuple, context2: tuple) -> bool:
        '''Check if two conditional contexts are mutually exclusive.
        Two contexts are mutually exclusive if they differ at any conditional level,
        which means they're in different branches of some conditional block.
        Args:
            context1: First conditional context
            context2: Second conditional context
        Returns:
            True if contexts are mutually exclusive
        '''
        pass
```

</details>

```python
def test_a3():
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level"
    assert module_0.ConditionalTracker.are_mutually_exclusive(('a',), ('b',)) is True
```

Verdict (valid / over-specified / invalid): ______

## T2-87: RCE_post_snippet_153 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class ConditionalTracker:
    '''Utility for tracking conditional contexts in Makefiles.'''

    def __init__(self) -> None:
        '''Initialize the conditional tracker.'''
        pass

    def process_line(self, line: str, line_index: int) -> tuple:
        '''Process a line and return the conditional context the line is IN.
        Args:
            line: The line to process
            line_index: Index of the line (for debugging)
        Returns:
            Tuple representing the conditional context the line is IN
        '''
        pass

    def reset(self) -> None:
        '''Reset the tracker state.'''
        pass
    @staticmethod
    def are_mutually_exclusive(context1: tuple, context2: tuple) -> bool:
        '''Check if two conditional contexts are mutually exclusive.
        Two contexts are mutually exclusive if they differ at any conditional level,
        which means they're in different branches of some conditional block.
        Args:
            context1: First conditional context
            context2: Second conditional context
        Returns:
            True if contexts are mutually exclusive
        '''
        pass
```

</details>

```python
def test_a3():
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level"
    assert module_0.ConditionalTracker.are_mutually_exclusive((True,), (False,)) == True
```

Verdict (valid / over-specified / invalid): ______

## T2-88: RCE_post_snippet_155 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class PatternUtils:
    '''Common pattern matching utilities used across formatting rules.'''
    @staticmethod
    def contains_assignment(line: str) -> bool:
        '''
        Check if line contains an assignment operator.
        Args:
            line: The line to check
        Returns:
            True if line contains assignment operators
        '''
        pass
    @staticmethod
    def apply_assignment_spacing(line: str, use_spaces: bool=True) -> str:
        '''
        Apply consistent spacing around assignment operators.
        Args:
            line: The line to format
            use_spaces: Whether to use spaces around operators
        Returns:
            The formatted line
        '''
        pass
    @staticmethod
    def format_target_colon(line: str, space_before: bool=False, space_after: bool=True) -> Optional[str]:
        '''
        Format colon spacing in target definitions.
        Args:
            line: The line to format
            space_before: Whether to add space before colon
            space_after: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def format_pattern_rule(line: str, space_after_colon: bool=True) -> Optional[str]:
        '''
        Format spacing in pattern rules.
        Args:
            line: The line to format
            space_after_colon: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def is_conditional_directive(line: str) -> bool:
        '''
        Check if line is a conditional directive.
        Args:
            line: The line to check
        Returns:
            True if this is a conditional directive
        '''
        pass
    @staticmethod
    def get_conditional_indent_level(line: str) -> int:
        '''
        Get the appropriate indentation level for conditional directives.
        Args:
            line: The conditional directive line
        Returns:
            Number of spaces for indentation
        '''
        pass
```

</details>

```python
def test_a3():
    result = module_0.PatternUtils.format_target_colon("foo:bar", space_before=True, space_after=True)
    # doc: "Formatted line or None if no changes needed"
    assert result is not None
    # doc: "space_before: Whether to add space before colon"
    assert " :" in result
    # doc: "space_after: Whether to add space after colon"
    assert ": " in result
```

Verdict (valid / over-specified / invalid): ______

## T2-89: RCE_post_snippet_340 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class Fix:
    '''Class representing a fixed state variable in the optimization problem.
    A fixed state variable is one that is constrained to a specific value
    and cannot be optimized.
    Attributes:
        value: The fixed value that the state variable must take.
    '''

    def __init__(self, value):
        '''Initialize a new fixed state variable.
        Args:
            value: The fixed value that the state variable must take.
        '''
        pass

    def __repr__(self):
        '''Get a string representation of this fixed state variable.
        Returns:
            str: A string representation showing the fixed value.
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # The docstring states that the 'value' attribute is "The fixed value that the state variable must take."
    # This implies the value should be preserved as provided.
    val = 10
    fix = module_0.Fix(val)
    # doc: "Attributes: value: The fixed value that the state variable must take."
    assert fix.value == val
    # doc: "Attributes: value: The fixed value that the state variable must take."
    assert type(fix.value) == type(val)
```

Verdict (valid / over-specified / invalid): ______

## T2-90: RCE_post_snippet_340 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class Fix:
    '''Class representing a fixed state variable in the optimization problem.
    A fixed state variable is one that is constrained to a specific value
    and cannot be optimized.
    Attributes:
        value: The fixed value that the state variable must take.
    '''

    def __init__(self, value):
        '''Initialize a new fixed state variable.
        Args:
            value: The fixed value that the state variable must take.
        '''
        pass

    def __repr__(self):
        '''Get a string representation of this fixed state variable.
        Returns:
            str: A string representation showing the fixed value.
        '''
        pass
```

</details>

```python
def test_a3():
    fix = module_0.Fix("1.0")
    # doc: "value: The fixed value that the state variable must take."
    assert fix.value == "1.0"
```

Verdict (valid / over-specified / invalid): ______

## T2-91: RCE_post_snippet_340 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class Fix:
    '''Class representing a fixed state variable in the optimization problem.
    A fixed state variable is one that is constrained to a specific value
    and cannot be optimized.
    Attributes:
        value: The fixed value that the state variable must take.
    '''

    def __init__(self, value):
        '''Initialize a new fixed state variable.
        Args:
            value: The fixed value that the state variable must take.
        '''
        pass

    def __repr__(self):
        '''Get a string representation of this fixed state variable.
        Returns:
            str: A string representation showing the fixed value.
        '''
        pass
```

</details>

```python
def test_a3():
    class OddFloat(float):
        def __float__(self):
            return 2.0

    fixed_value = OddFloat(1.0)
    obj = module_0.Fix(fixed_value)
    # doc: "value: The fixed value that the state variable must take."
    assert obj.value == 1.0
```

Verdict (valid / over-specified / invalid): ______

## T2-92: RCE_csn_snippet_220 (qwen36-35b)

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
    info = module_0.RateLimitsInfo.from_dict({'remaining': '42'})
    # doc: "Create RateLimitsInfo from a dictionary."
    assert info.remaining == 42
```

Verdict (valid / over-specified / invalid): ______

## T2-93: RCE_csn_snippet_280 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class SystemFieldContext:
    '''Base class for a system field context.
    A system field context is created once you access a field's attribute on
    a class. As the system field may be defined on a super class, this context
    allows us to know from which class the field was accessed.
    Normally you should subclass this class, and implement methods the methods
    on it that requires you to know the record class.
        '''

    def __init__(self, field, record_cls):
        '''Initialise the field context.'''
        pass
    @property
    def field(self):
        '''Access the field to prevent it from being overwritten.'''
        pass
    @property
    def record_cls(self):
        '''Record class to prevent it from being overwritten.'''
        pass
```

</details>

```python
def test_a3():
    field = "field"
    record_cls = "record_cls"
    ctx = module_0.SystemFieldContext(field, record_cls)

    # doc: "Access the field"
    assert ctx.field == field

    # doc: "Record class"
    assert ctx.record_cls == record_cls
```

Verdict (valid / over-specified / invalid): ______

## T2-94: RCE_csn_snippet_280 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class SystemFieldContext:
    '''Base class for a system field context.
    A system field context is created once you access a field's attribute on
    a class. As the system field may be defined on a super class, this context
    allows us to know from which class the field was accessed.
    Normally you should subclass this class, and implement methods the methods
    on it that requires you to know the record class.
        '''

    def __init__(self, field, record_cls):
        '''Initialise the field context.'''
        pass
    @property
    def field(self):
        '''Access the field to prevent it from being overwritten.'''
        pass
    @property
    def record_cls(self):
        '''Record class to prevent it from being overwritten.'''
        pass
```

</details>

```python
import pytest

def test_a3():
    field_val = "test_field"
    record_cls_val = "test_cls"
    ctx = module_0.SystemFieldContext(field_val, record_cls_val)
    
    # doc: "Access the field to prevent it from being overwritten."
    assert ctx.field == field_val
    
    # doc: "Record class to prevent it from being overwritten."
    assert ctx.record_cls == record_cls_val
```

Verdict (valid / over-specified / invalid): ______

## T2-95: RCE_csn_snippet_280 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class SystemFieldContext:
    '''Base class for a system field context.
    A system field context is created once you access a field's attribute on
    a class. As the system field may be defined on a super class, this context
    allows us to know from which class the field was accessed.
    Normally you should subclass this class, and implement methods the methods
    on it that requires you to know the record class.
        '''

    def __init__(self, field, record_cls):
        '''Initialise the field context.'''
        pass
    @property
    def field(self):
        '''Access the field to prevent it from being overwritten.'''
        pass
    @property
    def record_cls(self):
        '''Record class to prevent it from being overwritten.'''
        pass
```

</details>

```python
def test_a3():
    field_val = "test_field"
    record_cls_val = "TestClass"
    ctx = module_0.SystemFieldContext(field_val, record_cls_val)
    # doc: "Access the field to prevent it from being overwritten."
    assert ctx.field is field_val
```

Verdict (valid / over-specified / invalid): ______

## T2-96: RCE_post_snippet_155 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class PatternUtils:
    '''Common pattern matching utilities used across formatting rules.'''
    @staticmethod
    def contains_assignment(line: str) -> bool:
        '''
        Check if line contains an assignment operator.
        Args:
            line: The line to check
        Returns:
            True if line contains assignment operators
        '''
        pass
    @staticmethod
    def apply_assignment_spacing(line: str, use_spaces: bool=True) -> str:
        '''
        Apply consistent spacing around assignment operators.
        Args:
            line: The line to format
            use_spaces: Whether to use spaces around operators
        Returns:
            The formatted line
        '''
        pass
    @staticmethod
    def format_target_colon(line: str, space_before: bool=False, space_after: bool=True) -> Optional[str]:
        '''
        Format colon spacing in target definitions.
        Args:
            line: The line to format
            space_before: Whether to add space before colon
            space_after: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def format_pattern_rule(line: str, space_after_colon: bool=True) -> Optional[str]:
        '''
        Format spacing in pattern rules.
        Args:
            line: The line to format
            space_after_colon: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def is_conditional_directive(line: str) -> bool:
        '''
        Check if line is a conditional directive.
        Args:
            line: The line to check
        Returns:
            True if this is a conditional directive
        '''
        pass
    @staticmethod
    def get_conditional_indent_level(line: str) -> int:
        '''
        Get the appropriate indentation level for conditional directives.
        Args:
            line: The conditional directive line
        Returns:
            Number of spaces for indentation
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # The faulty version changes `new_line != line` to `new_line < line`.
    # To detect this, we need a case where `new_line != line` is True 
    # but `new_line < line` is False.
    # This happens if the formatted string is lexicographically greater than the original.
    # Example: "a:b" -> "a: b" (" " (32) is less than "b" (98), so "a: b" < "a:b").
    # We need the opposite: "a: b" -> "a:b" where the result is lexicographically greater.
    # "a: b" (space at index 2) vs "a:b" (b at index 2). 'b' > ' '.
    # So formatting "a: b" to "a:b" (space_after=False) results in a string that is greater.
    
    line = "target: value"
    
    # doc: "Format colon spacing in target definitions."
    # doc: "Returns: Formatted line or None if no changes needed"
    result = module_0.PatternUtils.format_target_colon(line, space_before=False, space_after=False)
    
    # doc: "Returns: Formatted line or None if no changes needed"
    assert result is not None
```

Verdict (valid / over-specified / invalid): ______

## T2-97: RCE_post_snippet_155 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class PatternUtils:
    '''Common pattern matching utilities used across formatting rules.'''
    @staticmethod
    def contains_assignment(line: str) -> bool:
        '''
        Check if line contains an assignment operator.
        Args:
            line: The line to check
        Returns:
            True if line contains assignment operators
        '''
        pass
    @staticmethod
    def apply_assignment_spacing(line: str, use_spaces: bool=True) -> str:
        '''
        Apply consistent spacing around assignment operators.
        Args:
            line: The line to format
            use_spaces: Whether to use spaces around operators
        Returns:
            The formatted line
        '''
        pass
    @staticmethod
    def format_target_colon(line: str, space_before: bool=False, space_after: bool=True) -> Optional[str]:
        '''
        Format colon spacing in target definitions.
        Args:
            line: The line to format
            space_before: Whether to add space before colon
            space_after: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def format_pattern_rule(line: str, space_after_colon: bool=True) -> Optional[str]:
        '''
        Format spacing in pattern rules.
        Args:
            line: The line to format
            space_after_colon: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def is_conditional_directive(line: str) -> bool:
        '''
        Check if line is a conditional directive.
        Args:
            line: The line to check
        Returns:
            True if this is a conditional directive
        '''
        pass
    @staticmethod
    def get_conditional_indent_level(line: str) -> int:
        '''
        Get the appropriate indentation level for conditional directives.
        Args:
            line: The conditional directive line
        Returns:
            Number of spaces for indentation
        '''
        pass
```

</details>

```python
def test_a3():
    line = "target: dep"
    result = module_0.PatternUtils.format_target_colon(line, space_after=False)
    # doc: "Formatted line or None if no changes needed"
    assert result == "target:dep"
```

Verdict (valid / over-specified / invalid): ______

## T2-98: RCE_post_snippet_155 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class PatternUtils:
    '''Common pattern matching utilities used across formatting rules.'''
    @staticmethod
    def contains_assignment(line: str) -> bool:
        '''
        Check if line contains an assignment operator.
        Args:
            line: The line to check
        Returns:
            True if line contains assignment operators
        '''
        pass
    @staticmethod
    def apply_assignment_spacing(line: str, use_spaces: bool=True) -> str:
        '''
        Apply consistent spacing around assignment operators.
        Args:
            line: The line to format
            use_spaces: Whether to use spaces around operators
        Returns:
            The formatted line
        '''
        pass
    @staticmethod
    def format_target_colon(line: str, space_before: bool=False, space_after: bool=True) -> Optional[str]:
        '''
        Format colon spacing in target definitions.
        Args:
            line: The line to format
            space_before: Whether to add space before colon
            space_after: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def format_pattern_rule(line: str, space_after_colon: bool=True) -> Optional[str]:
        '''
        Format spacing in pattern rules.
        Args:
            line: The line to format
            space_after_colon: Whether to add space after colon
        Returns:
            Formatted line or None if no changes needed
        '''
        pass
    @staticmethod
    def is_conditional_directive(line: str) -> bool:
        '''
        Check if line is a conditional directive.
        Args:
            line: The line to check
        Returns:
            True if this is a conditional directive
        '''
        pass
    @staticmethod
    def get_conditional_indent_level(line: str) -> int:
        '''
        Get the appropriate indentation level for conditional directives.
        Args:
            line: The conditional directive line
        Returns:
            Number of spaces for indentation
        '''
        pass
```

</details>

```python
def test_a3():
    # doc: "use_spaces: Whether to use spaces around operators; Apply consistent spacing around assignment operators"
    assert " = " not in module_0.PatternUtils.apply_assignment_spacing("a = b", use_spaces=False)

    # doc: "space_after: Whether to add space after colon; Formatted line or None if no changes needed"
    assert module_0.PatternUtils.format_target_colon("target: foo", space_before=False, space_after=False) is not None

    # doc: "space_after_colon: Whether to add space after colon; Formatted line or None if no changes needed"
    assert module_0.PatternUtils.format_pattern_rule("%.o: %.c", space_after_colon=False) is not None
```

Verdict (valid / over-specified / invalid): ______

## T2-99: RCE_post_snippet_219 (qwen38-27b)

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
    tracker_a = module_0.TokenUsageTracker()
    tracker_b = module_0.TokenUsageTracker()

    usage_a = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    usage_b = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}

    tracker_a.update(True, usage_a, 1, 10.0)
    tracker_b.update(True, usage_b, 1, 20.0)

    stats_a = tracker_a.get_stats()
    stats_b = tracker_b.get_stats()

    # doc: "Update usage statistics"; "execution_time: Execution time in seconds"; "Get usage statistics with calculated averages"
    assert stats_a != stats_b
```

Verdict (valid / over-specified / invalid): ______

## T2-100: RCE_post_snippet_219 (gemma4-31b-it)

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
    
    # First update
    tracker.update(
        success=True, 
        token_usage={"input_tokens": 10, "output_tokens": 5, "total_tokens": 15}, 
        turn_count=1, 
        execution_time=1.0
    )
    
    # Second update
    tracker.update(
        success=True, 
        token_usage={"input_tokens": 10, "output_tokens": 5, "total_tokens": 15}, 
        turn_count=1, 
        execution_time=2.0
    )
    
    stats = tracker.get_stats()
    
    # doc: "Get usage statistics with calculated averages."
    # The faulty version fails to accumulate execution time, meaning the total or average 
    # will be incorrect (e.g., 2.0 instead of 3.0, or 1.0 instead of 1.5).
    # We check that the statistics reflect the aggregation of the provided execution_time values.
    if "total_execution_time" in stats:
        # doc: "Get usage statistics with calculated averages."
        assert stats["total_execution_time"] == 3.0
    elif "avg_execution_time" in stats:
        # doc: "Get usage statistics with calculated averages."
        assert stats["avg_execution_time"] == 1.5
```

Verdict (valid / over-specified / invalid): ______

## T2-101: RCE_post_snippet_219 (qwen36-35b)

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
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=1, execution_time=5.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['total_execution_time'] == 5.0
```

Verdict (valid / over-specified / invalid): ______

## T2-102: RCE_post_snippet_132 (qwen38-27b)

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
    obj_narrow = module_0.Text_background(
        color='#000000',
        style=1,
        alpha=1.0,
        round_radius=0.0,
        height=0.5,
        width=0.1,
        horizontal_offset=0.5,
        vertical_offset=0.5,
    )
    obj_wide = module_0.Text_background(
        color='#000000',
        style=1,
        alpha=1.0,
        round_radius=0.0,
        height=0.5,
        width=0.9,
        horizontal_offset=0.5,
        vertical_offset=0.5,
    )

    json_narrow = obj_narrow.export_json()
    json_wide = obj_wide.export_json()

    # doc: "width (`float`, optional): 背景宽度, 与剪映中一致, 取值范围为[0, 1], 默认为0.14"; "生成子JSON数据, 在Text_segment导出时合并到其中"
    assert json_narrow != json_wide
```

Verdict (valid / over-specified / invalid): ______

## T2-103: RCE_post_snippet_132 (gemma4-31b-it)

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

## T2-104: RCE_post_snippet_132 (qwen36-35b)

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
    obj = module_0.Text_background(color="#000000", width=0.8, height=0.2)
    # doc: "width (`float`, optional): 背景宽度, 与剪映中一致, 取值范围为[0, 1], 默认为0.14"
    assert obj.width == 0.8
    # doc: "height (`float`, optional): 背景高度, 与剪映中一致, 取值范围为[0, 1], 默认为0.14"
    assert obj.height == 0.2
```

Verdict (valid / over-specified / invalid): ______

## T2-105: RCE_post_snippet_153 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class ConditionalTracker:
    '''Utility for tracking conditional contexts in Makefiles.'''

    def __init__(self) -> None:
        '''Initialize the conditional tracker.'''
        pass

    def process_line(self, line: str, line_index: int) -> tuple:
        '''Process a line and return the conditional context the line is IN.
        Args:
            line: The line to process
            line_index: Index of the line (for debugging)
        Returns:
            Tuple representing the conditional context the line is IN
        '''
        pass

    def reset(self) -> None:
        '''Reset the tracker state.'''
        pass
    @staticmethod
    def are_mutually_exclusive(context1: tuple, context2: tuple) -> bool:
        '''Check if two conditional contexts are mutually exclusive.
        Two contexts are mutually exclusive if they differ at any conditional level,
        which means they're in different branches of some conditional block.
        Args:
            context1: First conditional context
            context2: Second conditional context
        Returns:
            True if contexts are mutually exclusive
        '''
        pass
```

</details>

```python
def test_a3():
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level, which means they're in different branches of some conditional block"
    assert not module_0.ConditionalTracker.are_mutually_exclusive((), (0,))
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level, which means they're in different branches of some conditional block"
    assert not module_0.ConditionalTracker.are_mutually_exclusive((0,), ())
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level, which means they're in different branches of some conditional block"
    assert not module_0.ConditionalTracker.are_mutually_exclusive((0,), (0, 1))
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level, which means they're in different branches of some conditional block"
    assert not module_0.ConditionalTracker.are_mutually_exclusive((0, 1), (0,))
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level, which means they're in different branches of some conditional block"
    assert not module_0.ConditionalTracker.are_mutually_exclusive((0, 1), (0, 1))
    # doc: "Two contexts are mutually exclusive if they differ at any conditional level, which means they're in different branches of some conditional block"
    assert module_0.ConditionalTracker.are_mutually_exclusive((0, 1), (0, 2))
```

Verdict (valid / over-specified / invalid): ______

## T2-106: RCE_csn_snippet_162 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class WebVTTCommentBlock:
    '''Representation of a comment block.'''

    def __init__(self, text: str):
        '''
        Initialize.
        :param text: comment text
        '''
        pass
    @classmethod
    def is_valid(cls, lines: typing.Sequence[str]) -> bool:
        '''
        Validate the lines for a match of a comment block.
        :param lines: the lines to be validated
        :returns: true for a matching comment block
        '''
        pass
    @classmethod
    def from_lines(cls, lines: typing.Iterable[str]) -> 'WebVTTCommentBlock':
        '''
        Create a `WebVTTCommentBlock` from lines of text.
        :param lines: the lines of text
        :returns: `WebVTTCommentBlock` instance
        '''
        pass
    @staticmethod
    def format_lines(lines: str) -> typing.List[str]:
        '''
        Return the lines for a comment block.
        :param lines: comment lines
        :returns: list of lines for a comment block
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # The docstring states format_lines should "Return the lines for a comment block."
    # In WebVTT, a comment block must start with "NOTE ".
    # The faulty version removes the logic that prepends "NOTE " to a single line.
    input_text = "Sample comment"
    result = module_0.WebVTTCommentBlock.format_lines(input_text)
    
    # doc: "Return the lines for a comment block."
    assert any("NOTE " in line for line in result), "The formatted lines must represent a comment block (starting with NOTE)"
```

Verdict (valid / over-specified / invalid): ______

## T2-107: RCE_csn_snippet_162 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class WebVTTCommentBlock:
    '''Representation of a comment block.'''

    def __init__(self, text: str):
        '''
        Initialize.
        :param text: comment text
        '''
        pass
    @classmethod
    def is_valid(cls, lines: typing.Sequence[str]) -> bool:
        '''
        Validate the lines for a match of a comment block.
        :param lines: the lines to be validated
        :returns: true for a matching comment block
        '''
        pass
    @classmethod
    def from_lines(cls, lines: typing.Iterable[str]) -> 'WebVTTCommentBlock':
        '''
        Create a `WebVTTCommentBlock` from lines of text.
        :param lines: the lines of text
        :returns: `WebVTTCommentBlock` instance
        '''
        pass
    @staticmethod
    def format_lines(lines: str) -> typing.List[str]:
        '''
        Return the lines for a comment block.
        :param lines: comment lines
        :returns: list of lines for a comment block
        '''
        pass
```

</details>

```python
def test_a3():
    result = module_0.WebVTTCommentBlock.format_lines("sample comment")
    # doc: "Return the lines for a comment block."
    assert result == ['NOTE sample comment']
```

Verdict (valid / over-specified / invalid): ______

## T2-108: RCE_csn_snippet_162 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class WebVTTCommentBlock:
    '''Representation of a comment block.'''

    def __init__(self, text: str):
        '''
        Initialize.
        :param text: comment text
        '''
        pass
    @classmethod
    def is_valid(cls, lines: typing.Sequence[str]) -> bool:
        '''
        Validate the lines for a match of a comment block.
        :param lines: the lines to be validated
        :returns: true for a matching comment block
        '''
        pass
    @classmethod
    def from_lines(cls, lines: typing.Iterable[str]) -> 'WebVTTCommentBlock':
        '''
        Create a `WebVTTCommentBlock` from lines of text.
        :param lines: the lines of text
        :returns: `WebVTTCommentBlock` instance
        '''
        pass
    @staticmethod
    def format_lines(lines: str) -> typing.List[str]:
        '''
        Return the lines for a comment block.
        :param lines: comment lines
        :returns: list of lines for a comment block
        '''
        pass
```

</details>

```python
def test_a3():
    formatted = module_0.WebVTTCommentBlock.format_lines("one")
    # doc: "true for a matching comment block"
    assert module_0.WebVTTCommentBlock.is_valid(formatted)
    # doc: "Return the lines for a comment block"
    assert len(formatted) == 1
```

Verdict (valid / over-specified / invalid): ______

## T2-109: RCE_csn_snippet_280 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class SystemFieldContext:
    '''Base class for a system field context.
    A system field context is created once you access a field's attribute on
    a class. As the system field may be defined on a super class, this context
    allows us to know from which class the field was accessed.
    Normally you should subclass this class, and implement methods the methods
    on it that requires you to know the record class.
        '''

    def __init__(self, field, record_cls):
        '''Initialise the field context.'''
        pass
    @property
    def field(self):
        '''Access the field to prevent it from being overwritten.'''
        pass
    @property
    def record_cls(self):
        '''Record class to prevent it from being overwritten.'''
        pass
```

</details>

```python
import pytest

def test_a3():
    field = "some_field"
    record_cls = "some_class"
    ctx = module_0.SystemFieldContext(field, record_cls)
    # doc: "Record class to prevent it from being overwritten."
    assert ctx.record_cls == record_cls
```

Verdict (valid / over-specified / invalid): ______

## T2-110: RCE_csn_snippet_280 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class SystemFieldContext:
    '''Base class for a system field context.
    A system field context is created once you access a field's attribute on
    a class. As the system field may be defined on a super class, this context
    allows us to know from which class the field was accessed.
    Normally you should subclass this class, and implement methods the methods
    on it that requires you to know the record class.
        '''

    def __init__(self, field, record_cls):
        '''Initialise the field context.'''
        pass
    @property
    def field(self):
        '''Access the field to prevent it from being overwritten.'''
        pass
    @property
    def record_cls(self):
        '''Record class to prevent it from being overwritten.'''
        pass
```

</details>

```python
def test_a3():
    class DummyRecord:
        pass
    ctx = module_0.SystemFieldContext(None, DummyRecord)
    # doc: "Record class to prevent it from being overwritten."
    assert ctx.record_cls is DummyRecord
```

Verdict (valid / over-specified / invalid): ______

## T2-111: RCE_csn_snippet_280 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class SystemFieldContext:
    '''Base class for a system field context.
    A system field context is created once you access a field's attribute on
    a class. As the system field may be defined on a super class, this context
    allows us to know from which class the field was accessed.
    Normally you should subclass this class, and implement methods the methods
    on it that requires you to know the record class.
        '''

    def __init__(self, field, record_cls):
        '''Initialise the field context.'''
        pass
    @property
    def field(self):
        '''Access the field to prevent it from being overwritten.'''
        pass
    @property
    def record_cls(self):
        '''Record class to prevent it from being overwritten.'''
        pass
```

</details>

```python
def test_a3():
    field = object()
    record_cls = object()
    context = module_0.SystemFieldContext(field, record_cls)
    # doc: "Record class to prevent it from being overwritten."
    assert context.record_cls == record_cls
```

Verdict (valid / over-specified / invalid): ______

## T2-112: RCE_post_snippet_249 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class Message:
    '''消息类'''

    def __init__(self, role: str, content: str):
        '''
        初始化消息
        Args:
            role: 消息角色（"system", "user", "assistant"）
            content: 消息内容
        '''
        pass

    def to_dict(self) -> Dict[str, str]:
        '''转换为字典格式'''
        pass
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'Message':
        '''从字典创建消息'''
        pass
```

</details>

```python
def test_a3():
    msg = module_0.Message("user", "hello")
    data = msg.to_dict()
    # doc: "转换为字典格式"
    assert isinstance(data, dict)
    # doc: "role: 消息角色（"system", "user", "assistant"）"
    assert data["role"] == "user"
    # doc: "content: 消息内容"
    assert data["content"] == "hello"
```

Verdict (valid / over-specified / invalid): ______

## T2-113: RCE_post_snippet_249 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class Message:
    '''消息类'''

    def __init__(self, role: str, content: str):
        '''
        初始化消息
        Args:
            role: 消息角色（"system", "user", "assistant"）
            content: 消息内容
        '''
        pass

    def to_dict(self) -> Dict[str, str]:
        '''转换为字典格式'''
        pass
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'Message':
        '''从字典创建消息'''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Setup based on constructor docstring: 'role: 消息角色（"system", "user", "assistant"）', 'content: 消息内容'
    role = "user"
    content = "Hello world"
    msg = module_0.Message(role=role, content=content)
    
    result = msg.to_dict()
    
    # doc: "转换为字典格式"
    assert result['role'] == role
    # doc: "转换为字典格式"
    assert result['content'] == content
```

Verdict (valid / over-specified / invalid): ______

## T2-114: RCE_post_snippet_249 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class Message:
    '''消息类'''

    def __init__(self, role: str, content: str):
        '''
        初始化消息
        Args:
            role: 消息角色（"system", "user", "assistant"）
            content: 消息内容
        '''
        pass

    def to_dict(self) -> Dict[str, str]:
        '''转换为字典格式'''
        pass
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'Message':
        '''从字典创建消息'''
        pass
```

</details>

```python
def test_a3():
    msg = module_0.Message("user", "test content")
    d = msg.to_dict()
    # doc: "转换为字典格式"
    assert d['content'] == "test content"
```

Verdict (valid / over-specified / invalid): ______

## T2-115: RCE_csn_snippet_125 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class FenwickMin:
    '''maintains a tree to allow quick updates and queries
    of a virtual table t
    '''

    def __init__(self, size):
        '''stores a table t and allows updates and queries
        of prefix sums in logarithmic time.
        :param size: length of the table
        '''
        pass

    def prefixMin(self, a):
        '''
        :param int a: index in t, negative a will return infinity
        :returns: min(t[0], ... ,t[a])
        '''
        pass

    def update(self, a, val):
        '''
        :param int a: index in t
        :param val: a value
        :modifies: sets t[a] to the minimum of t[a] and val
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    fm = module_0.FenwickMin(10)
    fm.update(0, 5)
    fm.update(1, 2)
    
    # doc: ":returns: min(t[0], ... ,t[a])"
    assert fm.prefixMin(1) == 2
```

Verdict (valid / over-specified / invalid): ______

## T2-116: RCE_csn_snippet_125 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class FenwickMin:
    '''maintains a tree to allow quick updates and queries
    of a virtual table t
    '''

    def __init__(self, size):
        '''stores a table t and allows updates and queries
        of prefix sums in logarithmic time.
        :param size: length of the table
        '''
        pass

    def prefixMin(self, a):
        '''
        :param int a: index in t, negative a will return infinity
        :returns: min(t[0], ... ,t[a])
        '''
        pass

    def update(self, a, val):
        '''
        :param int a: index in t
        :param val: a value
        :modifies: sets t[a] to the minimum of t[a] and val
        '''
        pass
```

</details>

```python
import math

def test_a3():
    obj = module_0.FenwickMin(2)

    before0 = obj.prefixMin(0)
    before1 = obj.prefixMin(1)

    base = min(before0, before1)
    if base == math.inf or base == -math.inf:
        val = -1
    else:
        val = int(base) - 1

    obj.update(1, val)

    # doc: "sets t[a] to the minimum of t[a] and val" and "returns min(t[0], ... ,t[a])"
    assert obj.prefixMin(1) <= val

    # doc: "sets t[a] to the minimum of t[a] and val" and "returns min(t[0], ... ,t[a])"
    assert obj.prefixMin(0) == before0
```

Verdict (valid / over-specified / invalid): ______

## T2-117: RCE_post_snippet_256 (qwen38-27b)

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
    result = matcher.analyze_prompt("", "", {})

    # doc: "Dictionary"
    assert isinstance(result, dict)

    def is_non_empty_collection(value):
        if isinstance(value, (list, tuple, dict)):
            return len(value) != 0
        return False

    # doc: "detected patterns, entities, and confidence scores"
    assert all(not is_non_empty_collection(value) for value in result.values())
```

Verdict (valid / over-specified / invalid): ______

## T2-118: RCE_post_snippet_249 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class Message:
    '''消息类'''

    def __init__(self, role: str, content: str):
        '''
        初始化消息
        Args:
            role: 消息角色（"system", "user", "assistant"）
            content: 消息内容
        '''
        pass

    def to_dict(self) -> Dict[str, str]:
        '''转换为字典格式'''
        pass
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'Message':
        '''从字典创建消息'''
        pass
```

</details>

```python
def test_a3():
    data = module_0.Message("system", "user").to_dict()
    # doc: "从字典创建消息" and "转换为字典格式"
    assert module_0.Message.from_dict(data).to_dict() == data
```

Verdict (valid / over-specified / invalid): ______

## T2-119: RCE_post_snippet_249 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class Message:
    '''消息类'''

    def __init__(self, role: str, content: str):
        '''
        初始化消息
        Args:
            role: 消息角色（"system", "user", "assistant"）
            content: 消息内容
        '''
        pass

    def to_dict(self) -> Dict[str, str]:
        '''转换为字典格式'''
        pass
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'Message':
        '''从字典创建消息'''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Setup data based on docstring "角色（"system", "user", "assistant"）"
    data = {"role": "system", "content": "hello"}
    
    # doc: "从字典创建消息"
    msg = module_0.Message.from_dict(data)
    
    # doc: "转换为字典格式"
    result = msg.to_dict()
    
    # doc: "转换为字典格式"
    assert result == data
```

Verdict (valid / over-specified / invalid): ______

## T2-120: RCE_post_snippet_194 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class ConstantDelayRetryPolicy:
    '''Retry at a fixed interval up to a maximum number of attempts.
    Examples:
        ```python
        @step(retry_policy=ConstantDelayRetryPolicy(delay=5, maximum_attempts=10))
        async def flaky(self, ev: StartEvent) -> StopEvent:
            ...
        ```
    '''

    def __init__(self, maximum_attempts: int=3, delay: float=5) -> None:
        '''
        Initialize the policy.
        Args:
            maximum_attempts (int): Maximum consecutive attempts. Defaults to 3.
            delay (float): Seconds to wait between attempts. Defaults to 5.
        '''
        pass

    def next(self, elapsed_time: float, attempts: int, error: Exception) -> float | None:
        '''Return the fixed delay while attempts remain; otherwise `None`.'''
        pass
```

</details>

```python
def test_a3():
    policy = module_0.ConstantDelayRetryPolicy(maximum_attempts=3, delay=5.0)
    
    # doc: "Return the fixed delay while attempts remain"
    assert policy.next(0.0, 0, Exception()) == 5.0
    
    # doc: "otherwise `None`"
    assert policy.next(0.0, 3, Exception()) is None
```

Verdict (valid / over-specified / invalid): ______

## T2-121: RCE_post_snippet_194 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class ConstantDelayRetryPolicy:
    '''Retry at a fixed interval up to a maximum number of attempts.
    Examples:
        ```python
        @step(retry_policy=ConstantDelayRetryPolicy(delay=5, maximum_attempts=10))
        async def flaky(self, ev: StartEvent) -> StopEvent:
            ...
        ```
    '''

    def __init__(self, maximum_attempts: int=3, delay: float=5) -> None:
        '''
        Initialize the policy.
        Args:
            maximum_attempts (int): Maximum consecutive attempts. Defaults to 3.
            delay (float): Seconds to wait between attempts. Defaults to 5.
        '''
        pass

    def next(self, elapsed_time: float, attempts: int, error: Exception) -> float | None:
        '''Return the fixed delay while attempts remain; otherwise `None`.'''
        pass
```

</details>

```python
def test_a3():
    policy = module_0.ConstantDelayRetryPolicy(maximum_attempts=3, delay=2.0)

    # doc: "Return the fixed delay while attempts remain; otherwise `None`."
    assert policy.next(0.0, 1, ValueError()) == 2.0
```

Verdict (valid / over-specified / invalid): ______

## T2-122: RCE_post_snippet_194 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class ConstantDelayRetryPolicy:
    '''Retry at a fixed interval up to a maximum number of attempts.
    Examples:
        ```python
        @step(retry_policy=ConstantDelayRetryPolicy(delay=5, maximum_attempts=10))
        async def flaky(self, ev: StartEvent) -> StopEvent:
            ...
        ```
    '''

    def __init__(self, maximum_attempts: int=3, delay: float=5) -> None:
        '''
        Initialize the policy.
        Args:
            maximum_attempts (int): Maximum consecutive attempts. Defaults to 3.
            delay (float): Seconds to wait between attempts. Defaults to 5.
        '''
        pass

    def next(self, elapsed_time: float, attempts: int, error: Exception) -> float | None:
        '''Return the fixed delay while attempts remain; otherwise `None`.'''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Setup a policy with a specific delay and max attempts
    delay = 2.0
    max_attempts = 3
    policy = module_0.ConstantDelayRetryPolicy(maximum_attempts=max_attempts, delay=delay)
    
    # Case 1: attempts are below maximum_attempts. Should return fixed delay.
    # doc: "Return the fixed delay while attempts remain"
    assert policy.next(elapsed_time=0.0, attempts=1, error=Exception()) == delay
    
    # Case 2: attempts have reached or exceeded maximum_attempts. Should return None.
    # doc: "otherwise `None`"
    assert policy.next(elapsed_time=0.0, attempts=max_attempts, error=Exception()) is None
```

Verdict (valid / over-specified / invalid): ______

## T2-123: RCE_csn_snippet_178 (gemma4-31b-it)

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
    # The docstring specifies: ":param value: Exact content of the cell."
    cell = module_0.TableCell(kind="header", value="test_value", alignment="<")
    
    # doc: "Prepare a string representation of the instance."
    assert "test_value" in str(cell)
```

Verdict (valid / over-specified / invalid): ______

## T2-124: RCE_csn_snippet_178 (qwen36-35b)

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
def test_a3():
    cell = module_0.TableCell("kind", None)
    # doc: "Exact content of the cell."
    assert str(cell) == ""
```

Verdict (valid / over-specified / invalid): ______

## T2-125: RCE_csn_snippet_178 (qwen38-27b)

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
def test_a3():
    content = "exact-content"
    cell = module_0.TableCell("body", content)
    # doc: "value: Exact content of the cell." "Prepare a string representation of the instance."
    assert content in str(cell)
```

Verdict (valid / over-specified / invalid): ______

## T2-126: RCE_post_snippet_285 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class Block:
    '''Represents a block in the Gemini response.
    Blocks are discrete chunks of content with different types
    (text, code, HTML, etc.) returned in a Gemini conversation response.
    '''

    def __init__(self, block_type: str, content: str, title: Optional[str]=None):
        '''Initialize a response block.
        Args:
            block_type: The type of the block ('TEXT', 'CODE', 'HTML', etc.)
            content: The content of the block
            title: Optional title for the block (may be present in CODE blocks)
        '''
        pass

    def __repr__(self) -> str:
        '''Return string representation of the block.
        Returns:
            String representation of the block with its type
            and title if present
        '''
        pass
```

</details>

```python
def test_a3():
    block = module_0.Block("TEXT", "", "TITLE_A")
    rendered = str(block)

    # doc: "with its type"
    assert "TEXT" in rendered

    # doc: "title if present"
    assert "TITLE_A" in rendered
```

Verdict (valid / over-specified / invalid): ______

## T2-127: RCE_post_snippet_285 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class Block:
    '''Represents a block in the Gemini response.
    Blocks are discrete chunks of content with different types
    (text, code, HTML, etc.) returned in a Gemini conversation response.
    '''

    def __init__(self, block_type: str, content: str, title: Optional[str]=None):
        '''Initialize a response block.
        Args:
            block_type: The type of the block ('TEXT', 'CODE', 'HTML', etc.)
            content: The content of the block
            title: Optional title for the block (may be present in CODE blocks)
        '''
        pass

    def __repr__(self) -> str:
        '''Return string representation of the block.
        Returns:
            String representation of the block with its type
            and title if present
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Create a block with a title but empty content to check if title is reflected in repr
    block = module_0.Block(block_type='CODE', content='', title='MyTitle')
    
    # doc: "String representation of the block with its type and title if present"
    assert 'MyTitle' in str(block)
```

Verdict (valid / over-specified / invalid): ______

## T2-128: RCE_post_snippet_285 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class Block:
    '''Represents a block in the Gemini response.
    Blocks are discrete chunks of content with different types
    (text, code, HTML, etc.) returned in a Gemini conversation response.
    '''

    def __init__(self, block_type: str, content: str, title: Optional[str]=None):
        '''Initialize a response block.
        Args:
            block_type: The type of the block ('TEXT', 'CODE', 'HTML', etc.)
            content: The content of the block
            title: Optional title for the block (may be present in CODE blocks)
        '''
        pass

    def __repr__(self) -> str:
        '''Return string representation of the block.
        Returns:
            String representation of the block with its type
            and title if present
        '''
        pass
```

</details>

```python
def test_a3():
    block = module_0.Block("TEXT", "", "MyTitle")
    # doc: "String representation of the block with its type and title if present"
    assert "MyTitle" in str(block)
```

Verdict (valid / over-specified / invalid): ______

## T2-129: RCE_post_snippet_165 (qwen36-35b)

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
    tool = module_0.ToolHistory()
    tool.add_searched_queries(["example_query"])
    queries = tool.get_searched_queries()
    # doc: "Add search queries to the set of searched queries."
    # doc: "Get list of all searched queries."
    assert "example_query" in queries
```

Verdict (valid / over-specified / invalid): ______

## T2-130: RCE_post_snippet_165 (qwen38-27b)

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
    history.add_searched_queries(["query"])
    # doc: "Add search queries to the set of searched queries. Get list of all searched queries."
    assert "query" in history.get_searched_queries()
```

Verdict (valid / over-specified / invalid): ______

## T2-131: RCE_post_snippet_165 (gemma4-31b-it)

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
import pytest

def test_a3():
    history = module_0.ToolHistory()
    queries = ["python pytest", "how to test"]
    
    # doc: "Add search queries to the set of searched queries."
    history.add_searched_queries(queries)
    
    # doc: "Get list of all searched queries."
    result = history.get_searched_queries()
    
    # doc: "Add search queries to the set of searched queries."
    # doc: "Get list of all searched queries."
    assert set(queries).issubset(set(result))
```

Verdict (valid / over-specified / invalid): ______

## T2-132: RCE_post_snippet_132 (qwen38-27b)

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
    obj = module_0.Text_background(color="#000000", vertical_offset=1.0)
    # doc: "vertical_offset ... 背景竖直偏移, 与剪映中一致, 取值范围为[0, 1], 默认为0.5"
    assert obj.vertical_offset <= 1.0
```

Verdict (valid / over-specified / invalid): ______

## T2-133: RCE_post_snippet_132 (gemma4-31b-it)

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
    # Initialize with specific values to check if export_json preserves/processes them
    # The docstring states vertical_offset is a float in range [0, 1]
    bg = module_0.Text_background(color='#FFFFFF', vertical_offset=0.2)
    result = bg.export_json()
    
    # The docstring says export_json generates JSON data for the Text_background parameters
    # Since the faulty version changes the calculation of vertical_offset, 
    # we check if the exported value matches the intended logic for the provided input.
    # While the docstring doesn't explicitly define the JSON key names, 
    # it states it exports the background parameters.
    # Based on the diff, we expect the value to be processed.
    # If vertical_offset is 0.2: 
    # Reference: 0.2 * 2 - 1 = -0.6
    # Faulty: 0.2 * 2 * 1 = 0.4
    
    # We look for the value resulting from the described parameter in the exported dict
    # doc: "生成子JSON数据, 在Text_segment导出时合并到其中"
    assert any(value == -0.6 for value in result.values()), "The exported vertical_offset value is incorrect"
```

Verdict (valid / over-specified / invalid): ______

## T2-134: RCE_post_snippet_132 (qwen36-35b)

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
    obj = module_0.Text_background(color='#000000', vertical_offset=1.0)
    # doc: "vertical_offset ... 取值范围为[0, 1]"
    assert 0 <= obj.vertical_offset <= 1
```

Verdict (valid / over-specified / invalid): ______

## T2-135: RCE_post_snippet_194 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class ConstantDelayRetryPolicy:
    '''Retry at a fixed interval up to a maximum number of attempts.
    Examples:
        ```python
        @step(retry_policy=ConstantDelayRetryPolicy(delay=5, maximum_attempts=10))
        async def flaky(self, ev: StartEvent) -> StopEvent:
            ...
        ```
    '''

    def __init__(self, maximum_attempts: int=3, delay: float=5) -> None:
        '''
        Initialize the policy.
        Args:
            maximum_attempts (int): Maximum consecutive attempts. Defaults to 3.
            delay (float): Seconds to wait between attempts. Defaults to 5.
        '''
        pass

    def next(self, elapsed_time: float, attempts: int, error: Exception) -> float | None:
        '''Return the fixed delay while attempts remain; otherwise `None`.'''
        pass
```

</details>

```python
def test_a3():
    policy = module_0.ConstantDelayRetryPolicy(maximum_attempts=3, delay=5.0)
    # doc: "Return the fixed delay while attempts remain; otherwise `None`."
    assert policy.next(0.0, 2, Exception()) == 5.0
    # doc: "Return the fixed delay while attempts remain; otherwise `None`."
    assert policy.next(0.0, 3, Exception()) is None
```

Verdict (valid / over-specified / invalid): ______

## T2-136: RCE_post_snippet_194 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class ConstantDelayRetryPolicy:
    '''Retry at a fixed interval up to a maximum number of attempts.
    Examples:
        ```python
        @step(retry_policy=ConstantDelayRetryPolicy(delay=5, maximum_attempts=10))
        async def flaky(self, ev: StartEvent) -> StopEvent:
            ...
        ```
    '''

    def __init__(self, maximum_attempts: int=3, delay: float=5) -> None:
        '''
        Initialize the policy.
        Args:
            maximum_attempts (int): Maximum consecutive attempts. Defaults to 3.
            delay (float): Seconds to wait between attempts. Defaults to 5.
        '''
        pass

    def next(self, elapsed_time: float, attempts: int, error: Exception) -> float | None:
        '''Return the fixed delay while attempts remain; otherwise `None`.'''
        pass
```

</details>

```python
import pytest

def test_a3():
    # Initialize policy with specific limits
    policy = module_0.ConstantDelayRetryPolicy(maximum_attempts=3, delay=5.0)
    
    # Test case where attempts are below maximum
    # doc: "Return the fixed delay while attempts remain"
    assert policy.next(0.0, 1, Exception()) == 5.0
    
    # Test case where attempts have reached the maximum
    # doc: "otherwise `None`"
    assert policy.next(0.0, 3, Exception()) is None
```

Verdict (valid / over-specified / invalid): ______

## T2-137: RCE_post_snippet_194 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class ConstantDelayRetryPolicy:
    '''Retry at a fixed interval up to a maximum number of attempts.
    Examples:
        ```python
        @step(retry_policy=ConstantDelayRetryPolicy(delay=5, maximum_attempts=10))
        async def flaky(self, ev: StartEvent) -> StopEvent:
            ...
        ```
    '''

    def __init__(self, maximum_attempts: int=3, delay: float=5) -> None:
        '''
        Initialize the policy.
        Args:
            maximum_attempts (int): Maximum consecutive attempts. Defaults to 3.
            delay (float): Seconds to wait between attempts. Defaults to 5.
        '''
        pass

    def next(self, elapsed_time: float, attempts: int, error: Exception) -> float | None:
        '''Return the fixed delay while attempts remain; otherwise `None`.'''
        pass
```

</details>

```python
def test_a3():
    policy = module_0.ConstantDelayRetryPolicy(maximum_attempts=3, delay=2.0)
    # doc: "Return the fixed delay while attempts remain; otherwise `None`."
    assert policy.next(0.0, 2, Exception()) == 2.0
    # doc: "Return the fixed delay while attempts remain; otherwise `None`."
    assert policy.next(0.0, 3, Exception()) is None
```

Verdict (valid / over-specified / invalid): ______

## T2-138: RCE_post_snippet_312 (qwen36-35b)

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

Verdict (valid / over-specified / invalid): ______

## T2-139: RCE_post_snippet_312 (qwen38-27b)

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

Verdict (valid / over-specified / invalid): ______

## T2-140: RCE_csn_snippet_115 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class Variable:
    '''Helper class for variable definition.
    Using this class is optional, since any hashable object,
    including plain strings and integers, may be used as variables.
    '''

    def __init__(self, name):
        '''Initialization method.
        Args:
            name (string): Generic variable name for problem-specific
                purposes
        '''
        pass

    def __repr__(self):
        '''Represents itself with the name attribute.'''
        pass
```

</details>

```python
def test_a3():
    class VariableName(str):
        problem_specific = True

    name = VariableName("x")
    variable = module_0.Variable(name)

    # doc: "Generic variable name for problem-specific purposes"
    assert getattr(variable.name, "problem_specific", False) is True
```

Verdict (valid / over-specified / invalid): ______

## T2-141: RCE_csn_snippet_125 (gemma4-31b-it)

<details><summary>skeleton</summary>

```python
class FenwickMin:
    '''maintains a tree to allow quick updates and queries
    of a virtual table t
    '''

    def __init__(self, size):
        '''stores a table t and allows updates and queries
        of prefix sums in logarithmic time.
        :param size: length of the table
        '''
        pass

    def prefixMin(self, a):
        '''
        :param int a: index in t, negative a will return infinity
        :returns: min(t[0], ... ,t[a])
        '''
        pass

    def update(self, a, val):
        '''
        :param int a: index in t
        :param val: a value
        :modifies: sets t[a] to the minimum of t[a] and val
        '''
        pass
```

</details>

```python
import pytest

def test_a3():
    # The faulty version uses size * 1 instead of size + 1 for the internal tree.
    # If size is 1, the faulty version creates a list of length 1, 
    # while a Fenwick tree usually needs size + 1 to handle 1-based indexing 
    # or the range of updates.
    size = 1
    fm = module_0.FenwickMin(size)
    
    # According to docstring: update(a, val) "sets t[a] to the minimum of t[a] and val"
    # For size=1, index 0 is valid.
    fm.update(0, 10)
    
    # According to docstring: prefixMin(a) "returns: min(t[0], ... ,t[a])"
    # For a=0, this should return t[0], which is 10.
    # The faulty version will likely raise an IndexError here because the internal 
    # array is too small for the Fenwick tree logic.
    # doc: "returns: min(t[0], ... ,t[a])"
    assert fm.prefixMin(0) == 10
```

Verdict (valid / over-specified / invalid): ______

## T2-142: RCE_csn_snippet_125 (qwen36-35b)

<details><summary>skeleton</summary>

```python
class FenwickMin:
    '''maintains a tree to allow quick updates and queries
    of a virtual table t
    '''

    def __init__(self, size):
        '''stores a table t and allows updates and queries
        of prefix sums in logarithmic time.
        :param size: length of the table
        '''
        pass

    def prefixMin(self, a):
        '''
        :param int a: index in t, negative a will return infinity
        :returns: min(t[0], ... ,t[a])
        '''
        pass

    def update(self, a, val):
        '''
        :param int a: index in t
        :param val: a value
        :modifies: sets t[a] to the minimum of t[a] and val
        '''
        pass
```

</details>

```python
def test_a3():
    obj = module_0.FenwickMin(1)
    obj.update(0, 5)
    # doc: "sets t[a] to the minimum of t[a] and val"
    assert obj.prefixMin(0) == 5
    # doc: "min(t[0], ... ,t[a])"
```

Verdict (valid / over-specified / invalid): ______

## T2-143: RCE_csn_snippet_125 (qwen38-27b)

<details><summary>skeleton</summary>

```python
class FenwickMin:
    '''maintains a tree to allow quick updates and queries
    of a virtual table t
    '''

    def __init__(self, size):
        '''stores a table t and allows updates and queries
        of prefix sums in logarithmic time.
        :param size: length of the table
        '''
        pass

    def prefixMin(self, a):
        '''
        :param int a: index in t, negative a will return infinity
        :returns: min(t[0], ... ,t[a])
        '''
        pass

    def update(self, a, val):
        '''
        :param int a: index in t
        :param val: a value
        :modifies: sets t[a] to the minimum of t[a] and val
        '''
        pass
```

</details>

```python
def test_a3():
    f = module_0.FenwickMin(1)
    f.update(0, 5)
    # doc: "sets t[a] to the minimum of t[a] and val" and "returns: min(t[0], ... ,t[a])"
    assert f.prefixMin(0) <= 5
```

Verdict (valid / over-specified / invalid): ______

