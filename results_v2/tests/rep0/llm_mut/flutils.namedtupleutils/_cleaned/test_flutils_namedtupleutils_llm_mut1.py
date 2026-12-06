import inspect
from collections.abc import Mapping
from types import SimpleNamespace

from flutils.namedtupleutils import _to_namedtuple


# Note on equivalent mutants (no test added):
# - Mutant 0 replaces the `_AllowedTypes` type alias with None. That alias is
#   only used in a type annotation and is never read at runtime, so the module's
#   behaviour is identical and no runtime test can distinguish it.
# - Mutants 9 and 53 change the default of `_started`, but neither the Mapping
#   nor the SimpleNamespace implementation reads `_started` in its body. The
#   default is therefore not observable through calls, so these tests check the
#   declared default of the registered implementations directly.


def _started_default(func):
    param = inspect.signature(func).parameters['_started']
    return param.default


def test_mapping_impl_started_parameter_default_is_false():
    impl = _to_namedtuple.registry[Mapping]
    assert _started_default(impl) is False


def test_simplenamespace_impl_started_parameter_default_is_false():
    impl = _to_namedtuple.registry[SimpleNamespace]
    assert _started_default(impl) is False


def test_mapping_impl_started_parameter_is_bool_default_not_true():
    impl = _to_namedtuple.registry[Mapping]
    default = _started_default(impl)
    assert default is not True
    assert default == 0 and isinstance(default, bool)


def test_simplenamespace_impl_started_parameter_is_bool_default_not_true():
    impl = _to_namedtuple.registry[SimpleNamespace]
    default = _started_default(impl)
    assert default is not True
    assert default == 0 and isinstance(default, bool)


def test_mapping_impl_result_identical_with_explicit_and_default_started():
    impl = _to_namedtuple.registry[Mapping]
    data = {'b': 2, 'a': 1}
    default_result = impl(data)
    explicit_result = impl(data, _started=False)
    assert default_result._fields == ('a', 'b')
    assert explicit_result._fields == ('a', 'b')
    assert tuple(default_result) == tuple(explicit_result) == (1, 2)


def test_simplenamespace_impl_result_identical_with_explicit_and_default_started():
    impl = _to_namedtuple.registry[SimpleNamespace]
    ns = SimpleNamespace(b=2, a=1)
    default_result = impl(ns)
    explicit_result = impl(ns, _started=False)
    assert default_result._fields == ('a', 'b')
    assert explicit_result._fields == ('a', 'b')
    assert tuple(default_result) == tuple(explicit_result) == (1, 2)
