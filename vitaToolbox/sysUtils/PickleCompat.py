#! /usr/local/bin/python

#*****************************************************************************
#
# PickleCompat.py
#     Unpickling that also reads data pickled by the Python 2 version of the
#     app (prefs, rules, queries, camera settings, database blobs).
#
#*****************************************************************************
#
#
# Copyright 2013-2022 Sighthound, Inc.
#
# Licensed under the GNU GPLv3 license found at
# https://www.gnu.org/licenses/gpl-3.0.txt
#
# Alternative licensing available from Sighthound, Inc.
# by emailing opensource@sighthound.com
#
# This file is part of the Sighthound Video project which can be found at
# https://github.com/sighthoundinc/SighthoundVideo
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; using version 3 of the License.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02111, USA.
#
#
#*****************************************************************************

"""
## @file
Python 2 wrote pickles whose plain strings were byte strings, and mostly
used protocol 0 (an ASCII format).  Those pickles ended up in files and in
sqlite TEXT columns.  Under Python 3:

- Reading them back from sqlite gives str rather than bytes.
- Unpickling Python 2 byte strings needs an encoding to turn them into str.

loads() and load() deal with both, and also read pickles written by
Python 3 (which is what the app writes from now on).
"""

import pickle


##############################################################################
def _toBytes(data):
    """Get the raw pickle bytes out of the various containers we store them in.

    @param  data  bytes, bytearray, memoryview, an xmlrpc Binary, or str (a
                  protocol 0 pickle read back from a sqlite TEXT column or a
                  text-mode file).
    @return b     bytes.
    """
    if isinstance(data, bytes):
        return data
    if isinstance(data, (bytearray, memoryview)):
        return bytes(data)
    if isinstance(data, str):
        # Protocol 0 pickles are 8-bit clean text; latin-1 maps each char
        # straight back to the byte it came from.
        return data.encode('latin-1')
    if hasattr(data, 'data'):
        # xmlrpc.client.Binary
        return bytes(data.data)
    raise TypeError("Can't unpickle from %s" % type(data).__name__)


##############################################################################
def loads(data):
    """Unpickle data written by either the Python 2 or Python 3 app.

    Python 2 byte strings are first decoded as UTF-8 (how the app stored
    non-ASCII text in them).  If that fails, for instance on binary state like
    datetime objects, we fall back to latin-1, which is what Python's own docs
    recommend for such pickles.

    @param  data  See _toBytes().
    @return obj   The unpickled object.
    """
    data = _toBytes(data)
    try:
        return _loadsPy2Strings(data)
    except Exception:
        # Python 2 on Windows wrote protocol 0 pickles to text-mode files, so
        # their newlines became CRLF.  Python 2 undid that when reading in
        # text mode; we read in binary mode, so undo it here.
        if b'\r\n' not in data:
            raise
        return _loadsPy2Strings(data.replace(b'\r\n', b'\n'))


##############################################################################
def _loadsPy2Strings(data):
    """Unpickle, decoding Python 2 byte strings as UTF-8 or else latin-1.

    @param  data  The pickle, as bytes.
    @return obj   The unpickled object.
    """
    try:
        return pickle.loads(data, encoding='utf-8')
    except Exception:
        return pickle.loads(data, encoding='latin-1')


##############################################################################
def load(f):
    """Like loads(), but reads from a file object.

    @param  f    A file object, ideally opened in binary mode.
    @return obj  The unpickled object.
    """
    return loads(f.read())


##############################################################################
def test_main():
    """OB_REDACT
    Self tests.

    >>> py2Proto0 = b"(dp0\\nS'name'\\np1\\nS'caf\\xc3\\xa9'\\np2\\ns."
    >>> loads(py2Proto0) == {'name': 'caf\\xe9'}
    True
    >>> loads(py2Proto0.decode('latin-1')) == {'name': 'caf\\xe9'}
    True
    >>> loads(py2Proto0.replace(b'\\n', b'\\r\\n')) == {'name': 'caf\\xe9'}
    True
    >>> loads(pickle.dumps({'a': [1, 2]}))
    {'a': [1, 2]}
    """
    import doctest
    doctest.testmod(verbose=True)


if __name__ == '__main__':
    test_main()
