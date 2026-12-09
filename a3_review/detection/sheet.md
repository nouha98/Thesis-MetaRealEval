# A3 detection beyond P + A2: does the detected fault break the docstring? (post hoc, decisions 10.11)

Per group: *documented* / *undocumented* / *unclear* (see the script docstring). Judge against the skeleton only. Write the verdicts in `items.csv`.

## D-1: RCE_csn_snippet_125/6b32d956d153dc15 (detected by v1, v2)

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

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -17,5 +17,5 @@
         :returns: min(t[0], ... ,t[a])
         """
-        i = a + 1
+        i = a
         retval = float('+inf')
         while i > 0:
```

Detecting A3 v1 test `test_h_10` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    fenwick = module_0.FenwickMin(1)
    fenwick.update(0, 0)
    result = fenwick.prefixMin(0)
    # doc: "sets t[a] to the minimum of t[a] and val" and "returns min(t[0], ... ,t[a])"
    assert result <= 0
```

Detecting A3 v1 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_6` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_7` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    obj = module_0.FenwickMin(1)
    obj.update(0, 5)
    # doc: ":returns: min(t[0], ... ,t[a])"
    assert obj.prefixMin(0) == 5
```

Detecting A3 v1 test `test_h_8` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    obj = module_0.FenwickMin(1)
    obj.update(0, 42)
    # doc: "prefixMin(a): :returns: min(t[0], ... ,t[a])"
    assert obj.prefixMin(0) == 42
```

Detecting A3 v1 test `test_h_9` (qwen38-27b, outcome ordinary_fail):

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

Detecting A3 v2 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    fm = module_0.FenwickMin(10)
    fm.update(0, 5)
    fm.update(1, 2)
    
    # doc: ":returns: min(t[0], ... ,t[a])"
    assert fm.prefixMin(1) == 2
```

Detecting A3 v2 test `test_h_6` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v2 test `test_h_7` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    obj = module_0.FenwickMin(1)
    obj.update(0, 5)
    # doc: "sets t[a] to the minimum of t[a] and val"
    assert obj.prefixMin(0) == 5
    # doc: "min(t[0], ... ,t[a])"
```

Detecting A3 v2 test `test_h_8` (qwen38-27b, outcome ordinary_fail):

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

Detecting A3 v2 test `test_h_9` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    f = module_0.FenwickMin(1)
    f.update(0, 5)
    # doc: "sets t[a] to the minimum of t[a] and val" and "returns: min(t[0], ... ,t[a])"
    assert f.prefixMin(0) <= 5
```

Verdict (documented / undocumented / unclear): ______

## D-2: RCE_csn_snippet_142/4462cab1f5776638 (detected by v1, v2)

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
@@ -33,5 +33,5 @@
         """ Project data (+ data) """
         project_template = {'build_dir': build_dir, 'debugger': debugger, 'export_dir': '', 'name': name, 'output_type': output_type, 'target': '', 'tools_supported': []}
-        project_template.update(ProjectTemplate._get_common_data_template())
+        project_template.update(ProjectTemplate._get_tool_specific_data_template())
         project_template.update(ProjectTemplate._get_tool_specific_data_template())
         return project_template
```

Detecting A3 v1 test `test_h_11` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    template = module_0.ProjectTemplate.get_project_template()
    # doc: "Yaml data available are: 'sources': []"
    assert template["sources"] == []
```

Detecting A3 v1 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_8` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    project_data = module_0.ProjectTemplate.get_project_template()
    # doc: "'sources': [],              # source files/folders"
    assert project_data['sources'] == []
```

Detecting A3 v2 test `test_h_11` (qwen38-27b, outcome ordinary_fail):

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

Detecting A3 v2 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # Call the public method with default parameters
    template = module_0.ProjectTemplate.get_project_template()
    
    # doc: "'sources': [],              # source files/folders"
    assert template['sources'] == []
```

Detecting A3 v2 test `test_h_8` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    data = module_0.ProjectTemplate.get_project_template()
    # doc: "'sources': [],              # source files/folders"
    assert data['sources'] == []
```

Verdict (documented / undocumented / unclear): ______

## D-3: RCE_csn_snippet_142/553dfc71388a46cc (detected by v1, v2)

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

## D-4: RCE_csn_snippet_142/ba57922460e3a851 (detected by v1, v2)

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

## D-5: RCE_csn_snippet_162/08a1eb0787e4223b (detected by v1)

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

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -44,5 +44,5 @@
         """
         list_of_lines = lines.split('\n')
-        if len(list_of_lines) == 1:
+        if len(list_of_lines) >= 1:
             return [f'NOTE {lines}']
         return ['NOTE', *list_of_lines]
```

Detecting A3 v1 test `test_h_10` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    comment_lines = "first\nsecond"
    formatted = module_0.WebVTTCommentBlock.format_lines(comment_lines)

    # doc: ":returns: list of lines for a comment block"
    assert isinstance(formatted, list)

    # doc: "list of lines for a comment block"
    assert all(isinstance(line, str) and "\n" not in line for line in formatted)
```

Detecting A3 v1 test `test_h_12` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    lines = module_0.WebVTTCommentBlock.format_lines("a\nb")
    # doc: "list of lines for a comment block"
    assert isinstance(lines, list)
    # doc: "comment lines"
    assert "a" in lines
    # doc: "comment lines"
    assert "b" in lines
