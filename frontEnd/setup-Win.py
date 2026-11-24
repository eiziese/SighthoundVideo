#*****************************************************************************
#
# setup-Win.py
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

"""
Usage:
    ./run python frontEnd/setup-Win.py

Builds the Windows app with py2exe 0.13+ (Python 3).  py2exe 0.13 dropped the
distutils "setup.py py2exe" command in favor of py2exe.freeze(); any command
line arguments are ignored.
"""

import sys
import os

# PyOpenGL does a lot of delayed imports; importing the win32 platform module
# up front makes sure py2exe's module finder sees it.
if sys.platform == 'win32':
    try:
        from OpenGL.platform import win32  #PYCHECKER OK: unused import
    except (AttributeError, ImportError):
        pass

from appCommon.CommonStrings import kAppName, kOemName, kCopyrightYear
from appCommon.CommonStrings import kVersionString, kExeName


################################################################
# The manifest will be inserted as resource into the exe.  It asks for
# version 6 of the common controls (so wx gets themed controls) and declares
# the app DPI aware.  Python 3 links against the Universal CRT, so the old
# Microsoft.VC90.CRT side-by-side assembly is no longer referenced.
manifest_template = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0">
<assemblyIdentity
    version="5.0.0.0"
    processorArchitecture="%(arch)s"
    name="%(prog)s"
    type="win32"
/>
<description>%(prog)s Program</description>
<dependency>
    <dependentAssembly>
        <assemblyIdentity
            type="win32"
            name="Microsoft.Windows.Common-Controls"
            version="6.0.0.0"
            processorArchitecture="*"
            publicKeyToken="6595b64144ccf1df"
            language="*"
        />
    </dependentAssembly>
</dependency>
<application xmlns="urn:schemas-microsoft-com:asm.v3">
    <windowsSettings>
        <dpiAware xmlns="http://schemas.microsoft.com/SMI/2005/WindowsSettings">true</dpiAware>
    </windowsSettings>
