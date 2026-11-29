#pragma once

#include <cstring>
#include <stdexcept>
#include <iostream>
#include <fstream>
using namespace std;

namespace utils
{
    inline runtime_error custom_runtime_error(int error_no, string msg = "")
    {
        return runtime_error("Error: " + msg + " " + string(strerror(error_no)) + " [Error no : " + to_string(error_no) + "]");
    }

    inline string file_storageable_time()
    {
        time_t now = time(nullptr);
        string rawtime = ctime(&now);
        if (!rawtime.empty() && rawtime.back() == '\n')
        {
            rawtime.pop_back();
        }
        for (char &val : rawtime)
        {
            if (val == ' ' || val == ':') val = '-';
        }
        return rawtime;
    }
}