```

Detecting A3 v1 test `test_h_6` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # The docstring for format_lines states it should "Return the lines for a comment block."
    lines_input = "Line 1\nLine 2"
    result = module_0.WebVTTCommentBlock.format_lines(lines_input)
    
    # doc: "returns: list of lines for a comment block"
    assert isinstance(result, list)
    
    # doc: "Return the lines for a comment block."
    assert result == ['NOTE', 'Line 1', 'Line 2']
```

Detecting A3 v1 test `test_h_7` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    text = "hello\nworld"
    formatted = module_0.WebVTTCommentBlock.format_lines(text)
    # doc: "Return the lines for a comment block."
    assert formatted[0] == 'NOTE'
```

Detecting A3 v1 test `test_h_9` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    result = module_0.WebVTTCommentBlock.format_lines("line1\nline2")
    # doc: "list of lines for a comment block"
    assert result[0] == 'NOTE'
```

Verdict (documented / undocumented / unclear): ______

## D-6: RCE_csn_snippet_162/243c96e49a94e809 (detected by v1)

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

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -46,3 +46,3 @@
         if len(list_of_lines) == 1:
             return [f'NOTE {lines}']
-        return ['NOTE', *list_of_lines]+        return ['NOTE', *list_of_lines[1:]]
```

Detecting A3 v1 test `test_h_12` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    lines = module_0.WebVTTCommentBlock.format_lines("a\nb")
    # doc: "list of lines for a comment block"
    assert isinstance(lines, list)
    # doc: "comment lines"
    assert "a" in lines
    # doc: "comment lines"
    assert "b" in lines
```

Detecting A3 v1 test `test_h_6` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # The docstring for format_lines states it should "Return the lines for a comment block."
    lines_input = "Line 1\nLine 2"
    result = module_0.WebVTTCommentBlock.format_lines(lines_input)
    
    # doc: "returns: list of lines for a comment block"
    assert isinstance(result, list)
    
    # doc: "Return the lines for a comment block."
    assert result == ['NOTE', 'Line 1', 'Line 2']
```

Verdict (documented / undocumented / unclear): ______

## D-7: RCE_csn_snippet_162/9a7a45b25079bd41 (detected by v1, v2)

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

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -44,5 +44,5 @@
         """
         list_of_lines = lines.split('\n')
-        if len(list_of_lines) == 1:
+        if len(list_of_lines) < 1:
             return [f'NOTE {lines}']
         return ['NOTE', *list_of_lines]
```

Detecting A3 v1 test `test_h_11` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    lines = module_0.WebVTTCommentBlock.format_lines("single line")

    # doc: "Return the lines for a comment block"
    assert len(lines) == 1

    # doc: "true for a matching comment block"
    assert module_0.WebVTTCommentBlock.is_valid(lines)
```

Detecting A3 v1 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_8` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    result = module_0.WebVTTCommentBlock.format_lines("test")
    # doc: "Return the lines for a comment block."
    assert len(result) == 1
```

Detecting A3 v2 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v2 test `test_h_6` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    result = module_0.WebVTTCommentBlock.format_lines("sample comment")
    # doc: "Return the lines for a comment block."
    assert result == ['NOTE sample comment']
```

Detecting A3 v2 test `test_h_7` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    formatted = module_0.WebVTTCommentBlock.format_lines("one")
    # doc: "true for a matching comment block"
    assert module_0.WebVTTCommentBlock.is_valid(formatted)
    # doc: "Return the lines for a comment block"
    assert len(formatted) == 1
```

Verdict (documented / undocumented / unclear): ______

## D-8: RCE_csn_snippet_162/f3e04ad1cd2da54c (detected by v1, v2)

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

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -44,5 +44,5 @@
         """
         list_of_lines = lines.split('\n')
-        if len(list_of_lines) == 1:
+        if len(list_of_lines) > 1:
             return [f'NOTE {lines}']
         return ['NOTE', *list_of_lines]
```

Detecting A3 v1 test `test_h_10` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    comment_lines = "first\nsecond"
    formatted = module_0.WebVTTCommentBlock.format_lines(comment_lines)

    # doc: ":returns: list of lines for a comment block"
    assert isinstance(formatted, list)

    # doc: "list of lines for a comment block"
    assert all(isinstance(line, str) and "\n" not in line for line in formatted)
```

Detecting A3 v1 test `test_h_11` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    lines = module_0.WebVTTCommentBlock.format_lines("single line")

    # doc: "Return the lines for a comment block"
    assert len(lines) == 1

    # doc: "true for a matching comment block"
    assert module_0.WebVTTCommentBlock.is_valid(lines)
```

Detecting A3 v1 test `test_h_12` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    lines = module_0.WebVTTCommentBlock.format_lines("a\nb")
    # doc: "list of lines for a comment block"
    assert isinstance(lines, list)
    # doc: "comment lines"
    assert "a" in lines
    # doc: "comment lines"
    assert "b" in lines
```

Detecting A3 v1 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_6` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # The docstring for format_lines states it should "Return the lines for a comment block."
    lines_input = "Line 1\nLine 2"
    result = module_0.WebVTTCommentBlock.format_lines(lines_input)
    
    # doc: "returns: list of lines for a comment block"
    assert isinstance(result, list)
    
    # doc: "Return the lines for a comment block."
    assert result == ['NOTE', 'Line 1', 'Line 2']
