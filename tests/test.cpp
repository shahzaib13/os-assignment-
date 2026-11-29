#include <iostream>
#include <cstdio>
#include <vector>
#include <filesystem>

#include "../libraries/utils.hpp"
using namespace std;

int main()
{
    // result storage filespaths 
    string final_result_storage_file_path = "./tests/output/result" + utils::file_storageable_time() + ".csv";
    string temporary_data_storage_file_path = "./tests/output/temp.txt";
    // test parameters
    vector<string> file_list = {"/1kb.txt", "/1mb.txt", "/5mb.txt", "/10mb.txt"};
    vector<int> backlog_list = {10, 50, 100};
    vector<int> server_threads_list = {1, 2, 4, 8, 16};
    vector<int> client_threads_list = {1, 2, 4, 8, 16, 32, 64};
    vector<int> client_requests_list = {1, 4, 16};

    // setting csv header if file does not exist
    if (!filesystem::exists(final_result_storage_file_path))
    {
        FILE *resultfile = fopen(final_result_storage_file_path.c_str(), "w");
        string csvheader = "file, server_thread, backlog, client_thread, client_requests,time_taken_ms, total_requests, rejected_requests, total_successfull_response, total_unsucessfull_response, total_data_kb, total_data_mb\n";
        fputs(csvheader.c_str(), resultfile);
        fclose(resultfile);
    }
    // running test one by one for all test parameters combinations
    system("make all");
    for (size_t f = 0; f < file_list.size(); f++)
    {
        for (size_t h = 0; h < backlog_list.size(); h++)
        {
            for (size_t i = 0; i < server_threads_list.size(); i++)
            {
                string server_command = "make run-server args=\"-i 0.0.0.0 -p 8001 -t " + to_string(server_threads_list[i]) + " -b " + to_string(backlog_list[h]) + "\" &";
                system(server_command.c_str());
                system("sleep 2");
                for (size_t j = 0; j < client_threads_list.size(); j++)
                {
                    for (size_t k = 0; k < client_requests_list.size(); k++)
                    {
                        system("clear");
                        string client_command = "make run-client args=\"-i 0.0.0.0 -p 8001 -t " + to_string(client_threads_list[j]) + " -r " + to_string(client_requests_list[k]) + " -f " + file_list[f] + " --csv\" > " + temporary_data_storage_file_path;
                        system(client_command.c_str());
                        
                        // reading temp file
                        FILE *tempFile = fopen(temporary_data_storage_file_path.c_str(), "r");
                        char buffer[1024] = {'\0'};
                        fgets(buffer, 1024, tempFile);
                        cout << buffer;
                        fclose(tempFile);

                        // storing result in final result file
                        FILE *resultfile = fopen(final_result_storage_file_path.c_str(), "a");
                        string current_result = file_list[f] + ", " + to_string(server_threads_list[i]) + ", " + to_string(backlog_list[h]) + ", " + to_string(client_threads_list[j]) + ", " + to_string(client_requests_list[k]) + ", " + buffer;
                        fputs(current_result.c_str(), resultfile);
                        fclose(resultfile);
                        remove(temporary_data_storage_file_path.c_str());
                    }
                }
                system("pkill -f ./server");
                system("sleep 1");
            }
        }
    }
}
