# Multithreaded Client & Server Using C++

This is a assignment of multithreaded HTTP web server and a multithreaded client to test the server.

## Technologies
* C++ version 17 or above
* **pthreads:** standard POSIX library for threads.
* **socket:** standard POSIX library for sockets.

## Files

| File | Use |
|---|---|
| `server/server.cpp` | HTTP main server (boss-worker thread pool) |
| `server/files/` | Files that the server can send |
| `client/client.cpp` | Multithreaded client that sends requests to the server |
| `libraries/tcp.hpp` | Socket code library for server and client |
| `libraries/http.hpp` | HTTP request/response library and request handler function |
| `libraries/utils.hpp` | Error and datetime formater functions library|
| `tests/test.cpp` | Runs server and client with different configrations and saves results in file|
| `tests/output/` | CSV results of tests |
| `tests/scripts/` | Small shell scripts for some common error cases |
| `report/analysis.ipynb` | Jupyter notebook that cleans the test CSV and makes charts |
| `report/report.tex` | LaTeX report |
| `Makefile` | Build and run commands |

## Build

```
make all
```

Remove executables:
```
make clean
```

## Run Server

```
make run-server args="<arguments>"
```

| Argument | Use | Default |
|---|---|---|
| `-h`, `--help` | Show all commands | |
| `-d`, `--debug` | Print every request | off |
| `-i`, `--ip` | Server IP address | 0.0.0.0 |
| `-p`, `--port` | Server port | 8000 |
| `-t`, `--thread` | Number of worker threads | 1 |
| `-b`, `--backlog` | Max requests waiting in queue | 10 |

Example:

```
make run-server args="-p 8001 -t 4 -b 50"
```

## Run Client

```
make run-client args="<arguments>"
```

| Argument | Use | Default |
|---|---|---|
| `-h`, `--help` | Show all commands | |
| `-i`, `--ip` | Server IP address | 0.0.0.0 |
| `-p`, `--port` | Server port | 8000 |
| `-t`, `--thread` | Number of client threads | 1 |
| `-r`, `--request` | Requests per thread | 1 |
| `-f`, `--files` | Files to request, comma separated | all files in `server/files` |
| `-c`, `--csv` | Print only result in CSV format | off |

Example:

```
make run-client args="-p 8001 -t 10 -r 5 -f /1kb.txt,/1mb.txt"
```

CSV output order:

```
time_taken_ms, total_requests, rejected_requests, successful_responses, unsuccessful_responses, total_data_kb, total_data_mb
```

## Run Tests

```
make run-test
```

For every file (1kb, 1mb, 5mb, 10mb), backlog and server thread count, starts the server, runs the client with different threads and requests, and saves the results in `tests/output/result<date-time>.csv`.

## Error Case Scripts

Run from inside `tests/scripts`:

```
cd tests/scripts
./wrong_port.sh
./wrong_ip.sh
./wrong_file.sh
./path_traversal.sh
```

| Script | What it checks |
|---|---|
| `wrong_port.sh` | Client connects to a port where no server is running |
| `wrong_ip.sh` | Client uses an invalid IP |
| `wrong_file.sh` | Client asks for a file that does not exist (404) |
| `path_traversal.sh` | Client asks for `/../Makefile` (403) |

## Charts and Report

Needs Python 3, pandas, matplotlib and ipykernel (for running the notebook):

```
python3 -m pip install --user pandas matplotlib ipykernel
```

Open `report/analysis.ipynb` (for example in VS Code) and run all cells.
It reads the CSV from `tests/output`, saves the clean CSV in `report/data` and the charts in `report/figures`.

Compile the report (makes `report/report.pdf`):

```
cd report
tectonic report.tex
open report.pdf
```