```

Detecting A3 v1 test `test_h_7` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    text = "hello\nworld"
    formatted = module_0.WebVTTCommentBlock.format_lines(text)
    # doc: "Return the lines for a comment block."
    assert formatted[0] == 'NOTE'
```

Detecting A3 v1 test `test_h_8` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    result = module_0.WebVTTCommentBlock.format_lines("test")
    # doc: "Return the lines for a comment block."
    assert len(result) == 1
```

Detecting A3 v1 test `test_h_9` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    result = module_0.WebVTTCommentBlock.format_lines("line1\nline2")
    # doc: "list of lines for a comment block"
    assert result[0] == 'NOTE'
```

Detecting A3 v2 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v2 test `test_h_6` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    result = module_0.WebVTTCommentBlock.format_lines("sample comment")
    # doc: "Return the lines for a comment block."
    assert result == ['NOTE sample comment']
```

Detecting A3 v2 test `test_h_7` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    formatted = module_0.WebVTTCommentBlock.format_lines("one")
    # doc: "true for a matching comment block"
    assert module_0.WebVTTCommentBlock.is_valid(formatted)
    # doc: "Return the lines for a comment block"
    assert len(formatted) == 1
```

Verdict (documented / undocumented / unclear): ______

## D-9: RCE_csn_snippet_53/16b98968d19a6fc8 (detected by v1, v2)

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

## D-10: RCE_csn_snippet_53/5138dab0feaa2e9c (detected by v2)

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
@@ -8,3 +8,3 @@
     def __call__(self, val):
         """Convert the integer to the list of True/False values."""
-        return [bool(val >> i & 1) for i in self._bits]+        return [bool(val >> i == 1) for i in self._bits]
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

## D-11: RCE_csn_snippet_53/8ec2c3c8a4de2f68 (detected by v1, v2)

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
@@ -8,3 +8,3 @@
     def __call__(self, val):
         """Convert the integer to the list of True/False values."""
-        return [bool(val >> i & 1) for i in self._bits]+        return [bool(val >> i & 2) for i in self._bits]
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

## D-12: RCE_csn_snippet_53/d41e5e01bad45524 (detected by v1, v2)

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
+        self._bits = range(num_bits - 1)
 
     def __call__(self, val):
```

Detecting A3 v1 test `test_h_10` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    bits = module_0.Bits(2)
    # doc: "Convert the integer to the list of True/False values."
    assert bits(1) == [True, False]
```

Detecting A3 v1 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # Initialize for 3 bits as specified in the docstring
    num_bits = 3
    bits_converter = module_0.Bits(num_bits)
    
    # Convert an integer to the list of True/False values
    result = bits_converter(5)
    
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert len(result) == num_bits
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

Detecting A3 v1 test `test_h_7` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    obj = module_0.Bits(3)
    result = obj(5)
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert len(result) == 3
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

Detecting A3 v2 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # Test that the number of bits returned matches the number specified in the constructor.
    num_bits = 3
    bits_converter = module_0.Bits(num_bits)
    val = 5
    result = bits_converter(val)
    
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert len(result) == num_bits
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

Detecting A3 v2 test `test_h_7` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    bits = module_0.Bits(2)
    result = bits(5)
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert len(result) == 2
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

Detecting A3 v2 test `test_h_9` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    bits = module_0.Bits(1)
    result = bits(0)
    # doc: "Breaks an integer into a specified number of True/False bits."
    assert len(result) == 1
```

Verdict (documented / undocumented / unclear): ______

## D-13: RCE_csn_snippet_82/09d84061a6cbb0ff (detected by v1, v2)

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
+        if end < -1:
             end = len(original)
         return (original[start:end], start, end, pos - start)
```

Detecting A3 v1 test `test_h_11` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    result = module_0.Completer().relevant_part("word", 1)
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert result[0] == "word"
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

## D-14: RCE_csn_snippet_82/1c9a3eea15feb75b (detected by v1)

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

