// Runtime diagnostic, independent of either assignment algorithm.
#include <omp.h>
#include <iostream>
int main() {
    for(int repeat=0; repeat<10; ++repeat) {
        double first=0;
        #pragma omp parallel for num_threads(2) reduction(+:first)
        for(int i=0;i<100;++i) first+=i;
        double second=0;
        #pragma omp parallel for num_threads(2) reduction(+:second)
        for(int i=0;i<100;++i) second+=i;
        if(first!=4950 || second!=4950) return 1;
    }
    std::cout<<"PASS runtime reduction probe\n";
}
