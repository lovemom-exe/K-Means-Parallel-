#pragma once
#include "group89/parallel.hpp"
#include "group89/input.hpp"
#include <omp.h>
#include <algorithm>
#include <cmath>
#include <limits>
#include <stdexcept>

namespace group89::parallel {
struct State {
    const KMeansInput& x;
    const KMeansOptions& o;
    std::vector<double> centers, sums;
    std::vector<std::size_t> labels, counts;
    int actual = 0;
    KMeansTiming timing{};
    std::shared_ptr<void> cache_sums{}, cache_counts{};
    double point(std::size_t i, std::size_t j) const {
        return x.storage ? (x.storage->contiguous_u8 ? double(x.storage->u8[i*x.d+j]) : x.storage->value(i,j)) : x.points[i*x.d+j];
    }
    std::size_t nearest(std::size_t i, double* distance = nullptr) const {
        std::size_t best = 0;
        double minimum = std::numeric_limits<double>::infinity();
        for (std::size_t c = 0; c < o.k; ++c) {
            double sum = 0;
            for (std::size_t j = 0; j < x.d; ++j) {
                const double delta = point(i,j)-centers[c*x.d+j];
                sum += delta*delta;
            }
            if (sum < minimum) { minimum = sum; best = c; }
        }
        if (distance) *distance = minimum;
        return best;
    }
    void add(std::size_t i, std::size_t c) {
        ++counts[c];
        for (std::size_t j = 0; j < x.d; ++j) sums[c*x.d+j] += point(i,j);
    }
};
void persistent_region(State&, KMeansResult&);
void assignment(State&);
void critical(State&);
void atomic(State&);
void cluster_lock(State&);
void local_reduction(State&);
void array_reduction(State&);
void fused_reduction(State&);
void cache_aware(State&);
void simd(State&);
void blocked(State&);
double hybrid(State&,bool final);
void std_thread(State&);
double thread_objective(State&,bool final_assignment);
void tasks(State&);

}
