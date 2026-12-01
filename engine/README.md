[Kinetikern3](../README.md) ▸ The engine

# The engine

`engine/` is the Rust crate `kinetikern3`, version 3.0.0. It builds
`libkinetikern3.dylib`, the library that every plugin carries: it spaces a
font (Pass 1, macro rhythm) and kerns it (Pass 2, SDF contour field) as
asynchronous jobs on threads it owns, behind a C ABI. The model is v1's,
*Kinetic SDF Kerning*, unchanged; what is new is everything around it. How
the engine works is in [Architecture](../docs/architecture.md); how it is
tested is in [Verification](../docs/verification.md).

## The crate

| `Cargo.toml` | |
|---|---|
| Name, version | `kinetikern3` 3.0.0, edition 2021 |
| Rust | 1.74 or later (`rust-version`) |
| Crate types | `cdylib`, the library the plugins load through ctypes; `rlib`, for Rust code that links the engine directly |
| Dependencies | `rayon` 1.10, nothing else |
| Release profile | `opt-level = 3`, fat LTO, one codegen unit, `panic = "unwind"` (every export catches panics, so a bug can never take the app down), debug info stripped |
| License | Apache-2.0; `publish = false` |

Besides the plugins, Spacing QA, a project of its own, links the crate as a
Rust library through `api.rs`, also as a WebAssembly build, which does not
use the C functions (`clock.rs` gives it a stand-in clock).

## Building

```bash
cd engine
cargo build --release     # target/release/libkinetikern3.dylib, for this Mac's architecture
```

The plugins get their library from `build.sh`, not from `target/`:

```bash
./build.sh                # universal (arm64 and x86_64), into all three plugins
./build.sh --native       # this Mac's architecture only, quicker
```

