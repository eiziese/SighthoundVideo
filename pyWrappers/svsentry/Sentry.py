#! /usr/local/bin/python

# ----------------------------------------------------------------------
# Copyright (C) 2016 Sighthound, Inc. All rights reserved.
#
# The information and source code contained herein is the
# exclusive property of Sighthound, Inc. No part of this software
# may be used, reproduced, stored or distributed in any form,
# without explicit written authorization from Sighthound, Inc.
# ----------------------------------------------------------------------


# Python imports...
from ctypes import CFUNCTYPE, POINTER, Structure
from ctypes import cast, c_int, c_void_p, c_char_p, c_uint64, c_uint32, c_ubyte

# Common 3rd-party imports...
#   None for now...

# Toolbox imports...
#   None for now...

# Local imports...
from .LibraryHelper import load_library as _load_library
from vitaToolbox.ctypesUtils.CStr import c_utf8_p, fromCStr


##############################################################################
class Bbox_py(Structure):
    """A bounding box. Normally used to represent the area a detected object
    resides in.

    The fields should be interpreted as the top left point the bottom right
    point of this bounding box, (x1, y1) and (x2, y2), respectfully.
    """
    _fields_ = [
        ("x1", c_int),
        ("y1", c_int),
        ("x2", c_int),
        ("y2", c_int),
    ]

# A ctypes compatible `unsigned char*` C/C++ type...
_c_ubyte_p = POINTER(c_ubyte)

# The callback function types for ObjectCollector...
AddObjectHandlerFuncType = CFUNCTYPE(c_int, c_uint64, c_char_p)
AddFrameHandlerFuncType = CFUNCTYPE(None, c_int, c_uint32, c_uint64, Bbox_py, c_char_p)
FrameDoneHandlerFuncType = CFUNCTYPE(None, c_uint64, c_uint32)

# This will hold the sentry library itself...
_sentry_lib = None

# sv::sentry::VideoPipeline related functions...
_initVideoPipeline_c = None
_freeVideoPipeline_c = None
_getFinishedTimestamp_c = None
_getFinishedFrameNum_c = None
_processRGBFrame_c = None
_flush_c = None

# sv::sentry::ObjectCollector related functions...
_initObjectCollector_c = None
_freeObjectCollector_c = None
_get_finishedTimestamp_c = None
_get_finishedFrameNum_c = None
_set_finishedTimestamp_c = None
_set_finishedFrameNum_c = None


# Our interface to the DLL is public; tell the obfuscator.
'''NOOB_IDS
x1 y1 x2 y2

new_py_sv_sentry_ObjectCollector
delete_py_sv_sentry_ObjectCollector

get_finishedTimestamp_py_sv_sentry_ObjectCollector
get_finishedFrameNum_py_sv_sentry_ObjectCollector
set_finishedTimestamp_py_sv_sentry_ObjectCollector
set_finishedFrameNum_py_sv_sentry_ObjectCollector

new_py_sv_sentry_VideoPipeline
delete_py_sv_sentry_VideoPipeline
getFinishedTimestamp_py_sv_sentry_VideoPipeline
getFinishedFrameNum_py_sv_sentry_VideoPipeline
processRGBFrame_py_sv_sentry_VideoPipeline
flush_py_sv_sentry_VideoPipeline
'''


