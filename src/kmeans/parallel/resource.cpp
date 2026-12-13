#include "group89/parallel.hpp"
#include <fstream>
#include <limits>
#include <stdexcept>
namespace group89 {
void guard_parallel_memory(std::size_t n,std::size_t d,std::size_t k,int threads,std::size_t bytes_per_coordinate,std::size_t resident_rows) {
    if(!n || !d || !k || threads<1 || !bytes_per_coordinate) throw std::invalid_argument("invalid resource dimensions");
    // Conservative resident budget, including mapped payload, labels and thread-local scratch.
    // Checked in long double before any allocation; no process/system limit is changed.
    const long double estimate=static_cast<long double>(resident_rows?resident_rows:n)*d*bytes_per_coordinate+
        static_cast<long double>(n)*sizeof(std::size_t)+
        static_cast<long double>(k)*(d+1)*8*(threads+4.L)+128.L*threads;
    std::ifstream memory("/proc/meminfo");
    std::string key,unit;
    unsigned long long amount;
    while(memory>>key>>amount>>unit) {
        if(key=="MemAvailable:") {
            if(estimate>static_cast<long double>(amount)*1024*0.70L)
                throw std::runtime_error("resource guard: estimated working set exceeds 70% MemAvailable");
            return;
        }
    }
    throw std::runtime_error("resource guard: cannot read MemAvailable (Linux required)");
}
}