## D-15: RCE_csn_snippet_82/1e9fc9588a13cd4e (detected by v1, v2)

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
@@ -26,5 +26,5 @@
         `original` that `pos` is in.
         """
-        start = original.rfind(' ', 0, pos) + 1
+        start = original.rfind(' ', 0, pos)
         end = original.find(' ', pos - 1)
         if end == -1:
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

## D-16: RCE_csn_snippet_82/5ed27273558a04b9 (detected by v1, v2)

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
@@ -29,4 +29,4 @@
         end = original.find(' ', pos - 1)
         if end == -1:
-            end = len(original)
+            end = len(original) - 1
         return (original[start:end], start, end, pos - start)
```

Detecting A3 v1 test `test_h_11` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    result = module_0.Completer().relevant_part("word", 1)
    # doc: "Calculate the subword in a ' '-separated list of substrings of `original` that `pos` is in."
    assert result[0] == "word"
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

## D-17: RCE_csn_snippet_82/849a2e1015761b95 (detected by v1, v2)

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

## D-18: RCE_csn_snippet_82/8c39e8dd35bf30b7 (detected by v1, v2)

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
@@ -30,3 +30,3 @@
         if end == -1:
             end = len(original)
-        return (original[start:end], start, end, pos - start)+        return (original[start:end], start, end, pos - start - 1)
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

Detecting A3 v2 test `test_h_5` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    c = module_0.Completer()
    original = "foo bar"
    pos = 4
    subword, start, end, offset = c.relevant_part(original, pos)
    # doc: "Calculate the subword in a ' '-separated list of substrings of original that pos is in."
    assert offset == pos - start
```

Verdict (documented / undocumented / unclear): ______

## D-19: RCE_csn_snippet_82/930c145b397cc4a7 (detected by v1, v2)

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
@@ -29,4 +29,3 @@
         end = original.find(' ', pos - 1)
         if end == -1:
-            end = len(original)
-        return (original[start:end], start, end, pos - start)+            end = len(original)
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

Detecting A3 v2 test `test_h_5` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    c = module_0.Completer()
    original = "foo bar"
    pos = 4
    subword, start, end, offset = c.relevant_part(original, pos)
    # doc: "Calculate the subword in a ' '-separated list of substrings of original that pos is in."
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

## D-20: RCE_csn_snippet_82/aad84e38b70986ba (detected by v1, v2)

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
+        if end > -1:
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

## D-21: RCE_post_snippet_132/a27e6557bdd40589 (detected by v1, v2)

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

## D-22: RCE_post_snippet_165/387586993a16bb3c (detected by v1, v2)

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

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -15,5 +15,4 @@
             urls: List of URLs to add
         """
-        self._visited_urls.update(urls)
 
     def add_searched_queries(self, queries: List[str]) -> None:
```

Detecting A3 v1 test `test_h_12` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    history = module_0.ToolHistory()
    # doc: "Add URLs to the set of visited URLs."
    history.add_visited_urls(["https://example.com/1", "https://example.com/2"])
    visited = history.get_visited_urls()
    # doc: "Get list of all visited URLs."
    assert set(visited) == {"https://example.com/1", "https://example.com/2"}
```

Detecting A3 v1 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    history = module_0.ToolHistory()
    
    urls = ["https://example.com"]
    queries = ["test query"]
    
    history.add_visited_urls(urls)
    history.add_searched_queries(queries)
    
    # doc: "Get list of all searched queries."
    searched = history.get_searched_queries()
    # doc: "Get list of all searched queries."
    assert queries[0] in searched
    
    # doc: "Get list of all visited URLs."
    visited = history.get_visited_urls()
    # doc: "Get list of all visited URLs."
    assert urls[0] in visited
    # doc: "Get list of all visited URLs."
    assert queries[0] not in visited
```

Detecting A3 v1 test `test_h_6` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    history = module_0.ToolHistory()
    urls = ["https://example.com/1", "https://example.com/2"]
    queries = ["query 1", "query 2"]
    
    history.add_visited_urls(urls)
    history.add_searched_queries(queries)
    
    # doc: "Get list of all visited URLs."
    assert set(history.get_visited_urls()) == set(urls)
    
    # doc: "Get list of all searched queries."
    assert set(history.get_searched_queries()) == set(queries)
```

Detecting A3 v1 test `test_h_7` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_9` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    history = module_0.ToolHistory()
    history.add_visited_urls(["http://example.com"])
    # doc: "Add URLs to the set of visited URLs."
    assert "http://example.com" in history.get_visited_urls()
```

Detecting A3 v2 test `test_h_6` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    history = module_0.ToolHistory()
    urls = ["https://example.com/1", "https://example.com/2"]
    
    history.add_visited_urls(urls)
    
    # doc: "Get list of all visited URLs."
    assert set(history.get_visited_urls()) == set(urls)
```

Detecting A3 v2 test `test_h_9` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    history = module_0.ToolHistory()
    history.add_visited_urls(['http://example.com'])
    # doc: "Get list of all visited URLs."
    assert 'http://example.com' in history.get_visited_urls()
```

Verdict (documented / undocumented / unclear): ______

## D-23: RCE_post_snippet_219/2be78bc37865cc43 (detected by v1, v2)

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

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -41,12 +41,3 @@
         stats = self._stats.copy()
         total_executions = stats['successful_executions'] + stats['failed_executions']
-        if total_executions > 0:
-            stats['avg_input_tokens'] = stats['total_input_tokens'] / total_executions
-            stats['avg_output_tokens'] = stats['total_output_tokens'] / total_executions
-            stats['avg_total_tokens'] = stats['total_tokens'] / total_executions
-            stats['avg_turns'] = stats['total_turns'] / total_executions
-            stats['avg_execution_time'] = stats['total_execution_time'] / total_executions
-            stats['success_rate'] = stats['successful_executions'] / total_executions * 100
-        else:
-            stats.update({'avg_input_tokens': 0.0, 'avg_output_tokens': 0.0, 'avg_total_tokens': 0.0, 'avg_turns': 0.0, 'avg_execution_time': 0.0, 'success_rate': 0.0})
         return stats
