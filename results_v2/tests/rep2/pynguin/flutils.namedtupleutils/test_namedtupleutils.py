#  This file was automatically generated using Pynguin.

import pytest
import sys
import flutils.namedtupleutils

namedtupleutils_ = sys.modules["flutils.namedtupleutils"]


def test_0():
    namedtupleutils_.to_namedtuple(obj=[False])


@pytest.mark.xfail(strict=True)
def test_1():
    namedtupleutils_.to_namedtuple(obj=True)


def test_2():
    var_0 = namedtupleutils_.to_namedtuple(obj={})
    assert len(var_0) == 0


def test_3():
    var_0 = namedtupleutils_.to_namedtuple(
        obj={
            "Run the given command and return the result.\n\n        Args:\n             cmd (:obj:`Sequence <typing.Sequence>`): The command\n             **kwargs: Any default_kwargs to pass to :obj:`subprocess.run`.\n                These default_kwargs will override any ``default_kwargs``\n                set in the constructor.\n\n        Raises:\n            FileNotFoundError: If the given ``cmd`` cannot be found.\n            ChildProcessError: If ``raise_error=True`` was set in this\n                class' constructor; and, the process (from running the\n                given ``cmd``) returns a non-zero value.\n            ValueError: If the given ``**kwargs`` has invalid arguments.\n\n        Example:\n\n            >>> from flutils.cmdutils import RunCmd\n            >>> from subprocess import PIPE\n            >>> import os\n            >>> run_command = RunCmd(stdout=PIPE, stderr=PIPE)\n            >>> result = run_command('ls -flap %s' % os.getcwd())\n            >>> result.return_code\n            0\n            >>> result.stdout\n            ...\n            >>> result = run_command('ls -flap %s' % os.path.expanduser('~'))\n        ": ""
        }
    )
    assert len(var_0) == 0


def test_4():
    namedtupleutils_.to_namedtuple(obj=(False, 'K#1Xji"fw9ttk&1Fpv8'))


def test_5():
    var_0 = namedtupleutils_.to_namedtuple(
        obj={"_\\1": 2, "find_paths": True, "append": -17}
    )
    assert len(var_0) == 2


@pytest.mark.xfail(strict=True)
def test_6():
    namedtupleutils_.to_namedtuple(obj=b"]\xe2\x95k\xef\\8\xb6\xe2")


def test_7():
    namedtupleutils_.to_namedtuple(obj=())


def test_8():
    var_0 = namedtupleutils_.to_namedtuple(obj={})
    assert len(var_0) == 0
    var_4 = namedtupleutils_.to_namedtuple(obj=var_0)
    assert len(var_4) == 0


def test_9():
    var_0 = namedtupleutils_.to_namedtuple(
        obj={"_\\1": 2, "find_paths": True, "append": -17}
    )
    assert len(var_0) == 2
    var_18 = namedtupleutils_.to_namedtuple(obj=var_0)
    assert len(var_18) == 2
