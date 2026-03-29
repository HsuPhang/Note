# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['src\\mainWindow.py'],
    pathex=[],
    binaries=[
        ('C:\\Users\\sghrg\\miniconda3\\Library\\bin\\ffi.dll', '.'),
        ('C:\\Users\\sghrg\\miniconda3\\Library\\bin\\libbz2.dll', '.'),
        ('C:\\Users\\sghrg\\miniconda3\\Library\\bin\\liblzma.dll', '.'),
        ('C:\\Users\\sghrg\\miniconda3\\Library\\bin\\libmpdec-4.dll', '.'),
        ('C:\\Users\\sghrg\\miniconda3\\Library\\bin\\libcrypto-3-x64.dll', '.')
    ],
    datas=[('src/image', 'src/image'), ('src/font', 'src/font')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'unittest', 'email', 'urllib', 'xml', 'json', 'logging', 'pydoc', 'doctest', 'inspect', 'traceback', 'pdb', 'unittest', 'argparse', 'datetime', 'calendar', 'time', 'locale', 'functools', 'itertools', 'collections', 'operator', 'heapq', 'bisect', 'array', 'pickle', 'copy', 'gc', 'weakref', 'types', 'numbers', 'fractions', 'decimal', 'math', 'cmath', 'random', 'hashlib', 'hmac', 'secrets', 'os', 'io', 'fileinput', 'stat', 'pathlib', 'glob', 'fnmatch', 'linecache', 'shutil', 'tempfile', 'zipfile', 'tarfile', 'gzip', 'bz2', 'lzma', 'sqlite3', 'dbm', 'csv', 'configparser', 'tomli', 'xml', 'html', 'http', 'urllib', 'ftplib', 'poplib', 'imaplib', 'smtplib', 'telnetlib', 'socket', 'ssl', 'asyncio', 'concurrent', 'multiprocessing', 'threading', 'queue', 'select', 'selectors', 'subprocess', 'sys', 'trace', 'profile', 'cProfile', 'pstats', 'timeit', 'contextlib', 'abc', 'enum', 'dataclasses', 'typing', 'typing_extensions', 'zoneinfo', 'unicodedata', 'string', 're', 'difflib', 'textwrap', 'unicodedata', 'stringprep', 'readline', 'rlcompleter', 'atexit', 'tracemalloc', 'resource', 'gc', 'sysconfig', 'platform', 'posix', 'nt', 'os2', 'ce', 'posixpath', 'ntpath', 'macpath', 'genericpath', 'stat', 'filecmp', 'glob', 'fnmatch', 'linecache', 'shutil', 'tempfile', 'zipfile', 'tarfile', 'gzip', 'bz2', 'lzma', 'sqlite3', 'dbm', 'csv', 'configparser', 'tomli', 'xml', 'html', 'http', 'urllib', 'ftplib', 'poplib', 'imaplib', 'smtplib', 'telnetlib', 'socket', 'ssl', 'asyncio', 'concurrent', 'multiprocessing', 'threading', 'queue', 'select', 'selectors', 'subprocess'],
    noarchive=True,
    optimize=2,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='便签',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='src/image/stickies.png',
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='便签_final',
)