```

Detecting A3 v1 test `test_h_10` (qwen36-35b, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_11` (qwen38-27b, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_12` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.reset()
    tracker.update(True, {'input_tokens': 1, 'output_tokens': 1, 'total_tokens': 2}, 1, 1.0)
    tracker.update(True, {'input_tokens': 1, 'output_tokens': 1, 'total_tokens': 2}, 1, 2.0)
    stats = tracker.get_stats()

    # doc: "Returns: Dictionary containing usage statistics"
    assert isinstance(stats, dict)

    # doc: "Get usage statistics with calculated averages."
    assert 1.5 in stats.values()
```

Detecting A3 v1 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_6` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_7` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_8` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 100, 'output_tokens': 50, 'total_tokens': 150}, turn_count=10, execution_time=1.0)
    tracker.update(success=True, token_usage={'input_tokens': 200, 'output_tokens': 100, 'total_tokens': 300}, turn_count=20, execution_time=2.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_turns'] == 15.0
```

Detecting A3 v1 test `test_h_9` (qwen36-35b, outcome ordinary_fail):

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

Detecting A3 v2 test `test_h_10` (qwen38-27b, outcome ordinary_fail):

```python
import math

def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.reset()

    initial_stats = tracker.get_stats()
    # doc: "Returns: Dictionary containing usage statistics"
    assert isinstance(initial_stats, dict)

    tracker.update(
        True,
        {"input_tokens": 0, "output_tokens": 2, "total_tokens": 2},
        0,
        0.0,
    )
    tracker.update(
        False,
        {"input_tokens": 1, "output_tokens": 2, "total_tokens": 3},
        1,
        1.0,
    )
    tracker.update(
        False,
        {"input_tokens": 11, "output_tokens": 11, "total_tokens": 22},
        17,
        23.0,
    )

    stats = tracker.get_stats()
    # doc: "Returns: Dictionary containing usage statistics"
    assert isinstance(stats, dict)

    expected_averages = (4.0, 5.0, 9.0, 6.0, 8.0, 1.0 / 3.0)
    found = False
    stack = list(stats.values())

    while stack and not found:
        value = stack.pop()
        if isinstance(value, dict):
            stack.extend(value.values())
        elif isinstance(value, (int, float)):
            for expected in expected_averages:
                if math.isclose(value, expected, rel_tol=1e-12, abs_tol=1e-2):
                    found = True
                    break

    # doc: "Update usage statistics. Get usage statistics with calculated averages."
    assert found
```

Detecting A3 v2 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v2 test `test_h_7` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    tracker = module_0.TokenUsageTracker()
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=2, execution_time=1.0)
    tracker.update(success=True, token_usage={'input_tokens': 10, 'output_tokens': 20, 'total_tokens': 30}, turn_count=4, execution_time=1.0)
    stats = tracker.get_stats()
    # doc: "Get usage statistics with calculated averages."
    assert stats['avg_turns'] == 3.0
```

Detecting A3 v2 test `test_h_9` (qwen38-27b, outcome ordinary_fail):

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

Verdict (documented / undocumented / unclear): ______

## D-24: RCE_post_snippet_227/837beb4385dda193 (detected by v1, v2)

<details><summary>skeleton</summary>

```python
class ConversationTurn:
    '''Represents a single turn in the conversation.'''

    def __init__(self, user_message, message_index):
        '''
        Initialize a conversation turn.
        Args:
            user_message: The user's message
            assistant_response: The assistant's response
            message_index: The index of the last message in this turn
        '''
        pass

    def _extract_preview(self, message, max_length=50):
        '''Extract a preview of the message for display in completions.'''
        pass

    def get_preview(self, max_length=50):
        '''Get a preview of the user message for display in completions.'''
        pass
```

</details>

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -29,5 +29,5 @@
         else:
             text = str(message)
-        if len(text) > max_length:
+        if len(text) == max_length:
             return text[:max_length] + '...'
         return text
```

Detecting A3 v1 test `test_h_10` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    long_msg = "x" * 100
    turn = module_0.ConversationTurn(long_msg, 0)
    preview = turn.get_preview()
    # doc: "Get a preview of the user message for display in completions."
    assert len(preview) <= 53
```

Detecting A3 v1 test `test_h_11` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    user_message = "x" * 120
    turn = module_0.ConversationTurn(user_message, 0)
    preview = turn.get_preview()
    # doc: "Get a preview of the user message"
    assert preview != user_message
```

Detecting A3 v1 test `test_h_13` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    user_message = "a" * 100
    turn = module_0.ConversationTurn(user_message, 0)
    preview = turn.get_preview()
    # doc: "Get a preview of the user message"
    assert len(preview) < len(user_message)
```

Detecting A3 v1 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # The docstring states get_preview should "Get a preview of the user message"
    # A preview typically implies a shortened version of a long string.
    user_msg = "This is a very long message that should exceed the default max_length of 50"
    turn = module_0.ConversationTurn(user_msg, 1)
    preview = turn.get_preview()
    
    # doc: "Get a preview of the user message for display in completions."
    assert len(preview) <= 53  # 50 chars + '...'
    # doc: "Get a preview of the user message for display in completions."
    assert preview.startswith("This is a very long message")
```

Detecting A3 v1 test `test_h_7` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # The docstring for get_preview mentions "preview", implying a truncated 
    # version for messages exceeding max_length.
    long_message = "a" * 100
    turn = module_0.ConversationTurn(user_message=long_message, message_index=1)
    
    # doc: "Get a preview of the user message for display in completions."
    preview = turn.get_preview()
    # doc: "Get a preview of the user message for display in completions."
    assert len(preview) < len(long_message)
