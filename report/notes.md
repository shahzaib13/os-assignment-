# Notes for writing the report

Use these points to write each section in your own words. This file is not part of the report.

## Abstract
- What you built, how you tested it (1260 runs, 4 file sizes), 2-3 main numbers:
  peak ~4716 req/s for 1 KB, peak ~963 MB/s for 5 MB, backlog 10 rejects ~23% at 64 clients.

## Design: Server
- Main (boss) thread: `accept()` in a loop, pushes client fd into a `std::queue`.
- Queue protected by one mutex + condition variable (`pthread_cond_wait` / `pthread_cond_signal`).
- N worker threads created at start (`-t`), scope `PTHREAD_SCOPE_SYSTEM`.
- Worker: read request, parse, open file under `./files`, send response, close socket.
- Listen backlog is a run-time parameter (`-b`).
- Errors: 400 (not GET / bad request), 403 (path has `..`), 404 (file not found). `/` returns a welcome message.
- `SIGPIPE` ignored so a client closing early does not kill the server.

## Design: Client
- `-t` threads, `-r` requests per thread, `-f` list of files, random file for each request.
- New TCP connection per request, reads until the server closes the connection.
- Counts bytes, successful (200), unsuccessful (non-200) and rejected (connect/recv error).
- `--csv` prints one line: time, total, rejected, success, failed, KB, MB.
- `SIGPIPE` also ignored in the client. Before this, the client died when the server reset a
  connection, and printed nothing (127 runs lost in the first test). After the fix: 0 lost runs.

## Design: Security
- Path containing `..` returns 403, files are only served from `./files`.
- Mention limits of this approach.

## Experimental Setup
- `tests/test.cpp` loops over file, backlog, server threads, client threads, requests per thread.
  For each (file, backlog, server threads) it starts the server, runs the client for every
  (client threads, requests) pair, then stops the server. One CSV row per run.
- Requests per thread kept small (1, 4, 16) so 10 MB tests finish in time.
- Requests/s = successful responses x 1000 / time_ms. MB/s = data received (MB) x 1000 / time_ms.
  For each setting all request counts are added together (total / total time).
- `report/clean_results.py` makes the clean CSV and chart data, `report/plots.py` makes the charts.

## Results: Requests/s vs Client Threads (Figure 1, 1 KB)
- 1 client thread: ~600 req/s for every server thread count (only one request at a time).
- 1 server thread: max 1773 req/s at 64 clients.
- 2 server threads: 3083 req/s, 4: 4407, 8: 4587, 16: 4716 (all at 64 clients).
- Throughput still rising at 64 clients for most lines.
- Lower than the first test (~5000 req/s) because each run here has only 1-16 requests per
  thread, so thread creation and connection setup take a bigger share of the time.

## Results: Requests/s vs Server Threads (Figure 2, 1 KB)
- Big gain from 1 to 2 and 2 to 4 server threads, small gain after 4.
- 4 client threads: 3231 req/s at 8 server threads but 1867 at 16 -> one run per setting, so
  some points are noisy; also more threads than cores adds context switching.
- M1 has 4 performance cores; client and server share the same 8 cores.

## Results: File Size (Figures 3, 4, Table 3)
- 1 KB: only ~4 MB/s even at best; time is spent on connection setup, not on data.
- 1 MB / 5 MB / 10 MB: 700-960 MB/s with 4-16 server threads.
- Peak: 962.8 MB/s (5 MB, 8 server threads, 32 clients).
- 1 server thread: ~200-230 MB/s for all big files (one worker, one file at a time).
- 8 and 16 server threads give almost the same MB/s -> machine limit (8 cores, memory copies).
- 10 MB slightly lower than 5 MB: server reads the whole file into memory and builds one big
  response string for every request, client also stores the whole response, more copying.
- Figure 4 (8 server threads): MB/s rises until 8-16 client threads, then flat around 850-960 MB/s.

## Results: Overload and Backlog (Figure 5)
- Backlog 10 rejected: 4.87% at 16 clients, 13.91% at 32, 22.97% at 64.
- Backlog 50: 0.01% at 16, 0.33% at 64. Backlog 100: 0% everywhere.
- All 1260 runs finished and printed results; the same server kept serving later runs, so the
  server did not crash. Extra connections are refused/reset by the kernel when the listen
  queue is full (graceful refusal, not a crash).
- macOS limits the backlog to 128 (kern.ipc.somaxconn).

## Limitations
- One run per setting (no averages), time measured in whole ms.
- Client and server on the same machine (compete for CPU).
- Only one file size per run; no test with thousands of different files, no cache test.
- No scheduling policy comparison, no test on other machines.
- Whole file is read into memory for every request (no cache).

## Conclusion
- 3-4 sentences with the main findings.
