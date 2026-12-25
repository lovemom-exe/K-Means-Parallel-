// H-02 / H-05 (TV2) — Sequential K-means coordinator, random and K-means++
// initializers, and dual-source point accessor per docs/DESIGN.md v1.2.

#include "group89/sequential.hpp"
#include "group89/input.hpp"
#include "group89/parallel.hpp"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <random>
#include <stdexcept>
#include <unordered_map>
#include <utility>
#include <vector>

namespace group89 {
namespace {

constexpr std::size_t kMaxDoubleElements =
    std::numeric_limits<std::size_t>::max() / sizeof(double);

void validate_point_source(const KMeansInput& input) {
    if (input.n == 0 || input.d == 0) {
        throw std::invalid_argument("K-means dimensions N and D must be positive");
    }
    if (input.n > kMaxDoubleElements / input.d) {
        throw std::invalid_argument("K-means N * D overflows std::size_t");
    }

    const std::size_t expected_points = input.n * input.d;
    if (input.storage) {
        const auto& storage = *input.storage;
        if ((!storage.u8 && !storage.stream) ||
            (storage.contiguous_u8 && !storage.u8) ||
            storage.rows != input.n ||
            storage.dimensions != input.d ||
            !input.points.empty()) {
            throw std::invalid_argument("invalid K-means storage view");
        }
    } else {
        if (input.points.size() != expected_points) {
            throw std::invalid_argument("input.points size does not match N * D");
        }
        for (const double value : input.points) {
            if (!std::isfinite(value)) {
                throw std::invalid_argument("non-finite value in input.points");
            }
        }
    }
}

void validate_sequential_input(const KMeansInput& input, const KMeansOptions& options) {
    if (input.n == 0 || input.d == 0 || options.k == 0 || options.k > input.n) {
        throw std::invalid_argument("invalid K-means dimensions: require N > 0, D > 0, 0 < K <= N");
    }
    if (options.variant != "seq") {
        throw std::invalid_argument("run_sequential_kmeans requires variant == \"seq\"");
    }
    if (options.threads != 1) {
        throw std::invalid_argument("sequential K-means requires threads == 1");
    }
    if (options.max_iter < 1) {
        throw std::invalid_argument("K-means max_iter must be >= 1");
    }
    if (!std::isfinite(options.tol) || options.tol < 0.0) {
        throw std::invalid_argument("K-means tol must be finite and >= 0");
    }
    if (input.n > kMaxDoubleElements / input.d || options.k > kMaxDoubleElements / input.d) {
        throw std::invalid_argument("K-means N * D or K * D overflows std::size_t");
    }

    validate_point_source(input);

    if (!input.initial_centers.empty()) {
        const std::size_t expected_centers = options.k * input.d;
        if (input.initial_centers.size() != expected_centers) {
            throw std::invalid_argument("input.initial_centers size does not match K * D");
        }
        for (const double value : input.initial_centers) {
            if (!std::isfinite(value)) {
                throw std::invalid_argument("non-finite value in input.initial_centers");
            }
        }
    }
}

// Fast-path row copy for validated point sources; validates finiteness on non-contiguous storage.
void copy_point_row(const KMeansInput& input, std::size_t point_idx, double* dst) {
    const std::size_t d = input.d;
    if (!input.storage) {
        std::copy_n(input.points.data() + point_idx * d, d, dst);
        return;
    }

    if (input.storage->contiguous_u8 && input.storage->u8 != nullptr) {
        const std::uint8_t* src = input.storage->u8 + point_idx * d;
        for (std::size_t j = 0; j < d; ++j) {
            dst[j] = static_cast<double>(src[j]);
        }
        return;
    }

    const auto& storage = *input.storage;
    for (std::size_t j = 0; j < d; ++j) {
        const double val = storage.value(point_idx, j);
        if (!std::isfinite(val)) {
            throw std::invalid_argument("non-finite value in input point source");
        }
        dst[j] = val;
    }
}

// Sparse partial Fisher-Yates sampling without replacement in O(K) time and memory.
// Note (DESIGN.md v1.2 §5): std::uniform_int_distribution output sequences may differ
// between libstdc++ and libc++; cross-machine/compiler comparisons must pass fixed
// --initial-centers.
std::vector<double> init_random_centers_unchecked(const KMeansInput& input,
                                                  std::size_t k,
                                                  std::uint64_t seed) {
    std::mt19937_64 rng(seed);
    std::unordered_map<std::size_t, std::size_t> swapped;
    swapped.reserve(k);

    std::vector<double> centers(k * input.d);
    for (std::size_t c = 0; c < k; ++c) {
        std::uniform_int_distribution<std::size_t> dist(c, input.n - 1);
        const std::size_t pick = dist(rng);

        const auto it_pick = swapped.find(pick);
        const std::size_t chosen_idx = (it_pick != swapped.end()) ? it_pick->second : pick;

        if (pick != c) {
            std::size_t val_c = c;
            const auto it_c = swapped.find(c);
            if (it_c != swapped.end()) {
                val_c = it_c->second;
                swapped.erase(it_c);
            }
            swapped[pick] = val_c;
        } else if (it_pick != swapped.end()) {
            swapped.erase(it_pick);
        }

        copy_point_row(input, chosen_idx, centers.data() + c * input.d);
    }
    return centers;
}

// Caller pre-allocates row_buf with size D when input uses non-contiguous storage.
template <typename RowFn>
void for_each_point_row(const KMeansInput& input,
                        std::vector<double>& row_buf,
                        RowFn&& fn) {
    const std::size_t n = input.n;
    const std::size_t d = input.d;

    if (!input.storage) {
        const double* base = input.points.data();
        for (std::size_t i = 0; i < n; ++i) {
            fn(i, base + i * d);
        }
        return;
    }

    if (input.storage->contiguous_u8 && input.storage->u8 != nullptr) {
        const std::uint8_t* base = input.storage->u8;
        for (std::size_t i = 0; i < n; ++i) {
            fn(i, base + i * d);
        }
        return;
    }

    const auto& storage = *input.storage;
    for (std::size_t i = 0; i < n; ++i) {
        for (std::size_t j = 0; j < d; ++j) {
            const double val = storage.value(i, j);
            if (!std::isfinite(val)) {
                throw std::invalid_argument("non-finite value in input.storage");
            }
            row_buf[j] = val;
        }
        fn(i, row_buf.data());
    }
}

template <typename T>
inline double squared_distance(const T* row, const double* center, std::size_t d) {
    double sum = 0.0;
    for (std::size_t j = 0; j < d; ++j) {
        const double diff = static_cast<double>(row[j]) - center[j];
        sum += diff * diff;
    }
    return sum;
}

// Standard K-means++ initialization in O(N * K * D) time (O(D) for K == 1;
// O(N * U * D + N + K * D) when U < K distinct points trigger degenerate early exit)
// and O(N + K * D) auxiliary memory (no N x K distance matrix).
// Note (DESIGN.md v1.2 §5): std::uniform_int_distribution and
// std::uniform_real_distribution output sequences may differ between libstdc++,
// libc++, and MSVC STL; cross-machine/compiler comparisons must pass fixed
// --initial-centers.
std::vector<double> init_kmeans_pp_centers_unchecked(const KMeansInput& input,
                                                     std::size_t k,
                                                     std::uint64_t seed) {
    const std::size_t n = input.n;
    const std::size_t d = input.d;

    std::mt19937_64 rng(seed);
    std::vector<double> centers(k * d);

    std::uniform_int_distribution<std::size_t> first_dist(0, n - 1);
    const std::size_t first_idx = first_dist(rng);
    copy_point_row(input, first_idx, centers.data());
    if (k == 1) {
        return centers;
    }

    std::vector<double> min_dist_sq(n, std::numeric_limits<double>::infinity());
    std::vector<std::uint8_t> is_chosen(n, 0);
    is_chosen[first_idx] = 1;
    min_dist_sq[first_idx] = 0.0;

    std::vector<double> row_buf;
    if (input.storage && !(input.storage->contiguous_u8 && input.storage->u8 != nullptr)) {
        row_buf.resize(d);
    }

    for (std::size_t c = 1; c < k; ++c) {
        const double* prev_center = centers.data() + (c - 1) * d;
        double sum_dist_sq = 0.0;
        std::size_t last_positive_idx = n;

        for_each_point_row(input, row_buf, [&](std::size_t i, const auto* row) {
            if (is_chosen[i] != 0) {
                return;
            }
            const double d2 = squared_distance(row, prev_center, d);
            if (!std::isfinite(d2) || d2 < 0.0) {
                throw std::runtime_error("non-finite squared distance in K-means++ initialization");
            }
            if (d2 < min_dist_sq[i]) {
                min_dist_sq[i] = d2;
            }
            const double cur_min = min_dist_sq[i];
            if (cur_min > 0.0) {
                sum_dist_sq += cur_min;
                last_positive_idx = i;
            }
        });

        if (!std::isfinite(sum_dist_sq) || sum_dist_sq < 0.0) {
            throw std::runtime_error("non-finite distance sum in K-means++ initialization");
        }

        if (sum_dist_sq > 0.0 && last_positive_idx < n) {
            std::uniform_real_distribution<double> wheel_dist(0.0, sum_dist_sq);
            const double threshold = wheel_dist(rng);

            std::size_t next_idx = last_positive_idx;
            double cumulative = 0.0;
            for (std::size_t i = 0; i < n; ++i) {
                // Chosen points always have min_dist_sq[i] == 0.0.
                if (!(min_dist_sq[i] > 0.0)) {
                    continue;
                }
                cumulative += min_dist_sq[i];
                if (threshold < cumulative) {
                    next_idx = i;
                    break;
                }
            }

            is_chosen[next_idx] = 1;
            min_dist_sq[next_idx] = 0.0;
            copy_point_row(input, next_idx, centers.data() + c * d);
        } else {
            // Degenerate sum(D(x)^2) == 0: min_dist_sq is monotonically non-increasing
            // and >= 0, so all remaining steps c .. k - 1 stay at sum == 0.
            // Collect unchosen indices once in O(N) and sample the remaining (k - c)
            // centers via partial Fisher-Yates in O(K - c), then exit early.
            std::vector<std::size_t> remaining;
            remaining.reserve(n - c);
            for (std::size_t i = 0; i < n; ++i) {
                if (is_chosen[i] == 0) {
                    remaining.push_back(i);
                }
            }
            const std::size_t rem_count = remaining.size();
            if (rem_count < k - c) {
                throw std::runtime_error("failed to select fallback centers in K-means++ initialization");
            }
            for (std::size_t offset = 0; c + offset < k; ++offset) {
                std::uniform_int_distribution<std::size_t> fallback_dist(offset, rem_count - 1);
                const std::size_t pick = fallback_dist(rng);
                std::swap(remaining[offset], remaining[pick]);
                copy_point_row(input, remaining[offset], centers.data() + (c + offset) * d);
            }
            return centers;
        }
    }

    return centers;
}

struct NearestCenter {
    std::size_t index;
    double dist_sq;
};

template <typename T>
inline NearestCenter find_nearest_center(const T* row,
                                         const double* centers,
                                         std::size_t k,
                                         std::size_t d) {
    std::size_t best_cluster = 0;
    double best_dist = squared_distance(row, centers, d);

    for (std::size_t c = 1; c < k; ++c) {
        const double dist_sq = squared_distance(row, centers + c * d, d);
        if (dist_sq < best_dist) {
            best_dist = dist_sq;
            best_cluster = c;
        }
    }
    return {best_cluster, best_dist};
}

}  // namespace

double point_at(const KMeansInput& input, std::size_t i, std::size_t j) {
    if (input.storage) {
        if (input.storage->contiguous_u8 && input.storage->u8 != nullptr) {
            return static_cast<double>(input.storage->u8[i * input.d + j]);
        }
        return input.storage->value(i, j);
    }
    return input.points[i * input.d + j];
}

std::vector<double> init_random_centers(const KMeansInput& input,
                                        std::size_t k,
                                        std::uint64_t seed) {
    validate_point_source(input);
    if (k == 0 || k > input.n) {
        throw std::invalid_argument("invalid K for init_random_centers: require 0 < K <= N");
    }
    if (k > kMaxDoubleElements / input.d) {
        throw std::invalid_argument("K * D overflows std::size_t in init_random_centers");
    }
    return init_random_centers_unchecked(input, k, seed);
}

std::vector<double> init_kmeans_pp_centers(const KMeansInput& input,
                                           std::size_t k,
                                           std::uint64_t seed) {
    validate_point_source(input);
    if (k == 0 || k > input.n) {
        throw std::invalid_argument("invalid K for init_kmeans_pp_centers: require 0 < K <= N");
    }
    if (k > kMaxDoubleElements / input.d) {
        throw std::invalid_argument("K * D overflows std::size_t in init_kmeans_pp_centers");
    }
    return init_kmeans_pp_centers_unchecked(input, k, seed);
}

std::optional<KMeansResult> run_sequential_kmeans(const KMeansInput& input,
                                                  const KMeansOptions& options) {
    const auto compute_start = Clock::now();
    const auto init_start = compute_start;

    validate_sequential_input(input, options);

    const std::size_t n = input.n;
    const std::size_t d = input.d;
    const std::size_t k = options.k;

    std::vector<double> centers;
    if (!input.initial_centers.empty()) {
        centers = input.initial_centers;
    } else if (options.init == "random") {
        centers = init_random_centers_unchecked(input, k, options.seed);
    } else if (options.init == "kmeans++") {
        centers = init_kmeans_pp_centers_unchecked(input, k, options.seed);
    } else {
        throw std::invalid_argument("unsupported K-means initializer: " + options.init);
    }

    std::vector<double> sums(k * d, 0.0);
    std::vector<std::size_t> counts(k, 0);
    std::vector<std::size_t> labels(n, 0);
    std::vector<double> row_buf;
    if (input.storage && !(input.storage->contiguous_u8 && input.storage->u8 != nullptr)) {
        row_buf.resize(d);
    }

    std::vector<double> inertia_trace;
    inertia_trace.reserve(static_cast<std::size_t>(options.max_iter));

    KMeansTiming timing{};
    timing.init_ms = elapsed_ms(init_start, Clock::now());

    int iterations = 0;
    bool converged = false;

    const auto iter_wall_start = Clock::now();
    for (int iter = 0; iter < options.max_iter; ++iter) {
        // Zero buffers before assignment scope to match lloyd.cpp timing boundaries.
        std::fill(sums.begin(), sums.end(), 0.0);
        std::fill(counts.begin(), counts.end(), 0);

        // Fused 1-pass assignment + accumulation (accumulation_ms stays 0 per v1.2).
        const auto assign_start = Clock::now();
        const double* centers_ptr = centers.data();
        bool non_finite_dist = false;

        for_each_point_row(input, row_buf, [&](std::size_t i, const auto* row) {
            const NearestCenter nearest = find_nearest_center(row, centers_ptr, k, d);
            if (!std::isfinite(nearest.dist_sq)) {
                non_finite_dist = true;
            }
            labels[i] = nearest.index;
            ++counts[nearest.index];

            double* sum_row = sums.data() + nearest.index * d;
            for (std::size_t j = 0; j < d; ++j) {
                sum_row[j] += static_cast<double>(row[j]);
            }
        });
        if (non_finite_dist) {
            throw std::runtime_error("non-finite squared distance in sequential K-means");
        }
        timing.assignment_ms += elapsed_ms(assign_start, Clock::now());

        // Centroid update and max Euclidean displacement.
        const auto update_start = Clock::now();
        std::size_t count_sum = 0;
        double max_shift = 0.0;

        for (std::size_t c = 0; c < k; ++c) {
            const std::size_t count = counts[c];
            count_sum += count;
            if (count == 0) {
                // Empty cluster policy: retain previous centroid (shift = 0).
                continue;
            }

            const double count_d = static_cast<double>(count);
            const std::size_t offset = c * d;
            double shift_sq = 0.0;
            for (std::size_t j = 0; j < d; ++j) {
                const double sum_val = sums[offset + j];
                if (!std::isfinite(sum_val)) {
                    throw std::runtime_error("non-finite cluster sum in sequential K-means");
                }
                const double next_val = sum_val / count_d;
                if (!std::isfinite(next_val)) {
                    throw std::runtime_error("non-finite centroid update in sequential K-means");
                }
                const double diff = next_val - centers[offset + j];
                shift_sq += diff * diff;
                centers[offset + j] = next_val;
            }

            const double shift = std::sqrt(shift_sq);
            if (!std::isfinite(shift_sq) || !std::isfinite(shift)) {
                throw std::runtime_error("non-finite centroid shift in sequential K-means");
            }
            if (shift > max_shift) {
                max_shift = shift;
            }
        }

        if (count_sum != n) {
            throw std::runtime_error("cluster count sum mismatch in sequential K-means");
        }
        timing.merge_update_ms += elapsed_ms(update_start, Clock::now());

        // SSE trace: fixed labels from this iteration evaluated against updated centers.
        double iter_sse = 0.0;
        centers_ptr = centers.data();
        for_each_point_row(input, row_buf, [&](std::size_t i, const auto* row) {
            const std::size_t c = labels[i];
            iter_sse += squared_distance(row, centers_ptr + c * d, d);
        });
        if (!std::isfinite(iter_sse) || iter_sse < 0.0) {
            throw std::runtime_error("invalid inertia trace value in sequential K-means");
        }
        inertia_trace.push_back(iter_sse);

        iterations = iter + 1;
        converged = (max_shift <= options.tol);
        if (!options.fixed_iterations && converged) {
            break;
        }
    }
    timing.iteration_wall_ms = elapsed_ms(iter_wall_start, Clock::now());

    // Final assignment pass against final centroids (always executed, even on max_iter).
    const auto final_start = Clock::now();
    double final_inertia = 0.0;
    const double* final_centers_ptr = centers.data();
    for_each_point_row(input, row_buf, [&](std::size_t i, const auto* row) {
        const NearestCenter nearest = find_nearest_center(row, final_centers_ptr, k, d);
        labels[i] = nearest.index;
        final_inertia += nearest.dist_sq;
    });
    if (!std::isfinite(final_inertia) || final_inertia < 0.0) {
        throw std::runtime_error("invalid final inertia in sequential K-means");
    }
    timing.final_assignment_ms = elapsed_ms(final_start, Clock::now());
    timing.compute_ms = elapsed_ms(compute_start, Clock::now());

    KMeansResult result{};
    result.threads_actual = 1;
    result.iterations = iterations;
    result.converged = converged;
    result.inertia = final_inertia;
    result.timing = timing;
    result.inertia_trace = std::move(inertia_trace);

    if (options.emit_solution) {
        KMeansSolution sol;
        sol.labels = std::move(labels);
        sol.centroids = std::move(centers);
        result.solution = std::move(sol);
    }

    return result;
}

}  // namespace group89