```

Detecting A3 v2 test `test_h_10` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    user_message = "a" * 100
    turn = module_0.ConversationTurn(user_message, 0)
    preview = turn.get_preview()
    # doc: "Get a preview of the user message for display in completions."
    assert len(preview) < len(user_message)
```

Detecting A3 v2 test `test_h_7` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    long_msg = "A" * 100
    turn = module_0.ConversationTurn(long_msg, 0)
    preview = turn.get_preview(max_length=50)
    # doc: "Get a preview of the user message for display in completions."
    assert len(preview) == 53
```

Detecting A3 v2 test `test_h_8` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    user_message = "a" * 100
    turn = module_0.ConversationTurn(user_message, 0)
    preview = turn.get_preview()
    # doc: "Get a preview of the user message for display in completions."
    assert preview != user_message
```

Verdict (documented / undocumented / unclear): ______

## D-25: RCE_post_snippet_227/b008fc09f24f0bfa (detected by v2)

<details><summary>skeleton</summary>

```python
class ConversationTurn:
    '''Represents a single turn in the conversation.'''

    def __init__(self, user_message, message_index):
        '''
        Initialize a conversation turn.
        Args:
            user_message: The user's message
            assistant_response: The assistant's response
            message_index: The index of the last message in this turn
        '''
        pass

    def _extract_preview(self, message, max_length=50):
        '''Extract a preview of the message for display in completions.'''
        pass

    def get_preview(self, max_length=50):
        '''Get a preview of the user message for display in completions.'''
        pass
```

</details>

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -30,5 +30,5 @@
             text = str(message)
         if len(text) > max_length:
-            return text[:max_length] + '...'
+            return text[:max_length - 1] + '...'
         return text
```

Detecting A3 v2 test `test_h_6` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    msg = "A" * 20 + "B" * 80
    ct = module_0.ConversationTurn(msg, 0)
    preview = ct.get_preview()
    # doc: "Get a preview of the user message for display in completions."
    assert preview.startswith(msg[:50])
```

Detecting A3 v2 test `test_h_7` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    long_msg = "A" * 100
    turn = module_0.ConversationTurn(long_msg, 0)
    preview = turn.get_preview(max_length=50)
    # doc: "Get a preview of the user message for display in completions."
    assert len(preview) == 53
```

Verdict (documented / undocumented / unclear): ______

## D-26: RCE_post_snippet_249/885cd12543b4bcc3 (detected by v1, v2)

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

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -17,5 +17,5 @@
     def to_dict(self) -> Dict[str, str]:
         """转换为字典格式"""
-        return {'role': self.role, 'content': self.content}
+        return {'role': self.role, 'contents': self.content}
 
     @classmethod
```

Detecting A3 v1 test `test_h_10` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    msg = module_0.Message('user', 'test content')
    d = msg.to_dict()
    # doc: "转换为字典格式"
    assert d['content'] == 'test content'
```

Detecting A3 v1 test `test_h_11` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    # doc: "role 消息角色 content 消息内容 转换为字典格式"
    assert module_0.Message(role='user', content='hello').to_dict() == {'role': 'user', 'content': 'hello'}
```

Detecting A3 v1 test `test_h_12` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    data = {'role': 'user', 'content': 'hello'}
    # doc: "从字典创建消息" "转换为字典格式"
    assert module_0.Message.from_dict(data).to_dict() == data
```

Detecting A3 v1 test `test_h_13` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    msg = module_0.Message("user", "hello")
    converted = msg.to_dict()
    # doc: "转换为字典格式"
    assert isinstance(converted, dict)
    # doc: "content: 消息内容"
    assert converted["content"] == "hello"
```

Detecting A3 v1 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # Use inputs from the documented domain
    role = "user"
    content = "Hello"
    data = {"role": role, "content": content}
    
    # doc: "从字典创建消息"
    msg = module_0.Message.from_dict(data)
    
    # doc: "转换为字典格式"
    assert msg.to_dict() == data
```

Detecting A3 v1 test `test_h_6` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_7` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v1 test `test_h_8` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    msg = module_0.Message(role="user", content="test")
    d = msg.to_dict()
    # doc: "转换为字典格式"
    assert d['role'] == "user"
    # doc: "转换为字典格式"
    assert d['content'] == "test"
```

Detecting A3 v1 test `test_h_9` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    data = {'role': 'assistant', 'content': 'test'}
    msg = module_0.Message.from_dict(data)
    # doc: "从字典创建消息"
    assert msg.to_dict() == data
    # doc: "转换为字典格式"
```

Detecting A3 v2 test `test_h_10` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    msg = module_0.Message(role="user", content="hello")
    data = msg.to_dict()
    # doc: "role: 消息角色" "转换为字典格式"
    assert data["role"] == "user"
    # doc: "content: 消息内容" "转换为字典格式"
    assert data["content"] == "hello"
```

Detecting A3 v2 test `test_h_11` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    data = module_0.Message("system", "user").to_dict()
    # doc: "从字典创建消息" and "转换为字典格式"
    assert module_0.Message.from_dict(data).to_dict() == data
```

Detecting A3 v2 test `test_h_12` (qwen38-27b, outcome ordinary_fail):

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

