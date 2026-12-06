"""Offline smoke test of the LLM pipeline (no API key, no cost).

Replaces the Claude client with a scripted fake that returns test files with
deliberately wrong expectations, so the repair / cleaning / coverage / mutation
stages all run. Output goes to <work_dir>/smoke_results (not to results/).

    python scripts/offline_smoke_test.py [config.yaml]
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from c1testgen import llm_generator
from c1testgen.config import load_config
from c1testgen.llm import Usage

INITIAL = '''```python
import pytest
from flutils.strutils import camel_to_underscore, underscore_to_camel

def test_camel_basic():
    assert camel_to_underscore("FooBar") == "foo_bar"

def test_camel_wrong_expectation():
    assert camel_to_underscore("FooBar") == "FOO_BAR"

def test_u2c_basic():
    assert underscore_to_camel("foo_bar") == "FooBar"

class TestGroup:
    def test_only_bad(self):
        assert underscore_to_camel("a_b", lower_first=True) == "WRONG"
```'''
REPAIR = '''```python
import pytest
from flutils.strutils import camel_to_underscore, underscore_to_camel

def test_camel_basic():
    assert camel_to_underscore("FooBar") == "foo_bar"

def test_camel_still_wrong():
    assert camel_to_underscore("FooBar") == "nope"

def test_u2c_basic():
    assert underscore_to_camel("foo_bar") == "FooBar"

def test_u2c_lower_first():
    assert underscore_to_camel("foo_bar", lower_first=True) == "fooBar"
```'''
COV = '''```python
from flutils.strutils import as_escaped_unicode_literal, convert_escaped_unicode_literal
def test_escape():
    assert as_escaped_unicode_literal("1") == "\\x31"
def test_roundtrip():
    assert convert_escaped_unicode_literal("\\x31") == "1"
```'''
MUT = '''```python
from flutils.strutils import as_escaped_utf8_literal
def test_utf8():
    assert as_escaped_utf8_literal("1") == "\\x31"
```'''

class FakeClient:
    def __init__(self, cfg, pricing, log):
        self.model, self.effort, self.price = "fake", "n/a", None
        self.usage = Usage()
        self.prompts = []
    def send(self, conv, text, purpose=""):
        self.usage.calls += 1
        self.prompts.append((purpose, text))
        print(f"    >> fake LLM call: {purpose} ({len(text)} chars prompt)")
        if purpose == "initial": return INITIAL
        if purpose.startswith("initial_repair"): return REPAIR
        if purpose.startswith("coverage") and "repair" not in purpose: return COV
        if purpose.startswith("mutation") and "repair" not in purpose: return MUT
        return REPAIR

llm_generator.ClaudeClient = FakeClient
cfg = load_config(sys.argv[1] if len(sys.argv) > 1 else None)
cfg.results_dir = cfg.work_dir / 'smoke_results'
cfg.llm["coverage_rounds"] = 1
cfg.llm["backend"] = "api"      # route to the fake client above
t = cfg.targets(["flutils.strutils"])[0]
g = llm_generator.LLMTestGenerator(cfg, t, cfg.results_dir / "tests" / "rep0", cfg.work_dir / "gen_fake" / t.module)
g.run()
for p, txt in g.client.prompts[1:]:
    print("=" * 20, p); print(txt[:1500])
