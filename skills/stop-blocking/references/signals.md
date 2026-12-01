# Signals

Each signal gives what to search for, why its duration has no bound, and the hits that usually don't count. Search the default branch, and trace each hit to a long-lived entry point before keeping it.

## Node and Bun (servers, daemons, Electron main)

| Signal | Search | Unbounded by | Usually fine |
| --- | --- | --- | --- |
| Child process run inline | `execSync`, `execFileSync`, `spawnSync`, wrappers around them (`git(...)`, `run(...)` helpers) | the other program, and any hook it runs (`git commit`, `git push`, `npm install`) | startup checks, CLI entry points |
| File I/O inline | `readFileSync`, `writeFileSync`, `readdirSync`, `statSync`, `copyFileSync`, `rmSync` on a request path | file size, directory size, a slow or network disk | small fixed files, startup |
| Sync database driver | `better-sqlite3`, `node:sqlite`, `bun:sqlite` queries in handlers | rows scanned, a write lock another process holds (`busy_timeout`) | indexed point lookups |
| Transaction held across slow work | `BEGIN` / `BEGIN IMMEDIATE` ... a child process, network call or `await` before `COMMIT` | the slow work inside it; every other writer waits | short pure-SQL transactions |
| CPU work sized by input | `JSON.parse`/`JSON.stringify` of request bodies, logs or diffs; `zlib.*Sync`; `crypto.pbkdf2Sync`, `scryptSync`; sorting or diffing whole files | input size | inputs with a real size cap |
| Catastrophic regex | nested quantifiers like `(a+)+`, `(.*)*`, `(\w+\s?)+$` run on user or agent text | input length, exponentially | anchored patterns without nested repeats |
| Sync waits | `Atomics.wait`, busy loops polling `Date.now()`, `while (!existsSync(...))` | whatever it waits on | none on a shared thread |

## Browser and web UI

| Signal | Search | Unbounded by | Usually fine |
| --- | --- | --- | --- |
| Big render without windowing | `.map(` over lists from the API rendered whole; no virtualization | list length | lists with a server-side page size |
| Parse or diff in render | `JSON.parse`, markdown, syntax highlight or diff libraries called during render or in `useMemo` over unbounded text | text size | small fixed strings |
| Sync storage in loops | `localStorage`/`sessionStorage` reads or writes inside loops or render | entry count | one read at startup |
| Layout thrash | reading `offsetHeight`, `getBoundingClientRect` after writes inside loops | element count | single measurements |
| Blocking dialogs and sync XHR | `alert`, `confirm`, `prompt`, `XMLHttpRequest` with `async = false` | the user, the network | none |

Measure with the Performance panel's long tasks, or a `PerformanceObserver` for `longtask` while reproducing.

## Desktop and mobile main threads

| Signal | Search | Unbounded by | Usually fine |
| --- | --- | --- | --- |
| Tauri sync command | `#[tauri::command]` on a non-`async fn` that does I/O or runs a process (sync commands run on the main thread) | the work inside | pure, small computations |
| Electron sync IPC | `ipcRenderer.sendSync`, `ipcMain.on` handlers doing sync I/O | the main process's work | none |
| Swift/iOS main thread | network or disk calls in view code; `DispatchQueue.main.sync`; `semaphore.wait()` on main | the network, the disk | none |
| Android main thread | network or database on the UI thread; `runBlocking` in UI code | the network, the disk | none |

## Async runtimes

| Signal | Search | Unbounded by | Usually fine |
| --- | --- | --- | --- |
| Rust blocking call in async | `std::fs`, `std::process::Command::output`, `std::thread::sleep`, blocking `reqwest` inside `async fn` without `spawn_blocking` | the call | tiny files at startup |
| Rust lock across await | a `std::sync::Mutex` guard alive across `.await` | the awaited work | guards dropped before the await |
| Python asyncio | `requests.`, `time.sleep`, `subprocess.run`, sync ORM calls inside `async def` | the call | `asyncio.to_thread` wrappers |
| Python GIL | CPU loops over input inside an async server process | input size | process pools |

## Waits that hide as polls

A poll is fine when it yields between checks. It blocks when the check itself is one of the signals above (a sync child process every tick) or when the loop never yields. Report the check, not the loop.