Detecting A3 v2 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    # Use documented inputs
    role = "user"
    content = "Hello"
    msg = module_0.Message(role=role, content=content)
    
    # doc: "转换为字典格式"
    result = msg.to_dict()
    # doc: "转换为字典格式"
    assert result['role'] == role
    # doc: "转换为字典格式"
    assert result['content'] == content
```

Detecting A3 v2 test `test_h_6` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v2 test `test_h_7` (gemma4-31b-it, outcome ordinary_fail):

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

Detecting A3 v2 test `test_h_8` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    msg = module_0.Message(role="user", content="test content")
    d = msg.to_dict()
    # doc: "role: 消息角色（"system", "user", "assistant"）"
    assert d['role'] == "user"
    # doc: "content: 消息内容"
    assert d['content'] == "test content"
```

Detecting A3 v2 test `test_h_9` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    msg = module_0.Message("user", "test content")
    d = msg.to_dict()
    # doc: "转换为字典格式"
    assert d['content'] == "test content"
```

Verdict (documented / undocumented / unclear): ______

## D-27: RCE_post_snippet_41/aad290167db2dc73 (detected by v1, v2)

<details><summary>skeleton</summary>

```python
class HeaderManager:
    '''Manager for header layout and formatting.'''

    def __init__(self) -> None:
        '''Initialize header manager.'''
        pass

    def create_header(self, plan: str='pro', timezone: str='Europe/Warsaw') -> list[str]:
        '''Create stylized header with sparkles.
        Args:
            plan: Current plan name
            timezone: Display timezone
        Returns:
            List of formatted header lines
        '''
        pass
```

</details>

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -24,4 +24,4 @@
         sparkles: str = self.DEFAULT_SPARKLES
         title: str = 'CLAUDE CODE USAGE MONITOR'
-        separator: str = self.separator_char * self.separator_length
+        separator: str = self.separator_char * (self.separator_length - 1)
         return [f'[header]{sparkles}[/] [header]{title}[/] [header]{sparkles}[/]', f'[table.border]{separator}[/]', f'[ {plan.lower()} | {timezone.lower()} ]', '']
```

Detecting A3 v1 test `test_h_5` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    mgr = module_0.HeaderManager()
    lines = mgr.create_header()
    # doc: "List of formatted header lines"
    assert isinstance(lines, list)
    # doc: "List of formatted header lines"
    assert len(lines) == 4
    # doc: "List of formatted header lines"
    assert lines[1].count('=') == 60
```

Detecting A3 v2 test `test_h_5` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    lines = module_0.HeaderManager().create_header(plan='pro', timezone='Europe/Warsaw')

    # doc: "Returns: List of formatted header lines"
    assert isinstance(lines, list)

    # doc: "Returns: List of formatted header lines"
    assert all(isinstance(line, str) for line in lines)

    separator_like_lengths = []
    for line in lines:
        visible = [ch for ch in line if not ch.isspace()]
        if len(visible) > 3 and len(set(visible)) == 1:
            separator_like_lengths.append(len(visible))
            continue

        prev = None
        count = 0
        for ch in line:
            if ch.isspace():
                prev = None
                count = 0
                continue
            if ch == prev:
                count += 1
            else:
                if count > 3:
                    separator_like_lengths.append(count)
                prev = ch
                count = 1
        if count > 3:
            separator_like_lengths.append(count)

    # doc: "Create stylized header with sparkles"
    assert separator_like_lengths

    # doc: "Manager for header layout and formatting"
    assert all(length % 2 == 0 for length in separator_like_lengths)
```

Verdict (documented / undocumented / unclear): ______

## D-28: RCE_post_snippet_42/3f9d5b51a09d64d5 (detected by v1, v2)

<details><summary>skeleton</summary>

```python
class ScreenManager:
    '''Manager for overall screen layout and organization.'''

    def __init__(self) -> None:
        '''Initialize screen manager.'''
        pass

    def set_screen_dimensions(self, width: int, height: int) -> None:
        '''Set screen dimensions for layout calculations.
        Args:
            width: Screen width in characters
            height: Screen height in lines
        '''
        pass

    def set_margins(self, left: int=0, right: int=0, top: int=0, bottom: int=0) -> None:
        '''Set screen margins.
        Args:
            left: Left margin in characters
            right: Right margin in characters
            top: Top margin in lines
            bottom: Bottom margin in lines
        '''
        pass

    def create_full_screen_layout(self, content_sections: Sequence[Sequence[str]]) -> list[str]:
        '''Create full screen layout with multiple content sections.
        Args:
            content_sections: List of content sections, each being a list of lines
        Returns:
            Combined screen layout as list of lines
        '''
        pass
```

</details>

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -52,5 +52,5 @@
         screen_buffer.extend([''] * self.margin_top)
         for i, section in enumerate(content_sections):
-            if i > 0:
+            if i == 0:
                 screen_buffer.append('')
             for line in section:
