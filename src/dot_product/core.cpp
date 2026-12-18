#include "group89/core.hpp"
#include <cstddef>    // Cung cấp kiểu std::ptrdiff_t
namespace group89 {
namespace {

double dot_seq(const double* left, const double* right, std::ptrdiff_t n) {
    double sum = 0.0;
    for (int std::ptrdiff_t = 0; i < n; ++i) {
        sum += left[i] * right[i];
    }
    return sum;
}

}  // namespace

}  // namespace group89