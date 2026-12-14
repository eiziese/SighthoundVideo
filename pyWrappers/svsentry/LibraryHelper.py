#! /usr/local/bin/python

# ----------------------------------------------------------------------
# Copyright (C) 2016 Sighthound, Inc. All rights reserved.
#
# The information and source code contained herein is the
# exclusive property of Sighthound, Inc. No part of this software
# may be used, reproduced, stored or distributed in any form,
# without explicit written authorization from Sighthound, Inc.
# ----------------------------------------------------------------------

"""
Module to hold the boilerplate associated with loading native libraries (so we don't need to copy
it all over the place)

It is now sufficient to say:

from libraryhelper import load_library
break_the_universe = load_library("solve_P_NP_library")

and an appropriate library will be found and loaded on this platform, if any can be found.
"""

import sys
import os
import platform
import ctypes

# Library file extensions for various platforms.
_libraryExtension = {
    'Darwin': '.dylib',
    'Linux': '.so',
    'Windows': '.dll'
}

# Library file extensions for various platforms.
_libraryPrefix = {
    'Darwin': 'lib',
    'Linux': 'lib',
    'Windows': 'lib'
}

def load_library(lib_name, lib_path=os.path.join(os.path.dirname( __file__ ), '..', 'lib')):
    lib_name = _libraryPrefix[platform.system()] + lib_name + _libraryExtension[platform.system()]
    if lib_path is not None:
        libPath = os.path.join(lib_path, lib_name)
        fullPath = os.path.abspath(os.path.expanduser(libPath))
    else:
        fullPath = lib_name
    try:
        return ctypes.cdll.LoadLibrary(fullPath)
    except Exception:
        print("Failed to load %s" % fullPath)
        raise
