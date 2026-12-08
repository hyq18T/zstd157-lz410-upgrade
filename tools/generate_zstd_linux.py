import sys
import os
import shutil
from pathlib import Path

base = Path(__file__).resolve().parents[1]
zstd_src = Path(
    os.environ.get("ZSTD_SRC", base.parent / "upstream" / "zstd-1.6.0")
).resolve()
project_root = base / "zstd-upgrade"
zstd_src_text = str(zstd_src)
project_root_text = str(project_root)

sys.path.insert(0, zstd_src_text + "/contrib/freestanding_lib")

import freestanding

linux_root = project_root_text + "/gen"
shutil.rmtree(linux_root, ignore_errors=True)

args = [
    "--zstd-deps",
    zstd_src_text + "/contrib/linux-kernel/zstd_deps.h",
    "--mem",
    zstd_src_text + "/contrib/linux-kernel/mem.h",
    "--source-lib",
    zstd_src_text + "/lib",
    "--output-lib",
    linux_root + "/lib/zstd",
    "--xxhash",
    "<linux/xxhash.h>",
    "--xxh64-state",
    "struct xxh64_state",
    "--xxh64-prefix",
    "xxh64",
    "--rewrite-include",
    "<limits\\.h>=<linux/limits.h>",
    "--rewrite-include",
    "<stddef\\.h>=<linux/types.h>",
    "--rewrite-include",
    "<linux/unaligned\\.h>=<asm/unaligned.h>",
    "--rewrite-include",
    '"../zstd.h"=<linux/zstd.h>',
    "--rewrite-include",
    '"(\\.\\./)?zstd_errors.h"=<linux/zstd_errors.h>',
    "--sed",
    "s,/\\*\\*\\*,/* *,g",
    "--sed",
    "s,/\\*\\*,/*,g",
    "--spdx",
    "-D",
    "ZSTD_NO_INTRINSICS",
    "-D",
    "ZSTD_NO_UNUSED_FUNCTIONS",
    "-D",
    "ZSTD_LEGACY_SUPPORT=0",
    "-D",
    "ZSTD_STATIC_LINKING_ONLY",
    "-D",
    "FSE_STATIC_LINKING_ONLY",
    "-D",
    "XXH_STATIC_LINKING_ONLY",
    "-D",
    "__GNUC__",
    "-D",
    "__linux__=1",
    "-D",
    "STATIC_BMI2=0",
    "-D",
    "ZSTD_ADDRESS_SANITIZER=0",
    "-D",
    "ZSTD_MEMORY_SANITIZER=0",
    "-D",
    "ZSTD_DATAFLOW_SANITIZER=0",
    "-D",
    "ZSTD_COMPRESS_HEAPMODE=1",
    "-U",
    "NO_PREFETCH",
    "-U",
    "__cplusplus",
    "-U",
    "ZSTD_DLL_EXPORT",
    "-U",
    "ZSTD_DLL_IMPORT",
    "-U",
    "__ICCARM__",
    "-U",
    "ZSTD_MULTITHREAD",
    "-U",
    "_MSC_VER",
    "-U",
    "_WIN32",
    "-R",
    "ZSTDLIB_VISIBLE=",
    "-R",
    "ZSTDERRORLIB_VISIBLE=",
    "-R",
    "ZSTD_FALLTHROUGH=fallthrough",
    "-D",
    "ZSTD_HAVE_WEAK_SYMBOLS=0",
    "-D",
    "ZSTD_TRACE=0",
    "-D",
    "ZSTD_NO_TRACE",
    "-D",
    "ZSTD_DISABLE_ASM",
    "-D",
    "ZSTD_LINUX_KERNEL",
]

freestanding.main("freestanding.py", args)

lib_root = linux_root + "/lib/zstd"
xxhash_path = project_root / "lib/zstd/common/xxhash.c"
xxhash_patch = xxhash_path.read_bytes() if xxhash_path.exists() else None
os.remove(lib_root + "/decompress/huf_decompress_amd64.S")
shutil.rmtree(project_root_text + "/lib", ignore_errors=True)
shutil.rmtree(project_root_text + "/include", ignore_errors=True)
shutil.move(lib_root, project_root_text + "/lib/zstd")
os.makedirs(project_root_text + "/include/linux", exist_ok=True)
shutil.move(
    project_root_text + "/lib/zstd/zstd.h",
    project_root_text + "/include/linux/zstd_lib.h",
)
shutil.move(
    project_root_text + "/lib/zstd/zstd_errors.h",
    project_root_text + "/include/linux/zstd_errors.h",
)
shutil.copy2(
    zstd_src_text + "/contrib/linux-kernel/linux_zstd.h",
    project_root_text + "/include/linux/zstd.h",
)
if xxhash_patch is not None:
    xxhash_path.write_bytes(xxhash_patch)
shutil.rmtree(linux_root, ignore_errors=True)