##############################################################################
def loadSentry(libLoaderCallback, libPath):
    """Loads the Sentry DLL.

    @param libPath  Path to the sentry dll binary file as a string.

    NOTE:   If this function has already been called once, further calls to it
            will do nothing (i.e. a no-op).
    """

    # Sentry lib containing VideoPipeline and ObjectCollector functions...
    global _sentry_lib

    # VideoPipeline functions...
    global _initVideoPipeline_c
    global _freeVideoPipeline_c
    global _getFinishedTimestamp_c
    global _getFinishedFrameNum_c
    global _processRGBFrame_c
    global _flush_c

    # ObjectCollector functions...
    global _initObjectCollector_c
    global _freeObjectCollector_c
    global _get_finishedTimestamp_c
    global _get_finishedFrameNum_c
    global _set_finishedTimestamp_c
    global _set_finishedFrameNum_c

    # Do nothing if we've already loaded the library...
    if _sentry_lib is not None:
        return

    # Load the shared library.
    if libLoaderCallback is not None:
        _sentry_lib = libLoaderCallback(libPath, "sentry")
    else:
        _sentry_lib = _load_library("sentry", libPath)

    # Load all of the ObjectCollector functions...
    _initObjectCollector_c = _sentry_lib.new_py_sv_sentry_ObjectCollector
    _initObjectCollector_c.restype = c_void_p
    _initObjectCollector_c.argtypes = [
        AddObjectHandlerFuncType,
        AddFrameHandlerFuncType,
        FrameDoneHandlerFuncType
    ]

    _freeObjectCollector_c = _sentry_lib.delete_py_sv_sentry_ObjectCollector
    _freeObjectCollector_c.restype = None
    _freeObjectCollector_c.argtypes = [
        c_void_p,
    ]

    _get_finishedTimestamp_c = _sentry_lib.get_finishedTimestamp_py_sv_sentry_ObjectCollector
    _get_finishedTimestamp_c.restype = c_uint64
    _get_finishedTimestamp_c.argtypes = [
        c_void_p,
    ]

    _get_finishedFrameNum_c = _sentry_lib.get_finishedFrameNum_py_sv_sentry_ObjectCollector
    _get_finishedFrameNum_c.restype = c_uint32
    _get_finishedFrameNum_c.argtypes = [
        c_void_p,
    ]

    _set_finishedTimestamp_c = _sentry_lib.set_finishedTimestamp_py_sv_sentry_ObjectCollector
    _set_finishedTimestamp_c.restype = None
    _set_finishedTimestamp_c.argtypes = [
        c_void_p,
        c_uint64,
    ]

    _set_finishedFrameNum_c = _sentry_lib.set_finishedFrameNum_py_sv_sentry_ObjectCollector
    _set_finishedFrameNum_c.restype = None
    _set_finishedFrameNum_c.argtypes = [
        c_void_p,
        c_uint32,
    ]

    # Load all of the VideoPipeline functions...
    _initVideoPipeline_c = _sentry_lib.new_py_sv_sentry_VideoPipeline
    _initVideoPipeline_c.restype = c_void_p
    _initVideoPipeline_c.argtypes = [
        c_void_p,
        c_utf8_p,
    ]

    _freeVideoPipeline_c = _sentry_lib.delete_py_sv_sentry_VideoPipeline
    _freeVideoPipeline_c.restype = None
    _freeVideoPipeline_c.argtypes = [
        c_void_p,
    ]

    _getFinishedTimestamp_c = _sentry_lib.getFinishedTimestamp_py_sv_sentry_VideoPipeline
    _getFinishedTimestamp_c.restype = c_uint64
    _getFinishedTimestamp_c.argtypes = [
        c_void_p,
    ]

    _getFinishedFrameNum_c = _sentry_lib.getFinishedFrameNum_py_sv_sentry_VideoPipeline
    _getFinishedFrameNum_c.restype = c_uint32
    _getFinishedFrameNum_c.argtypes = [
        c_void_p,
    ]

    _processRGBFrame_c = _sentry_lib.processRGBFrame_py_sv_sentry_VideoPipeline
    _processRGBFrame_c.restype = None
    _processRGBFrame_c.argtypes = [
        c_void_p,
        _c_ubyte_p,
        c_int,
        c_int,
        c_uint64,
    ]

    _flush_c = _sentry_lib.flush_py_sv_sentry_VideoPipeline
    _flush_c.restype = None
    _flush_c.argtypes = [
        c_void_p,
    ]


# Constants...

# Default filepath to the pipeline config file; taken directly from native
# sv::sentry::VideoPipeline::VideoPipeline constructor default argument string.
kDefaultPipelineConfigFile = "config/pipeline.yaml"


