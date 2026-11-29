import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# reading .dat file made by clean_results.py, returns list of columns
# first column is kept as text, other columns are numbers
def read_dat_file(file_path):
    columns = []
    dat_file = open(file_path, "r")
    for line in dat_file:
        if line.startswith("#"):
            continue
        values = line.split()
        if len(columns) == 0:
            for i in range(len(values)):
                columns.append([])
        columns[0].append(values[0])
        for i in range(1, len(values)):
            columns[i].append(float(values[i]))
    dat_file.close()
    return columns


# converting first column to numbers (thread counts)
def to_numbers(values):
    numbers = []
    for value in values:
        numbers.append(float(value))
    return numbers


# showing thread counts (1, 2, 4, 8 ...) on x axis instead of 2^0, 2^1 ...
def set_thread_axis(thread_list):
    plt.xscale("log", base=2)
    labels = []
    for value in thread_list:
        labels.append(str(int(value)))
    plt.xticks(thread_list, labels)


def save_chart(file_path, legend_place="best"):
    plt.grid(True, alpha=0.3)
    plt.legend(loc=legend_place)
    plt.tight_layout()
    plt.savefig(file_path)
    plt.close()


# chart 1: requests per second vs client threads
columns = read_dat_file("data/tput_vs_client.dat")
client_threads = to_numbers(columns[0])
plt.figure(figsize=(6, 4))
plt.plot(client_threads, columns[1], marker="o", label="1 server thread")
plt.plot(client_threads, columns[2], marker="o", label="2 server threads")
plt.plot(client_threads, columns[3], marker="o", label="4 server threads")
plt.plot(client_threads, columns[4], marker="o", label="8 server threads")
plt.plot(client_threads, columns[5], marker="o", label="16 server threads")
set_thread_axis(client_threads)
plt.ylim(bottom=0)
plt.xlabel("Client threads")
plt.ylabel("Throughput (requests/s)")
save_chart("figures/tput_vs_client.pdf")

# chart 2: requests per second vs server threads
columns = read_dat_file("data/tput_vs_server.dat")
server_threads = to_numbers(columns[0])
plt.figure(figsize=(6, 4))
plt.plot(server_threads, columns[1], marker="o", label="1 client thread")
plt.plot(server_threads, columns[2], marker="o", label="4 client threads")
plt.plot(server_threads, columns[3], marker="o", label="16 client threads")
plt.plot(server_threads, columns[4], marker="o", label="64 client threads")
set_thread_axis(server_threads)
plt.ylim(bottom=0)
plt.xlabel("Server threads")
plt.ylabel("Throughput (requests/s)")
save_chart("figures/tput_vs_server.pdf")

# chart 3: MB per second vs file size
columns = read_dat_file("data/mbps_vs_file.dat")
positions = []
labels = columns[0]
for i in range(len(labels)):
    positions.append(i)
plt.figure(figsize=(6, 4))
plt.plot(positions, columns[1], marker="o", label="1 server thread")
plt.plot(positions, columns[2], marker="o", label="2 server threads")
plt.plot(positions, columns[3], marker="o", label="4 server threads")
plt.plot(positions, columns[4], marker="o", label="8 server threads")
plt.plot(positions, columns[5], marker="o", label="16 server threads")
plt.xticks(positions, labels)
plt.ylim(0, 1400)
plt.xlabel("File size")
plt.ylabel("Throughput (MB/s)")
save_chart("figures/mbps_vs_file.pdf", "upper left")

# chart 4: MB per second vs client threads for every file
columns = read_dat_file("data/mbps_vs_client.dat")
client_threads = to_numbers(columns[0])
plt.figure(figsize=(6, 4))
plt.plot(client_threads, columns[1], marker="o", label="1kb")
plt.plot(client_threads, columns[2], marker="o", label="1mb")
plt.plot(client_threads, columns[3], marker="o", label="5mb")
plt.plot(client_threads, columns[4], marker="o", label="10mb")
set_thread_axis(client_threads)
plt.ylim(bottom=0)
plt.xlabel("Client threads")
plt.ylabel("Throughput (MB/s)")
save_chart("figures/mbps_vs_client.pdf")

# chart 5: rejected requests vs client threads
columns = read_dat_file("data/reject_vs_client.dat")
client_threads = to_numbers(columns[0])
plt.figure(figsize=(6, 4))
plt.plot(client_threads, columns[1], marker="o", label="backlog 10")
plt.plot(client_threads, columns[2], marker="o", label="backlog 50")
plt.plot(client_threads, columns[3], marker="o", label="backlog 100")
set_thread_axis(client_threads)
plt.xlabel("Client threads")
plt.ylabel("Rejected requests (%)")
save_chart("figures/reject_vs_client.pdf")

print("Charts saved in figures/")
