# ##############################################################################
#
#  Copyright (C) 2018 Sighthound, Inc. All rights reserved.
#
#  The information and source code contained herein is the
#  exclusive property of Sighthound, Inc. No part of this software
#  may be used, reproduced, stored or distributed in any form,
#  without explicit written authorization from Sighthound, Inc.
#
# ##############################################################################

import sys
import os

from ctypes import CFUNCTYPE, c_int, c_void_p, POINTER
from ctypes import c_uint64, c_char_p, byref, c_float, Structure, c_bool

from vitaToolbox.loggingUtils.LoggingUtils import kLogLevelError, kLogLevelInfo
from vitaToolbox.loggingUtils.LoggingUtils import getStderrLogCB
from vitaToolbox.ctypesUtils.LoadLibrary import LoadLibrary
from vitaToolbox.ctypesUtils.CStr import c_utf8_p, fromCStr, LOGFUNC


_libName = 'sv-sio-wrapper'
_libSubdir = "bin" if sys.platform == "win32" else "lib"
_lib = LoadLibrary(None,_libName)




class Detections(Structure):
    pass

class Detection(Structure):
    pass

"""The frame data returned by the c library."""
Detection._fields_ = [
            ("category", c_char_p),
            ("classification", c_char_p),
            ("x", c_int),
            ("y", c_int),
            ("width", c_int),
            ("height", c_int),
            ("score", c_float),
            ("next", POINTER(Detection))]

Detections._fields_ = [
            ("id", c_int),
            ("detection", POINTER(Detection))]

##############################################################################
class SIOWrapper(object):
    def __init__(self, logger, modelDir, useGpu):
        # TODO: will have to be smarter around the path -- it won't be our normal library path
        #       and will have to be explicitly provided
        self._initialized = False
        self._lib = _lib
        self._lib.sioInitialize.argtypes = [LOGFUNC, c_utf8_p, c_bool]
        self._lib.sioInitialize.restype = c_int
        self._lib.sioAddInput.argtypes = [c_char_p, c_int, c_int]
        self._lib.sioAddInput.restype = c_int
        self._lib.sioGetOutput.argtypes = [c_int]
        self._lib.sioGetOutput.restype = POINTER(Detections)
        self._lib.sioReleaseOutput.argtypes = [POINTER(Detections)]
        self._lib.sioFinalize.argtypes = []

        self._logger = logger
        self._modelDir = modelDir
        self._useGpu = useGpu

    def __del__(self):
        if self._initialized:
            self._lib.sioFinalize()

    def init(self):
        if not self._initialized:
            self._logger.debug("Initializing SIO!")
            retval = self._lib.sioInitialize(self._logger.getCLogFn(), self._modelDir, self._useGpu)
            if retval >= 0:
                self._logger.debug("Initializing SIO - done!")
                self._initialized = True
            else:
                self._logger.error("Initializing SIO - failure!")

        return self._initialized

    def addInput(self, frame, w, h):
        return self._lib.sioAddInput(frame, w, h)

    def getOutput(self, block=False):
        detections = []
        firstDetection = self._lib.sioGetOutput(1 if block else 0)
        if firstDetection:
            id = firstDetection.contents.id
            ptr = firstDetection.contents.detection
        else:
            ptr = None

        m = 0
        while ptr:
            m += 1
            d = ptr.contents
            detections.append({"type":fromCStr(d.category),
                               "class":fromCStr(d.classification),
                               "boundingBox": {
                                    "x":d.x,
                                    "y":d.y,
                                    "width":d.width,
                                    "height":d.height },
                              "score":d.score })
            ptr = d.next

        self._lib.sioReleaseOutput(firstDetection)
        return id, { "objects":detections }