##############################################################################
class ObjectCollector (object):
    """Python interface to the sv::sentry::ObjectCollector C++ class.
    """

    ##################################################
    def __init__(self):
        """Initializes and manages an ObjectCollector C++ instance.
        """
        super(ObjectCollector, self).__init__()

        # Create and store our callbacks for the virtual methods in the C++
        # instance of ObjectCollector.
        self._addObjectCallbackCInstance = AddObjectHandlerFuncType(self._addObject)
        self._addFrameCallbackCInstance = AddFrameHandlerFuncType(self._addFrame)
        self._frameDoneCallbackCInstance = FrameDoneHandlerFuncType(self._completeFrame)

        # Initialize and store the pointer to the ObjectCollector C++ instance
        # as a void pointer for compatibility with ctypes.
        self._c_handler = _initObjectCollector_c(
            self._addObjectCallbackCInstance,
            self._addFrameCallbackCInstance,
            self._frameDoneCallbackCInstance
        )


    ##################################################
    def __del__(self):
        """Cleans up and deletes the ObjectCollector instance when we are
        garbage collected.
        """
        _freeObjectCollector_c(self._c_handler)
        self._c_handler = None
        self._addObjectCallbackCInstance = None
        self._addFrameCallbackCInstance = None
        self._frameDoneCallbackCInstance = None


    ##################################################
    @property
    def _as_parameter_(self):
        """Special ctypes getter method for passing this python object as a
        parameter to CFUNCTION C/C++ functions directly.

        NOTE:   You should not call this function directly. The objects created
                by the ctypes package are the only objects that should be using
                this property.

        @return c_handler The handle to our ObjectCollector C++ instance as a
                          ctypes void pointer.
        """
        return self._c_handler


    ##################################################
    @property
    def finishedTimestamp(self):
        """Get the timestamp of the most recently processed frame.

        @return ms The time offset from the beggining of the source video where
                   the completed frame originated in milliseconds.
        """
        return _get_finishedTimestamp_c(self._c_handler)


    ##################################################
    @finishedTimestamp.setter
    def finishedTimestamp(self, msTimestamp):
        """Set the timestamp of the most recently processed frame.

        NOTE:  You should _not_ call this method. It is exposed to be consistent
               with the public member of the native ObjectCollector C++ instance
               that we interface. The native member is public so that a
               containing class can update and expose this value through
               getter methods.

        @param msTimestamp The time offset from the beggining of the source
                           video where the completed frame originated in
                           milliseconds.
        """
        _set_finishedTimestamp_c(self._c_handler, c_uint64(msTimestamp))


    ##################################################
    @property
    def finishedFrameNum(self):
        """Get the number of the most recently processed frame.

        @return frameNum The number of the frame.
        """
        return _get_finishedFrameNum_c(self._c_handler)


    ##################################################
    @finishedFrameNum.setter
    def finishedFrameNum(self, frameNumber):
        """Set the number of the most recently processed frame.

        NOTE:  You should _not_ call this method. It is exposed to be consistent
               with the public member of the native ObjectCollector C++ instance
               that we interface. The native member is public so that a
               containing class can update and expose this value through
               getter methods.

        @param frameNum The number of the frame.
        """
        _set_finishedFrameNum_c(self._c_handler, c_uint32(frameNumber))


    ##################################################
    def addObject(self, msTimestamp, objectType):
        """Add a new object to the database.

        NOTE:   This method is _not_ implemented and will raise a
                `NotImplementedError` exception if it is called. This method
                is meant to be overloaded and implemented by a subclass of this
                class.

        IMPLEMENTATION NOTE:    The `_addObject` private method calls this
                                public method. `_addObject` is a callback
                                function to native C/C++ code and should not
                                be overloaded unless you know exactly what
                                you are doing.

        @param msTimestamp  The time the object first came into view.
        @param objectType   The type of this object, like 'person' or 'object'.

        @return objId       The id for this object assigned by the database
        """
        raise NotImplementedError(
            "The `ObjectCollector.addObject` method _must_ be overloaded by a "
            "subclass."
        )
        return -1


    ##################################################
    def addFrame(self, objectId, frameNumber, msTimestamp, bbox, objectType):
        """Add a new frame of data.

        NOTE:   This method is _not_ implemented and will raise a
                `NotImplementedError` exception if it is called. This method
                is meant to be overloaded and implemented by a subclass of this
                class.

        IMPLEMENTATION NOTE:    The `_addFrame` private method calls this
                                public method. `_addFrame` is a callback
                                function to native C/C++ code and should not
                                be overloaded unless you know exactly what
                                you are doing.

        @param  objectId    The id of the object in the database.
        @param  frameNumber The number of the frame to add.
        @param  msTimestamp The time in ms that matches frame.
        @param  bbox        A bounding box for the object at the given frame.
        @param  objectType  The object's type; passed here for speed--
                            this should match the type used for addObject().
        """
        raise NotImplementedError(
            "The `ObjectCollector.addFrame` method _must_ be overloaded by a "
            "subclass."
        )

    ##################################################
    def frameCompleted(self, msTimestamp, frameNum):
        """Notify the client frame processing had been completed

        @param  msTimestamp Timestamp as was passed to VideoPipeline
        @param  frameNumber The number of the frame to add.
        """
        raise NotImplementedError(
            "The `ObjectCollector.frameCompleted` method _must_ be overloaded by a "
            "subclass."
        )


    ##################################################
    def _addObject(self, msTimestamp, objectType):
        """Add a new object to the database.

        IMPLEMENTATION NOTE:
            This is a callback function to native C/C++ code and should not
            be overloaded unless you know exactly what you are doing. The
            `_addObject` private method calls the public method `addObject`,
            which is intended to be overloaded by a subclass to safely allow
            this capability to the user. If we did not do this, we could run
            into potential crashes from native code, or the ctypes function that
            wraps this method as a callback will not be accepted by the native
            code.

        @param msTimestamp  The time the object first came into view.
        @param objectType   The type of this object, like 'person' or 'object'.

        @return objId       The id for this object assigned by the database
        """
        return self.addObject(msTimestamp, fromCStr(objectType))


    ##################################################
    def _addFrame(self, objectId, frameNumber, msTimestamp, bbox, objectType):
        """Add a new frame of data.

        IMPLEMENTATION NOTE:
            This is a callback function to native C/C++ code and should not
            be overloaded unless you know exactly what you are doing. The
            `_addFrame` private method calls the public method `addFrame`,
            which is intended to be overloaded by a subclass to safely allow
            this capability to the user. If we did not do this, we could run
            into potential crashes from native code, or the ctypes function that
            wraps this method as a callback will not be accepted by the native
            code.

        @param  objectId    The id of the object in the database.
        @param  frameNumber The number of the frame to add.
        @param  msTimestamp The time in ms that matches frame.
        @param  bbox        A bounding box for the object at the given frame.
        @param  objectType  The object's type; passed here for speed--
                            this should match the type used for addObject().
        """
        self.addFrame(
            objectId, frameNumber, msTimestamp,
            (
                bbox.x1, bbox.y1,
                bbox.x2, bbox.y2,
            ),
            fromCStr(objectType),
        )

    ##################################################
    def _completeFrame(self, msTimestamp, frameNum):
        """Notification that a frame is done
        """
        self.frameCompleted(msTimestamp, frameNum)



