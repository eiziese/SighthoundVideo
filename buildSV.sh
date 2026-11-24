#!/bin/bash

function buildCMakeProject()
{
  local proj=$1
  local projname=`basename $proj`
  echo "Building $projname from $proj into $SVINSTALLDIR"
  shift 1
  rm -rf $TMPDIR/$projname/.build
  mkdir -p $TMPDIR/$projname/.build
  pushd $TMPDIR/$projname/.build

  if [ `uname` = "Darwin" ]; then
    echo "Building $proj for Mac"
    cmake -DCMAKE_INSTALL_PREFIX=$SVINSTALLDIR -DCMAKE_OSX_ARCHITECTURES=x86_64 $@ $proj
	  if [ $? -ne 0 ]; then
        echo "Failed to build $proj (cmake)"
        exit -1
    fi
    make VERBOSE=1 install
	  if [ $? -ne 0 ]; then
        echo "Failed to build $proj (make)"
        exit -1
    fi
  else
    echo "Building $proj for Windows"
    cmake -DCMAKE_INSTALL_PREFIX=$SVINSTALLDIR -G "Ninja" $@ $proj
	  if [ $? -ne 0 ]; then
        echo "Failed to build $proj (cmake)"
        exit -1
    fi
    ninja install
	  if [ $? -ne 0 ]; then
        echo "Failed to build $proj (ninja)"
        exit -1
    fi
  fi
  echo "Building $projname from $proj into $SVINSTALLDIR - done"
  popd
}


SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"

if [ `uname` = "Darwin" ]; then
  OS="mac"
else
  OS="win"
fi

cd $SCRIPT_DIR

if [ -z $TMPDIR ]; then
    TMPDIR=/tmp/svbuild/$OS
fi

# Extract the source
# Only the native libraries come from a bundle now.  tools.tgz holds the old
# Python 2.7 runtime and is no longer used.
for value in libs
do
  rm -rf $TMPDIR/$value
  mkdir -p $TMPDIR/$value
  tar xvzf $SCRIPT_DIR/$OS/$value.tgz -C $TMPDIR/$value
done



# Tell the build where Python is
# Build with a regular Python 3.11 install in a virtual environment, with the
# packages from requirements.txt.  Set SV_PYTHON to pick the interpreter;
# otherwise we look for the Windows "py" launcher, then python3.11, python3.
if [ -z "$SV_PYTHON" ]; then
  if command -v py >/dev/null 2>&1; then
    SV_PYTHON="py -3.11"
  elif command -v python3.11 >/dev/null 2>&1; then
    SV_PYTHON=python3.11
  else
    SV_PYTHON=python3
  fi
fi
export SVPYTHONROOT=$TMPDIR/venv
rm -rf $SVPYTHONROOT
$SV_PYTHON -m venv $SVPYTHONROOT
if [ $? -ne 0 ]; then
  echo "Failed to create a Python virtual environment with '$SV_PYTHON'"
  exit -1
fi

if [ `uname` = "Darwin" ]; then
	chmod +x $SCRIPT_DIR/scripts/*
	# Setup minimum OS version
	export MACOSX_DEPLOYMENT_TARGET="10.11"
	# Update PATH
	export PATH=$SVPYTHONROOT/bin:$PATH
	# Skip notarization by default; look at ./scripts/notarizeMacosApp.sh to understand how to set it up
	export SV_SKIP_NOTARIZATION=1
else
	# Update PATH
	export PATH=$SVPYTHONROOT/Scripts:$PATH
fi
unset PYTHONPATH

python -m pip install --upgrade pip
python -m pip install -r $SCRIPT_DIR/requirements.txt
if [ $? -ne 0 ]; then
  echo "Failed to install Python packages from requirements.txt"
  exit -1
fi

# Tell the build where all the binary dependencies are
export SV3RDPARTYDIR=$TMPDIR/libs
echo "SV3RDPARTYDIR=$SV3RDPARTYDIR"
# Target architecture
export SVARCH=x86_64
# Where to place build product
export SVINSTALLDIR=$TMPDIR/install
export SVINSTALLDIR_NATIVE=$TMPDIR/install
rm -rf $SVINSTALLDIR
mkdir -p $SVINSTALLDIR
# Where to place temporary build files
export SVBUILDDIR=$TMPDIR/build

# We may not have git history to determine the revision
# This variable is important for service start and configuration:
# it gets baked into shlaunch, and depending on the value decision
# pertaining to service configuration are being taken.
# It is recommended to at least increment this for each public release
export SV_BUILD_REVISION=12345


buildCMakeProject $SCRIPT_DIR/launch
buildCMakeProject $SCRIPT_DIR/xnat -DCONAN_INCLUDE_DIRS_MINIUPNPC=$SV3RDPARTYDIR/include \
										-DCONAN_INCLUDE_DIRS_LIBNATPMP=$SV3RDPARTYDIR/include \
										-DCONAN_LIB_DIRS_MINIUPNPC=$SV3RDPARTYDIR/lib \
										-DCONAN_LIB_DIRS_LIBNATPMP=$SV3RDPARTYDIR/lib \
										-DCONAN_LIBS_MINIUPNPC=miniupnpc \
										-DCONAN_LIBS_LIBNATPMP=natpmp

buildCMakeProject $SCRIPT_DIR/backEnd/triggers
if [ `uname` = "Darwin" ]; then
  buildCMakeProject $SCRIPT_DIR/vitaToolbox/path
fi


echo "Building final SV project"
echo ">>>>> PATH=$PATH"
echo ">>>>> PYTHON=`which python`"
export SHELL=/bin/bash
cd $SCRIPT_DIR
make
if [ $? -ne 0 ]; then
	echo "Failed to build SV package"
	exit -1
fi
