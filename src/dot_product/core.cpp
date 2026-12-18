#include "group89/core.hpp"
#include <cstddef>    // Cung cấp kiểu std::ptrdiff_t
#include <omp.h>
namespace group89 {
namespace {

double dot_seq(const double* left, const double* right, std::ptrdiff_t n) {
    double sum = 0.0;
    for (std::ptrdiff_t i = 0; i < n; ++i) {
        sum += left[i] * right[i];
    }
    return sum;
}

double dot_critical(const double* left, const double* right, std::ptrdiff_t n,
                    int threads, int& threads_actual) {
    double sum = 0.0;
    #pragma omp parallel num_threads(threads) default(none) \
        shared(left, right, n, sum, threads_actual)
    {
        #pragma omp single nowait
        {
            threads_actual = omp_get_num_threads();
        }
        #pragma omp for schedule(static)
        for (std::ptrdiff_t i = 0; i < n; ++i) {
            const double prod = left[i] * right[i];
            #pragma omp critical(dot_product_sum)
            {
                sum += prod;
            }
        }
    }
    return sum;
}

double dot_atomic(const double* left, const double* right, std::ptrdiff_t n,
                  int threads, int& threads_actual) {
    double sum = 0.0;
    #pragma omp parallel num_threads(threads) default(none) \
        shared(left, right, n, sum, threads_actual)
    {
        #pragma omp single nowait
        {
            threads_actual = omp_get_num_threads();
        }
        #pragma omp for schedule(static)
        for (std::ptrdiff_t i = 0; i < n; ++i) {
            const double prod = left[i] * right[i];
            #pragma omp atomic
            sum += prod;
        }
    }
    return sum;
}

double dot_reduction(const double* left, const double* right, std::ptrdiff_t n,
                     int threads, int& threads_actual) {
    double sum = 0.0;
    #pragma omp parallel num_threads(threads) default(none) \
        shared(left, right, n, threads_actual) reduction(+ : sum)
    {
        #pragma omp single nowait
        {
            threads_actual = omp_get_num_threads();
        }
        #pragma omp for schedule(static)
        for (std::ptrdiff_t i = 0; i < n; ++i) {
            sum += left[i] * right[i];
        }
    }
    return sum;
}

}  // namespace

}  // namespace group89