A universal build needs rustup with both macOS targets (`rustup target add
aarch64-apple-darwin x86_64-apple-darwin`). `build.sh` joins the two builds
with `lipo`, sets the install name to `@rpath/libkinetikern3.dylib`, signs
the library ad hoc, and puts it into `glyphs3/`, `glyphs4/` and `robofont/`
atomically: an app that has the old library loaded keeps it. Commit the
rebuilt plugins with your change. `./build.sh --check` fails while the three
libraries differ, but it does not check them against `engine/src`. Details:
[How build.sh assembles the plugins](../docs/architecture.md#how-buildsh-assembles-the-plugins).

To try a build without putting it into the plugins, point the tools at it.
The tools that load the engine through `tools/kk3_fonts.py`
(`kk3_benchmark.py`, `kk3_equivalence.py`, `kk3_speed.py`, `kk3_cpu.py`) take
the library's path from `KK3_DYLIB`:

```bash
GPY="$HOME/Library/Application Support/Glyphs 3/Repositories/GlyphsPythonPlugin/Python.framework/Versions/Current/bin/python3"   # Glyphs 3's Python (see tools/README.md)
KK3_DYLIB=engine/target/release/libkinetikern3.dylib "$GPY" tools/kk3_speed.py
```

The tests in `tests/` always use the library inside the built plugins.

## Tests

```bash
cd engine
cargo test --release
```

`./build.sh --test` runs them before it builds. There are 69 tests (30
November 2026); most of those beyond v1's model (31 of them) are in
`api.rs`, on small made-up fonts built from rectangles and polygons; the
tests of v1's model are in `geometry.rs`, `dmat.rs`, `profile.rs` and
`physics.rs`. What they cover:
[Engine unit tests](../docs/verification.md#engine-unit-tests).

## The C ABI and its Python mirror

`src/lib.rs` holds the C ABI: `#[repr(C)]` structures and the `kk3_*`
functions. A whole solve goes like this:

```text
job = kk3_prepare_start(glyphs, n, upm, threads)     // Phase 1/3: analyzing SDFs
poll kk3_job_poll(job, &progress) until state != RUNNING
ctx = kk3_job_take_context(job); kk3_job_free(job)
job = kk3_solve_start(ctx, &params, mask, n)         // Phases 2/3 and 3/3
… poll …
res = kk3_job_take_result(job); kk3_job_free(job)
read res->metrics / res->entries in place; kk3_result_value(res, a, b)
kk3_result_free(res); kk3_context_free(ctx)
```

* Nothing ever calls back into the caller: progress is a handful of atomics
  that `kk3_job_poll` reads, so a UI can poll from a timer without blocking.
* `kk3_job_cancel` stops a job within one pair's time. `kk3_job_free` never
  blocks either: a running job is cancelled and cleans up after itself. A
  context is shared, reference counted, by the jobs that use it, so it may be
  freed while a solve is still running.
* A result is a set of compact arrays the caller reads in place: metrics per
  glyph, and kerning entries (class pairs, glyph–class and class–glyph
  exceptions, glyph pairs). `kk3_result_value` resolves one glyph pair with
  the usual precedence: glyph–glyph, glyph–class, class–glyph, class–class.
* Every export catches panics. Failures return NULL or 0 and leave a message
  for the calling thread in `kk3_last_error`; a job keeps its own in
  `kk3_job_error`.
* Newer entry points extend older ones: `kk3_prepare_start2` and
  `kk3_prepare_start3` (a connected script's joins, the join checker),
  `kk3_solve_start2`, `kk3_solve_start3` and `kk3_solve_start4` (per-glyph
  options, the designer harness, punctuation by convention). Other exports
  measure the font's pairs (`kk3_measure`), fit the Looseness
  (`kk3_fit_looseness`), check joins (`kk3_join_*`, `kk3_detect_*`) and read
  a design's slant (`kk3_stem_slant`, `kk3_lean_wins`).
* `kk3_engine_version()` returns `kinetikern3 3.0.0`. `kk3_abi_version()`
  returns `ABI_VERSION`, 1, which goes up whenever a `#[repr(C)]` layout
  changes; the library asserts every structure's size when it is compiled
  for 64 bits. `kk3_features()` returns a bit set of the optional features
  the library has (17 bits, `131071`).

`source/common/kk3_bridge.py` mirrors the ABI in Python with ctypes: the same
structures, their sizes checked against the same numbers before the library
is loaded (`_SIZES`); the constants (glyph flags, side rules, parameter
flags, `FEATURE_*` bits); and the classes the plugins use: `Engine` loads the
library and binds its functions, `GlyphSpec` and `InputPacker` pack the input
once, `Job` polls, `Context` and `Result` wrap what the jobs return, `Result`
with zero-copy views. It imports nothing of either app, so the plugins, the
tests and the tools all use it.

The bridge refuses a library whose ABI version differs, and binds the newer
functions only when the library has them: an older library still loads, and
the plugins leave out what its `kk3_features()` lacks. When you change the
ABI, change `lib.rs` and `kk3_bridge.py` together:

1. For a changed layout, raise `ABI_VERSION` on both sides and update the
   sizes on both sides (the assertions in `lib.rs`, `_SIZES` in the bridge).
2. For a new optional feature, add its bit to `kk3_features()` and a
   `FEATURE_*` constant to the bridge, and bind its functions as optional.
3. Build (`./build.sh`) and run the tests (`./build.sh --test`).

## Modules

| Module | Role |
|---|---|
| `lib.rs` | The C ABI: `#[repr(C)]` structures and the `kk3_*` functions. |
| `api.rs` | The Rust API for tools that link the engine (Spacing QA, the tests): the same model, synchronous, without jobs. |
| `job.rs` | Asynchronous jobs: a thread of the library's, rayon pools, progress atomics, cancel. |
| `engine.rs` | Phase 1 (adaptive SDF profiles, DMAT, per-side rules, spacing zones) and Pass 1, macro rhythm. |
| `run.rs` | A solve: Pass 1, Pass 2 over the pair scope (glyph pairs or classes), threshold, exception compression, the pair budget. |
| `classes.rs` | Kerning classes, and where each member differs from its class. |
| `pass2.rs` | Pass 2: the pair kernel and the window solver. |
| `measure.rs` | The font's spacing as it is, measured against a solve (the Pairs window, Spacing QA's reports). |
| `slant.rs` | The slant a design's stems show, and when to measure along it. |
| `joins.rs` | A connected script's joins, found in the font's own spacing: the detector and the join bands. |
| `contact.rs` | Ink contact between two glyphs set side by side: joins, windows, gaps, crossings. |
| `checker.rs` | The join checker, Keep joins and Space joined letters, the decoration test. |
| `clock.rs` | Timings; a zero-time stand-in on WebAssembly. |
| `geometry.rs` | v1's model: outlines as exact Bézier segments, raycasting, exact contact shifts. |
| `profile.rs` | v1's model: adaptive raycasting into per-glyph SDF profiles, pair bands. |
| `dmat.rs` | v1's model: DMAT, multi-scale maximal disk packing of a glyph's white. |
| `physics.rs` | v1's model: the Pass 1 and Pass 2 physics. |

Each module starts with a comment that says more. The engine's jobs, spacing
zones, pair scope, classes, window solver, threshold and budget are
explained in [Architecture](../docs/architecture.md#engine-jobs-and-phases).