</application>
</assembly>
'''

RT_MANIFEST = 24


################################################################


excludes = [
    # TODO: Don't know which of these are still needed; they were copied from
    # the VitaKit configuration...
    "matplotlib",
    "Gnuplot",
    "tkinter",
    "tcl",
    "xml.sax",
    "cv2",

    # I believe that we don't want to distribute this.  If I remember
    # correctly, it is released under GPL.  Developers might have this on
    # their system (like I did) because it's nice to use with ipython in
    # our development environment.  Not sure why it was getting pulled in.
    "pyreadline", "readline",

]

def generateExcludeList(versions):
    modules = [
        'core-string',
        'core-registry',
        'core-errorhandling',
        'core-profile',
        'core-libraryloader',
        'core-threadpool',
        'core-file',
        'core-processthread',
        'security-base',
        'core-localization',
        'core-sysinfo',
        'core-synch',
        'core-heap',
        'eventing-provider',
        'core-delayload',
        'core-com-midlproxystub',
        'core-psapi',
        'core-atoms',
        'core-sidebyside',
        'core-kernel32',
        'core-winrt-error',
        'core-shlwapi',
    ]
    res = []
    for version in versions:
        for module in modules:
            res = res + ['api-ms-win-' + module + '-l' + version + '.dll',
                    'api-ms-win-' + module + '-obsolete-l' + version + '.dll',
                    'api-ms-win-' + module + '-legacy-l' + version + '.dll']
    return res

dllexcludes = [
    # Don't know why this is here.  It was there from VitaKit.
    "w9xpopen.exe",

    # This gets pulled in when you're building on Vista, for some reason.
    # It causes problems if you try to run the built app on XP.
    "MSWSOCK.dll",

    # We're supposed to ship this wen building on Windows XP, but that will soon
    # be legacy and might not be necessary anymore. Hence for now we let it go.
    "IPHLPAPI.dll",

    # Stuff which started to get pulled in w/ py2exe 0.6.9 (Windows 8.1).
    # Caused execution to fail at least under Windows 7.
    "AVIFIL32.dll",
    "AVICAP32.dll",
    "CRYPT32.dll",
    "MSACM32.dll",
    "MSVFW32.dll",
    "SETUPAPI.dll",

    # More things that py2exe pulled, which caused failure to run under Server 2016
    "msimg32.dll",
    "oleacc.dll",
    "uxtheme.dll",

    'libopenblas.TXA6YQSD3GCQQC22GEQ54J2UDCXDXHWN.gfortran-win_amd64.dll',


] + generateExcludeList(["1-1-0", "1-1-1", "1-2-1", "1-1-2", "1-2-0", "2-1-0"])

includes  = [
    # PyOpenGL is completely missed because they do a lot of delayed imports
    # in their modules, so we specifically include them here...
    "OpenGL.GL.*",
    "OpenGL.wrapper.*",
    "OpenGL.converters.*",
    "OpenGL.latebind.*",
    "OpenGL.arrays.*",
    "OpenGL.platform.win32",
    "OpenGL.platform.baseplatform.*",
    # ImageSensor needs PIL.ImageOps
    "PIL.ImageOps",
    "multiprocessing.*",
    # We used to include these things in VitaKit, but I'm not sure why.  They
    # don't seem needed any more...
    #"functools",
    #"pydoc",
    #"pywintypes",
    #"shutil",
    #"win32con",
    #"win32file",
    #"distutils.ccompiler",
    #"distutils.sysconfig",
    #"distutils.version",
    #"distutils.msvccompiler",
    #"distutils.unixccompiler",
    #"Queue",
    #"sets",
]



################################################################
def _splitWildcardIncludes(names):
    """py2exe 0.13+ doesn't understand "pkg.*" includes.  Turn each of those
    into a package to include (py2exe's 'packages' option, which pulls in the
    package's direct submodules), or a plain include if it's just a module.

    @param  names     Module names, some ending in ".*".
    @return includes  Plain module names.
    @return packages  Package names.
    """
    import importlib.util
    plain, packages = [], []
    for name in names:
        if not name.endswith(".*"):
            plain.append(name)
            continue
        base = name[:-2]
        spec = importlib.util.find_spec(base)
        if spec is not None and spec.submodule_search_locations is not None:
            packages.append(base)
        else:
            plain.append(base)
    return plain, packages


################################################################
def _versionTuple(versionString):
    """Turn something like "7.0.7702" into the 4-part "7.0.7702.0" that
    Windows version resources want.
    """
    parts = [p for p in versionString.replace('-', '.').split('.') if p.isdigit()]
    parts = (parts + ['0', '0', '0', '0'])[:4]
    return '.'.join(parts)


################################################################
def main():
    import py2exe

    plainIncludes, packages = _splitWildcardIncludes(includes)

    svarch = os.getenv("SVARCH")
    processorArchitecture = "x86" if svarch == "i386" else "amd64"

    py2exe.freeze(
        windows=[{
            "script": "FrontEndLaunchpad.py",
            "dest_base": kExeName,
            "icon_resources": [(0, "icons/SmartVideoApp.ico")],
            "other_resources": [(RT_MANIFEST, 1,
                manifest_template % dict(prog=kExeName,
                                         arch=processorArchitecture))],
        }],
        options={
            "compressed": 1,
            "optimize": 1,
            # Keep everything as separate files next to the exe; our native
            # libraries are loaded with ctypes from that folder.
            "bundle_files": 3,
            "excludes": excludes,
            "includes": plainIncludes,
            "packages": packages,
            "dll_excludes": dllexcludes,
            # Relative to the obfuscation dir the Makefile runs us from;
            # SV_PY2EXE_DIST_DIR overrides it (handy for test builds).
            "dist_dir": os.getenv("SV_PY2EXE_DIST_DIR",
                os.path.join("..", "..", "..", "app-out", "frontEnd-Win")),
        },
        version_info={
            "version": _versionTuple(kVersionString),
            "description": kAppName,
            "company_name": kOemName,
            "copyright": kCopyrightYear,
            "product_name": kAppName,
        },
    )


if __name__ == '__main__':
    main()
