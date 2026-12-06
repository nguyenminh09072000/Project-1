#  This file was automatically generated using Pynguin.

import pytest
import sys
import flutils.namedtupleutils

namedtupleutils_ = sys.modules["flutils.namedtupleutils"]


def test_0():
    var_27 = namedtupleutils_.to_namedtuple(
        obj={"beta": True, "convert_escaped_utf8_literal": False}
    )
    assert len(var_27) == 2


@pytest.mark.xfail(strict=True)
def test_1():
    namedtupleutils_.to_namedtuple(obj={"}7830ob^Y8`OU8~_\\"})


def test_2():
    namedtupleutils_.to_namedtuple(obj=(-2827.23, False))


def test_3():
    var_27 = namedtupleutils_.to_namedtuple(
        obj={
            "NamedTuple": "k\\\x0b[~+!Y((H$b1",
            "is_loaded": "Return an user object representing an operating system user.\n\n    Args:\n        name (:obj:`str` or :obj:`int`, optional): The \"login name\" or\n            ``uid``.  Defaults to the current user's \"login name\".\n    Raises:\n        OSError: If the given ``name`` does not exist as a \"login\n            name\" for this operating system.\n        OSError: If the given ``name`` is an ``uid`` and it does not\n            exist.\n\n    :rtype:\n        :obj:`struct_passwd <pwd>`\n\n        * A tuple like object.\n\n    Example:\n        >>> from flutils.pathutils import get_os_user\n        >>> get_os_user('foo')\n        pwd.struct_passwd(pw_name='foo', pw_passwd='********', pw_uid=1001,\n        pw_gid=2001, pw_gecos='Foo Bar', pw_dir='/home/foo',\n        pw_shell='/usr/local/bin/bash')\n    ",
        }
    )
    assert len(var_27) == 2


def test_4():
    var_29 = namedtupleutils_.to_namedtuple(
        obj={
            "\\x{:0>2}": -1991,
            "Normalize a given path.\n\n    The given ``path`` will be normalized in the following process.\n\n    #. :obj:`bytes` will be converted to a :obj:`str` using the encoding\n       given by :obj:`getfilesystemencoding() <sys.getfilesystemencoding>`.\n    #. :obj:`PosixPath <pathlib.PosixPath>` and\n       :obj:`WindowsPath <pathlib.WindowsPath>` will be converted\n       to a :obj:`str` using the :obj:`as_posix() <pathlib.PurePath.as_posix>`\n       method.\n    #. An initial component of ``~`` will be replaced by that user’s\n       home directory.\n    #. Any environment variables will be expanded.\n    #. Non absolute paths will have the current working directory from\n       :obj:`os.getcwd() <os.cwd>`prepended.  If needed, use\n       :obj:`os.chdir() <os.chdir>` to change the current working directory\n       before calling this function.\n    #. Redundant separators and up-level references will be normalized, so\n       that ``A//B``, ``A/B/``, ``A/./B`` and ``A/foo/../B`` all become\n       ``A/B``.\n\n    Args:\n        path (:obj:`str`, :obj:`bytes` or :obj:`Path <pathlib.Path>`):\n            The path to be normalized.\n\n    :rtype:\n        :obj:`Path <pathlib.Path>`\n\n        * :obj:`PosixPath <pathlib.PosixPath>` or\n          :obj:`WindowsPath <pathlib.WindowsPath>` depending on the system.\n\n        .. Note:: :obj:`Path <pathlib.Path>` objects are immutable. Therefore,\n           any given ``path`` of type :obj:`Path <pathlib.Path>` will not be\n           the same object returned.\n\n    Example:\n\n        >>> from flutils.pathutils import normalize_path\n        >>> normalize_path('~/tmp/foo/../bar')\n        PosixPath('/home/test_user/tmp/bar')\n\n    ": -1,
            "__attr_map__ must be a tuple not %r": -561.69,
        }
    )
    assert len(var_29) == 0


@pytest.mark.xfail(strict=True)
def test_5():
    namedtupleutils_.to_namedtuple(obj=b"d\xa9\xdd\xf1\x9a)g\xf3\xee")


def test_6():
    var_27 = namedtupleutils_.to_namedtuple(
        obj={
            "The given 'setup_dir' of %r is NOT a directory.": 2878.97,
            "is_package": -1800.25,
        }
    )
    assert len(var_27) == 1


def test_7():
    namedtupleutils_.to_namedtuple(obj=[])


def test_8():
    var_27 = namedtupleutils_.to_namedtuple(
        obj={"beta": True, "convert_escaped_utf8_literal": False}
    )
    assert len(var_27) == 2
    var_28 = namedtupleutils_.to_namedtuple(obj=var_27)
    assert len(var_28) == 2


def test_9():
    var_18 = namedtupleutils_.to_namedtuple(
        obj={
            "module object for ": "__attr_map__ must be defined as a tuple of strings in %r.:__attr_map__ must be a tuple not %r:.:, cannot start with an underscore '_'"
        }
    )
    assert len(var_18) == 0
    var_29 = namedtupleutils_.to_namedtuple(obj=var_18)
    assert len(var_29) == 0
