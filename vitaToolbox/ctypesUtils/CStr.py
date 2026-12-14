#! /usr/local/bin/python

#*****************************************************************************
#
# CStr.py
#   Helpers for passing strings across the ctypes boundary under Python 3.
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
Under Python 2, a native str was a byte string and could be handed straight
to a ctypes c_char_p.  Under Python 3, c_char_p only accepts bytes, and
strings coming back from C (return values, struct fields, callback args)
arrive as bytes.  The helpers here keep that conversion in one place.

All of our native libraries expect UTF-8 for char* strings.
"""

import ctypes


_kEncoding = 'utf-8'


##############################################################################
def toCStr(value):
    """Convert a Python value to something c_char_p accepts.

    @param  value  str (encoded as UTF-8).  Anything else (bytes, None, an
                   integer address, a ctypes object) is returned unchanged so
                   that c_char_p can deal with it as it always has.
    @return b      UTF-8 bytes, or value unchanged.
    """
    if isinstance(value, str):
        return value.encode(_kEncoding)
    return value


##############################################################################
def fromCStr(value):
    """Convert a char* value that came back from C into a Python str.

    @param  value  bytes (as ctypes returns for c_char_p), str, None, or a
                   c_char_p instance (as callbacks declared with c_utf8_p
                   receive).
    @return s      A str, or None.
    """
    if isinstance(value, ctypes.c_char_p):
        value = value.value
    if value is None or isinstance(value, str):
        return value
    return bytes(value).decode(_kEncoding, 'replace')


##############################################################################
class c_utf8_p(ctypes.c_char_p):
    """A c_char_p for use in argtypes that also accepts str.

    str arguments are encoded as UTF-8.  Do not use this as a restype: ctypes
    does not auto-convert results for subclasses of simple types.  Use plain
    c_char_p and fromCStr() for results instead.
    """
    @classmethod
    def from_param(cls, value):
        return ctypes.c_char_p.from_param(toCStr(value))


##############################################################################
def makeCStrArray(values):
    """Build a NULL-terminated (c_char_p * (n+1)) array from a list of str.

    @param  values  A list of str/bytes.
    @return arr     A ctypes array.  The caller must keep it alive for as
                    long as C uses it.
    """
    arr = (ctypes.c_char_p * (len(values) + 1))()
    for i, value in enumerate(values):
        arr[i] = toCStr(value)
    arr[len(values)] = None
    return arr


##############################################################################
def wrapLogFn(logFn):
    """Adapt a Python log function (level, str) for a (c_int, c_char_p) callback.

    ctypes passes the message as bytes under Python 3; this decodes it so the
    Python logger gets text rather than "b'...'".

    @param  logFn  A function taking (level, msg).
    @return fn     A function taking (level, msgBytes).
    """
    def _logFn(level, msg):
        logFn(level, fromCStr(msg))
    return _logFn


# The signature every native library uses for its log callback:
#   void (*)(int level, const char* msg)
# Using c_utf8_p (rather than c_char_p) lets Python code call a LOGFUNC object
# directly with a str message, as the Python 2 code did.
LOGFUNC = ctypes.CFUNCTYPE(None, ctypes.c_int, c_utf8_p)


##############################################################################
def makeCLogFn(logFn):
    """Wrap a Python (level, str) log function as a LOGFUNC for ctypes.

    The caller must keep the returned object alive for as long as C may
    call it.

    @param  logFn  A function taking (level, msg).
    @return cFn    A LOGFUNC instance.
    """
    return LOGFUNC(wrapLogFn(logFn))
