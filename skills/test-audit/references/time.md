# Mocked time by stack

Rule T2: a test advances time itself, with the runtime's fake timers first.

When the code under test runs in another process (a spawned server, a CLI), give that process one clock or delay setting, read once at startup, and set it from the test.

A timeout that only fires when the test is already failing, such as a ceiling on a wait for an event, is fine. A duration the test expects to sit through is not.

## JavaScript and TypeScript

- **Node's test runner:** `t.mock.timers.enable({ apis: ["setTimeout", "setInterval", "Date"] })`, then `t.mock.timers.tick(ms)` or `runAll()`. Timers created before `enable` stay real, so enable it before the code under test starts its timers.
- **Vitest:** `vi.useFakeTimers()`, then `await vi.advanceTimersByTimeAsync(ms)` so promises chained on timers settle.
- **Playwright:** wait with `await expect(locator).toBeVisible()` and other retrying assertions, never `page.waitForTimeout`. For time the page itself keeps, `page.clock.install()` and `page.clock.runFor(ms)`.
- **Polling helpers:** a loop that polls for state until `Date.now() + n` is a T2 finding when the state comes from a real timer. Mock the timer, or await the event that sets the state.

## Rust

- **Tokio:** `#[tokio::test(start_paused = true)]` (needs tokio's `test-util` feature). Sleeps then complete as soon as every task is idle, and `tokio::time::advance(d)` moves time on.
- **Threads and `std::time`:** pass a clock trait into the code (production uses `Instant::now`) and a manual clock in tests. This is the T4 time exception.

## Swift

- Take `any Clock<Duration>` in the code under test, `ContinuousClock()` in production, and a test clock in tests (for example `TestClock` from swift-clocks), advanced with `await clock.advance(by:)`.
- XCTest `fulfillment(of:timeout:)` is fine as a ceiling on an event, not as the wait itself.

## Python

- **Wall clock and dates:** `time_machine.travel(when, tick=False)`, then `traveller.shift(seconds)`.
- **Sleeps and asyncio:** inject the sleep or clock function and pass a fake in tests. Patching `time.sleep` globally hides which code waits.
