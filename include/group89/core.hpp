#pragma once

#include <cstddef>
#include <cstdint>
#include <optional>
#include <memory>
#include <string>
#include <vector>

namespace group89 {

struct DotInput {
    std::vector<double> left;
    std::vector<double> right;
};

struct DotOptions {
    std::string variant;
    int threads;
};

struct PointStorage;

struct KMeansInput {
    std::size_t n;
    std::size_t d;
    std::vector<double> points;
    std::vector<double> initial_centers;  // Empty means use the selected initializer.
    std::shared_ptr<PointStorage> storage{}; // Optional read-only uint8 row-major view.
};

struct KMeansOptions {
    std::string variant;
    int threads;
    std::size_t k;
    std::string init;
    std::uint64_t seed;
    int max_iter;
    double tol;
    bool emit_solution;
    bool fixed_iterations = false;
};

struct KMeansTiming {
    double init_ms;
    double assignment_ms;
    double accumulation_ms;
    double merge_update_ms;
    double iteration_wall_ms;
    double compute_ms;
    double final_assignment_ms = 0;
};

struct DotResult {
    double result;
    double compute_ms;
    int threads_actual;
};

struct KMeansSolution {
    std::vector<std::size_t> labels;
    std::vector<double> centroids;  // K x D, row-major.
};

struct KMeansResult {
    int threads_actual;
    int iterations;
    bool converged;
    double inertia;
    KMeansTiming timing;
    std::optional<std::vector<double>> inertia_trace;
    std::optional<KMeansSolution> solution;
};

std::optional<DotResult> run_dot_product(const DotInput& input, const DotOptions& options);
std::optional<KMeansResult> run_kmeans(const KMeansInput& input, const KMeansOptions& options);

}  // namespace group89
