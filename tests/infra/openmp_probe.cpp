#include <omp.h>

#include <iostream>

int main() {
    int threads = 0;
    #pragma omp parallel num_threads(2)
    {
        #pragma omp single
        threads = omp_get_num_threads();
    }
    std::cout << "_OPENMP=" << _OPENMP << " threads=" << threads << '\n';
    return threads == 2 ? 0 : 1;
}
