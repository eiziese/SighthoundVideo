#!/usr/bin/env python

#*****************************************************************************
#
# FileCreationTime.py
#
#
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

import os
import sys

def fileCreationTime(path):
    """Return the file creation time

    NOTE: For *nix this will return last modification time. We also
    fall back to last modification time if creation time is not present.

    @parm    path        Path to the file
    @return  createTime  Time of file creation in seconds since epoch
    """
    if isinstance(path, bytes):
        path = path.decode('utf-8')

    # The file must exist
    if not os.path.exists(path):
        return -1

    if sys.platform == 'darwin':
        # Python 2 used the Carbon module here, which Python 3 doesn't have.
        # macOS reports the creation ("birth") time in os.stat().
        st = os.stat(path)
        birth = getattr(st, 'st_birthtime', 0)
        return int(birth) if birth else int(st.st_ctime)

    # Any other os
    return int(os.stat(path).st_ctime)


