// H-02 (TV2) — Step 1 scaffold per docs/DESIGN.md v1.2.
// Input validation and point_at() are implemented; init_random_centers() and Lloyd loop
// are intentional placeholders returning empty / std::nullopt until P2–P3.

#include "group89/sequential.hpp"
#include "group89/parallel.hpp"

#include <cmath>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <stdexcept>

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
    // Placeholder (H-02 P2): sampling without replacement with std::mt19937_64(seed)
    // per docs/DESIGN.md v1.2 is intentionally left unimplemented in Step 1.
    (void)input;
    (void)k;
    (void)seed;
    return {};
}

std::optional<KMeansResult> run_sequential_kmeans(const KMeansInput& input,
                                                  const KMeansOptions& options) {
    validate_sequential_input(input, options);

    if (input.initial_centers.empty()) {
        if (options.init == "random") {
            const auto centers = init_random_centers(input, options.k, options.seed);
            if (centers.empty()) {
                // Placeholder (H-02 P2): random initializer not implemented yet.
                return std::nullopt;
            }
        } else if (options.init == "kmeans++") {
            // Pending H-05.
            return std::nullopt;
        } else {
            throw std::invalid_argument("unsupported K-means initializer: " + options.init);
        }
    }

    // Placeholder (H-02 P3): fused 1-pass sequential Lloyd loop, inertia_trace,
    // final_assignment, and KMeansTiming per docs/DESIGN.md v1.2 not implemented yet.
    return std::nullopt;
}

}  // namespace group89
