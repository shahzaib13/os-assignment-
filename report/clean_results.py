import csv

# file paths
raw_file_path = "../tests/output/resultSun-Nov-29-20-59-05-2026.csv"
clean_file_path = "data/results_clean.csv"

# test parameters (same as test.cpp)
file_list = ["/1kb.txt", "/1mb.txt", "/5mb.txt", "/10mb.txt"]
backlog_list = [10, 50, 100]
server_thread_list = [1, 2, 4, 8, 16]
client_thread_list = [1, 2, 4, 8, 16, 32, 64]


def write_dat_file(file_path, header, rows):
    dat_file = open(file_path, "w")
    dat_file.write("# " + header + "\n")
    for row in rows:
        line = ""
        for value in row:
            line += str(value) + " "
        dat_file.write(line.strip() + "\n")
    dat_file.close()


# reading raw csv file
raw_file = open(raw_file_path, "r")
lines = raw_file.readlines()
raw_file.close()

# every row: file, server_thread, backlog, client_thread, client_request + 7 values printed by client
# if client printed nothing, row only has the first 5 values
all_rows = []
ok_rows = []
no_output_rows = []
for line in lines[1:]:
    values = []
    for value in line.split(","):
        if value.strip() != "":
            values.append(value.strip())
    if len(values) == 0:
        continue

    run = {
        "file": values[0],
        "server_thread": int(values[1]),
        "backlog": int(values[2]),
        "client_thread": int(values[3]),
        "client_request": int(values[4]),
    }
    if len(values) == 12:
        run["time_ms"] = int(values[5])
        run["total_requests"] = int(values[6])
        run["rejected"] = int(values[7])
        run["success"] = int(values[8])
        run["data_kb"] = int(values[10])
        ok_rows.append(run)
        all_rows.append(values + ["ok"])
    else:
        no_output_rows.append(run)
        all_rows.append(values[:5] + ["", "", "", "", "", "", ""] + ["no_output"])

# saving clean csv file
clean_file = open(clean_file_path, "w", newline="")
writer = csv.writer(clean_file)
writer.writerow(["file", "server_thread", "backlog", "client_thread", "client_request", "time_ms", "total_requests",
                 "rejected", "success", "failed", "data_kb", "data_mb", "status"])
writer.writerows(all_rows)
clean_file.close()


# requests per second = total successful requests / total time (all request counts added)
def get_requests_per_second(file, backlog, server_thread, client_thread):
    total_success = 0
    total_time = 0
    for run in ok_rows:
        if run["file"] == file and run["backlog"] == backlog and run["server_thread"] == server_thread and run["client_thread"] == client_thread:
            total_success += run["success"]
            total_time += run["time_ms"]
    if total_time == 0:
        return "NaN"
    return round(total_success * 1000 / total_time, 1)


# MB per second = total data received / total time (all request counts added)
def get_mb_per_second(file, backlog, server_thread, client_thread):
    total_kb = 0
    total_time = 0
    for run in ok_rows:
        if run["file"] == file and run["backlog"] == backlog and run["server_thread"] == server_thread and run["client_thread"] == client_thread:
            total_kb += run["data_kb"]
            total_time += run["time_ms"]
    if total_time == 0:
        return "NaN"
    return round((total_kb / 1024) * 1000 / total_time, 1)


# rejected percentage for all files and server threads
def get_rejected_percent(backlog, client_thread):
    total_rejected = 0
    total_requests = 0
    for run in ok_rows:
        if run["backlog"] == backlog and run["client_thread"] == client_thread:
            total_rejected += run["rejected"]
            total_requests += run["total_requests"]
    if total_requests == 0:
        return "NaN"
    return round(total_rejected * 100 / total_requests, 2)


# chart 1: requests per second vs client threads (1kb file, backlog 100)
rows = []
for client_thread in client_thread_list:
    row = [client_thread]
    for server_thread in server_thread_list:
        row.append(get_requests_per_second("/1kb.txt", 100, server_thread, client_thread))
    rows.append(row)
write_dat_file("data/tput_vs_client.dat", "client_thread s1 s2 s4 s8 s16", rows)

# chart 2: requests per second vs server threads (1kb file, backlog 100)
rows = []
for server_thread in server_thread_list:
    row = [server_thread]
    for client_thread in [1, 4, 16, 64]:
        row.append(get_requests_per_second("/1kb.txt", 100, server_thread, client_thread))
    rows.append(row)
write_dat_file("data/tput_vs_server.dat", "server_thread c1 c4 c16 c64", rows)

# chart 3: MB per second vs file size (backlog 100, 32 client threads)
rows = []
for file in file_list:
    row = [file.replace("/", "").replace(".txt", "")]
    for server_thread in server_thread_list:
        row.append(get_mb_per_second(file, 100, server_thread, 32))
    rows.append(row)
write_dat_file("data/mbps_vs_file.dat", "file s1 s2 s4 s8 s16", rows)

# chart 4: MB per second vs client threads for every file (backlog 100, 8 server threads)
rows = []
for client_thread in client_thread_list:
    row = [client_thread]
    for file in file_list:
        row.append(get_mb_per_second(file, 100, 8, client_thread))
    rows.append(row)
write_dat_file("data/mbps_vs_client.dat", "client_thread 1kb 1mb 5mb 10mb", rows)

# chart 5: rejected requests vs client threads for every backlog
rows = []
for client_thread in client_thread_list:
    row = [client_thread]
    for backlog in backlog_list:
        row.append(get_rejected_percent(backlog, client_thread))
    rows.append(row)
write_dat_file("data/reject_vs_client.dat", "client_thread b10 b50 b100", rows)

print("Result file:", raw_file_path)
print("Total runs:", len(all_rows))
print("Runs with output:", len(ok_rows))
print("Runs with no output:", len(no_output_rows))
