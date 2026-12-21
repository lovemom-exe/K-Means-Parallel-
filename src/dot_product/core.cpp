#include "group89/core.hpp"
#include "group89/input.hpp"
#include <cstddef>    // Cung cấp kiểu std::ptrdiff_t
#include <cmath>
#include <omp.h>
#include <stdexcept>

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
} //namespace

std::optional<DotResult> run_dot_product(const DotInput& input, const DotOptions& options) {
    if (input.left.empty() || input.left.size() != input.right.size()) {
        throw std::invalid_argument("dot_product inputs must be non-empty and have equal length");
    }
    if (options.threads < 1) {
        throw std::invalid_argument("threads must be >= 1");
    }
    if (options.variant == "seq" && options.threads != 1) {
        throw std::invalid_argument("seq variant requires threads == 1");
    }

    const auto n = static_cast<std::ptrdiff_t>(input.left.size());
    const double* left = input.left.data();
    const double* right = input.right.data();

    int threads_actual = 1;
    double sum = 0.0;

    if (options.variant != "seq") {
        omp_set_dynamic(0);
    }

    const auto compute_start = Clock::now();
    if (options.variant == "seq") {
        sum = dot_seq(left, right, n);
    } else if (options.variant == "critical") {
        sum = dot_critical(left, right, n, options.threads, threads_actual);
    } else if (options.variant == "atomic") {
        sum = dot_atomic(left, right, n, options.threads, threads_actual);
    } else if (options.variant == "reduction") {
        sum = dot_reduction(left, right, n, options.threads, threads_actual);
    } else {
        throw std::invalid_argument("unknown dot_product variant: " + options.variant);
    }
    const auto compute_end = Clock::now();

    if (!std::isfinite(sum)) {
        throw std::runtime_error("dot_product result is not finite");
    }
    if (threads_actual != options.threads) {
        throw std::runtime_error("actual OpenMP thread count does not match requested threads");
    }

    return DotResult{sum, elapsed_ms(compute_start, compute_end), threads_actual};

}
}  // namespace group89