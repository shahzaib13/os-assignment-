#include <iostream>
#include <cstdio>
#include <vector>
#include <filesystem>

#include "../libraries/utils.hpp"
using namespace std;

int main()
{
    // result storage filespaths 
    string result_file_path = "./tests/output/result" + utils::fix_datetime_format() + ".csv";
    string temp_file_path = "./tests/output/temp.txt";
    // test parameters
    vector<string> file_list = {"/1kb.txt", "/1mb.txt", "/5mb.txt", "/10mb.txt"};
    vector<int> backlog_list = {10, 50, 100}; // server backlog queue 
    vector<int> sThreads_list = {1, 2, 4, 8, 16}; // server threads
    vector<int> cThreads_list = {1, 2, 4, 8, 16, 32, 64}; // client thread
    vector<int> cRequests_list = {1, 4, 16}; // client request

    // setting csv header and creating result file if file does not exist
    if (!filesystem::exists(result_file_path))
    {
        FILE *resultfile = fopen(result_file_path.c_str(), "w");
        string csvheader = "file, server_thread, backlog, client_thread, client_requests,time_taken_ms, total_requests, rejected_requests, total_successfull_response, total_unsucessfull_response, total_data_kb, total_data_mb\n";
        fputs(csvheader.c_str(), resultfile);
        fclose(resultfile);
    }
    // running test one by one for all test parameters combinations
    system("make all");
    // files loop
    for (size_t f = 0; f < file_list.size(); f++)
    {   
        //backlog loop
        for (size_t h = 0; h < backlog_list.size(); h++)
        {
            // server thread loop
            for (size_t i = 0; i < sThreads_list.size(); i++)
            {
                // running server
                string server_command = "make run-server args=\"-p 8001 -t " + to_string(sThreads_list[i]) + " -b " + to_string(backlog_list[h]) + "\" &";
                system(server_command.c_str());
                system("sleep 2");
                // client thread loop
                for (size_t j = 0; j < cThreads_list.size(); j++)
                {
                    // client request loop
                    for (size_t k = 0; k < cRequests_list.size(); k++)
                    {
                        // runing client
                        system("clear");
                        string client_command = "make run-client args=\"-i 0.0.0.0 -p 8001 -t " + to_string(cThreads_list[j]) + " -r " + to_string(cRequests_list[k]) + " -f " + file_list[f] + " --csv\" > " + temp_file_path;
                        system(client_command.c_str());
                        
                        // reading temp file
                        char tempData[1024] = {'\0'};
                        FILE *tempFile = fopen(temp_file_path.c_str(), "r");
                        fgets(tempData, 1024, tempFile);
                        fclose(tempFile);
                        // storing result in final result file
                        FILE *resultfile = fopen(result_file_path.c_str(), "a");
                        string current_result = file_list[f] + ", " + to_string(sThreads_list[i]) + ", " + to_string(backlog_list[h]) + ", " + to_string(cThreads_list[j]) + ", " + to_string(cRequests_list[k]) + ", " + tempData;
                        fputs(current_result.c_str(), resultfile);
                        fclose(resultfile);
                        remove(temp_file_path.c_str());
                    }
                }
                // closing server for next test (with new sever configrations)
                system("pkill -f ./server");
                system("sleep 1");
            }
        }
    }
}