```

Detecting A3 v1 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    manager = module_0.ScreenManager()
    content = [
        ["Section 1"],
        ["Section 2"]
    ]
    # doc: "Create full screen layout with multiple content sections."
    # doc: "Returns: Combined screen layout as list of lines"
    result = manager.create_full_screen_layout(content)
    
    # doc: "Combined screen layout as list of lines"
    assert "Section 1" in result
    # doc: "Combined screen layout as list of lines"
    assert "Section 2" in result
    
    # The faulty version inserts an empty string at the start (i <= 0).
    # The reference version starts immediately with the first section when margins are 0.
    # doc: "Combined screen layout as list of lines"
    assert result[0] == "Section 1"
```

Detecting A3 v1 test `test_h_6` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    mgr = module_0.ScreenManager()
    mgr.set_screen_dimensions(80, 24)
    mgr.set_margins(left=2, top=1, bottom=1)
    sections = [["first line"], ["second line"]]
    layout = mgr.create_full_screen_layout(sections)
    # doc: "Combined screen layout as list of lines"
    assert layout[1] == "  first line"
```

Detecting A3 v1 test `test_h_7` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    manager = module_0.ScreenManager()
    manager.set_margins(left=0, right=0, top=1, bottom=0)
    layout = manager.create_full_screen_layout([["first"], ["second"]])
    # doc: "Top margin in lines"
    assert layout[1] == "first"
```

Detecting A3 v2 test `test_h_5` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    manager = module_0.ScreenManager()
    manager.set_screen_dimensions(1, 1)
    manager.set_margins(0, 0, 0, 0)
    layout = manager.create_full_screen_layout([["a"]])

    # doc: "Returns: Combined screen layout as list of lines"
    assert isinstance(layout, list)

    # doc: "Set screen dimensions for layout calculations."
    assert len(layout) == 1

    # doc: "Create full screen layout with multiple content sections."
    assert layout[0] == "a"
```

Verdict (documented / undocumented / unclear): ______

## D-29: RCE_post_snippet_42/aedfcbe2259245e1 (detected by v1, v2)

<details><summary>skeleton</summary>

```python
class ScreenManager:
    '''Manager for overall screen layout and organization.'''

    def __init__(self) -> None:
        '''Initialize screen manager.'''
        pass

    def set_screen_dimensions(self, width: int, height: int) -> None:
        '''Set screen dimensions for layout calculations.
        Args:
            width: Screen width in characters
            height: Screen height in lines
        '''
        pass

    def set_margins(self, left: int=0, right: int=0, top: int=0, bottom: int=0) -> None:
        '''Set screen margins.
        Args:
            left: Left margin in characters
            right: Right margin in characters
            top: Top margin in lines
            bottom: Bottom margin in lines
        '''
        pass

    def create_full_screen_layout(self, content_sections: Sequence[Sequence[str]]) -> list[str]:
        '''Create full screen layout with multiple content sections.
        Args:
            content_sections: List of content sections, each being a list of lines
        Returns:
            Combined screen layout as list of lines
        '''
        pass
```

</details>

Fault (diff against the reference):

```diff
--- reference
+++ fault
@@ -52,5 +52,5 @@
         screen_buffer.extend([''] * self.margin_top)
         for i, section in enumerate(content_sections):
-            if i > 0:
+            if i >= 0:
                 screen_buffer.append('')
             for line in section:
```

Detecting A3 v1 test `test_h_5` (gemma4-31b-it, outcome ordinary_fail):

```python
import pytest

def test_a3():
    manager = module_0.ScreenManager()
    content = [
        ["Section 1"],
        ["Section 2"]
    ]
    # doc: "Create full screen layout with multiple content sections."
    # doc: "Returns: Combined screen layout as list of lines"
    result = manager.create_full_screen_layout(content)
    
    # doc: "Combined screen layout as list of lines"
    assert "Section 1" in result
    # doc: "Combined screen layout as list of lines"
    assert "Section 2" in result
    
    # The faulty version inserts an empty string at the start (i <= 0).
    # The reference version starts immediately with the first section when margins are 0.
    # doc: "Combined screen layout as list of lines"
    assert result[0] == "Section 1"
```

Detecting A3 v1 test `test_h_6` (qwen36-35b, outcome ordinary_fail):

```python
def test_a3():
    mgr = module_0.ScreenManager()
    mgr.set_screen_dimensions(80, 24)
    mgr.set_margins(left=2, top=1, bottom=1)
    sections = [["first line"], ["second line"]]
    layout = mgr.create_full_screen_layout(sections)
    # doc: "Combined screen layout as list of lines"
    assert layout[1] == "  first line"
```

Detecting A3 v1 test `test_h_7` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    manager = module_0.ScreenManager()
    manager.set_margins(left=0, right=0, top=1, bottom=0)
    layout = manager.create_full_screen_layout([["first"], ["second"]])
    # doc: "Top margin in lines"
    assert layout[1] == "first"
```

Detecting A3 v2 test `test_h_5` (qwen38-27b, outcome ordinary_fail):

```python
def test_a3():
    manager = module_0.ScreenManager()
    manager.set_screen_dimensions(1, 1)
    manager.set_margins(0, 0, 0, 0)
    layout = manager.create_full_screen_layout([["a"]])

    # doc: "Returns: Combined screen layout as list of lines"
    assert isinstance(layout, list)

    # doc: "Set screen dimensions for layout calculations."
    assert len(layout) == 1

    # doc: "Create full screen layout with multiple content sections."
    assert layout[0] == "a"
```

Verdict (documented / undocumented / unclear): ______