##############################################################################
class VideoPipeline (object):
    """Python interface to the sv::sentry::VideoPipeline C++ class.
    """
    _NUM_FRAMES_TO_DISPLAY_WARNING = 300

    ##################################################
    def __init__(self, objectCollector, pipelineConfigFile=kDefaultPipelineConfigFile):
        """Initializes and manages a VideoPipeline C++ instance.

        @param objectCollector      an ObjectCollector instance which will
                                    receive events from this pipeline.
        @param pipelineConfigFile   (optional) A configuration file that defines
                                    this pipeline.
        """
        super(VideoPipeline, self).__init__()

        self._objectCollector = objectCollector
        self._pipelineConfigFile = pipelineConfigFile

        # Initialize and store the pointer to the VideoPipeline C++ instance
        # as a void pointer for compatibility with ctypes.
        self._c_handler = _initVideoPipeline_c(
            objectCollector,
            pipelineConfigFile,
        )

        # We _must_ keep a reference to the image frames passed in for
        # processing because the native C/C++ code does not manage reference
        # incrementing/decrementing of native python objects *_yet_*. This is a
        # nice and handy feature that we want, but the method of handling this
        # in python was faster to code up right away and is efficiently handled.
        # Please see `self._releaseFinishedFrames` for more details. If we did not keep
        # a reference to these frames, their memory could be collected and freed
        # by the garbage collector, resulting in potential crashes in the native
        # code.
        self._frames = []


    ##################################################
    def __del__(self):
        """Cleans up and deletes the VideoPipeline instance when we are
        garbage collected.
        """
        _freeVideoPipeline_c(self)
        self._c_handler = None

        # Remember to release ALL of the frames. We technically don't need to
        # do this, since this object is being destroyed. We do it here for
        # clarity and out of paranoia. :)
        self._frames = None


    ##################################################
    @property
    def _as_parameter_(self):
        """Special ctypes getter method for passing this python object as a
        parameter to CFUNCTION C/C++ functions directly.

        NOTE:   You should not call this function directly. The objects created
                by the ctypes package are the only objects that should be using
                this property.

        @return c_handler The handle to our VideoPipeline C++ instance as a
                          ctypes void pointer.
        """
        return self._c_handler


    ##################################################
    @property
    def objectCollector(self):
        """The original object collector that was initialized with this
        pipeline.

        NOTE:   This is a private method in the native VideoPipeline code. It is
                exposed here as a property for the user to directly have access
                to their subclassed instance in case they added extra/new
                methods, and as a convenience factor so that an explicit
                reference to the object collector is not needed.

        IMPLEMENTATION NOTE:
            This method _must_ _not_ be overloaded. The native pipeline directly
            accesses/uses the native object collector instance. The interface
            of this class tries to adhere to the native interface as closely
            as possible for readibility and consistency.

        @return objectCollector The ObjectCollector python instance.
        """
        return self._objectCollector


    ##################################################
    def getFinishedTimestamp(self):
        """Get the timestamp of the frame number returned by
        getFinishedFrameNum().

        @return  timestamp  The timestamp in milliseconds.
        """
        self._releaseFinishedFrames()
        return _getFinishedTimestamp_c(self)


    ##################################################
    def getFinishedFrameNum(self):
        """Get the frame number of the last frame the pipeline finished
        processing.

        @return  frameNum  The frame number.
        """
        self._releaseFinishedFrames()
        return _getFinishedFrameNum_c(self)


    ##################################################
    def processClipFrame(self, frame, msTimestamp):
        """Pushes the given frame into the pipeline, while also maintaining a
        reference to it for the druation of processing needed by the pipeline.

        @param frame        The image frame as a ClipFrame instance.
        @param msTimestamp  The timestamp in milliseconds.
        """
        # Get a ctypes pointer compatible with the unsigned char* c/c++ pointer
        # type...
        imgBuffer = cast(frame.buffer, _c_ubyte_p)

        # Keep a reference to the frame while its being processed so that our
        # ctypes pointer doesn't suddenly point to a freed memory space.
        self._frames.append(((frame, imgBuffer), msTimestamp))

        # Now process the frame...
        self.processFrameUnsafe(imgBuffer, frame.width, frame.height, msTimestamp)


    ##################################################
    def processFrameUnsafe(self, imgBuffer, width, height, msTimestamp):
        """Pushes the given frame into the pipeline.

        NOTE:   This method is declared "Unsafe" because it does _NOT_ hold a
                reference to the buffer that is passed in. This method assumes
                you are holding a reference to the image buffer for the duration
                of processing in the pipeline.

        @param imgBuffer    The image data as a c_ubyte pointer. The buffer is
                            assumed to be an RGB image with 3 bytes per pixel.
        @param width        Width of the image.
        @param height       Height of the image.
        @param msTimestamp  The time offset from the beggining of the source
                            video where the completed frame originated in
                            milliseconds.
        """
        _processRGBFrame_c(
            self, imgBuffer, width, height, c_uint64(msTimestamp)
        )
        self._releaseFinishedFrames()


    ##################################################
    def flush(self):
        _flush_c(self)


    ##################################################
    def _releaseFinishedFrames(self):
        """Handles the release of frames that the pipeline has finished
        processing.

        This should be called periodically since this form of memory management
        for the frames is poll-based.  We just release the frames that have a
        timestamp that is lower than the current finished timestamp of the last
        completed frame in the pipeline.
        """
        finishedMs = _getFinishedTimestamp_c(self)
        deleted = 0
        msTimestamp = -1

        while (self._frames is not None) and (len(self._frames) > 0):
            ((_, _), msTimestamp) = self._frames[0]
            if finishedMs >= msTimestamp:
                del self._frames[0]
                deleted += 1
            else:
                break

        if len(self._frames) > self._NUM_FRAMES_TO_DISPLAY_WARNING:
            print((
                "Warning! Possible memory leak, or very slow image processing detected! "
                "msTimestamp of the oldest frame still held in memory: '%s ms', "
                "msTimestamp of the most recent completed frame: '%s ms', "
                "current number of frames held in memory: '%s frames'."
                % (
                    msTimestamp, finishedMs, len(self._frames),
                )
            ))

