// H-02 (TV2) — Standalone C++17 correctness unit tests for sequential K-means
// (docs/DESIGN.md v1.2). Compiles and runs directly on Windows MinGW and Linux
// without linking POSIX-only src/kmeans/parallel/storage.cpp (<sys/mman.h>).
//
// Build & run example (Windows MinGW PowerShell):
//   $env:PATH = "C:\Strawberry\c\bin;$env:PATH"
//   g++ -std=c++17 -O3 -DNDEBUG -Wall -Wextra -Wpedantic -Iinclude `
//       tests/correctness/test_sequential_kmeans.cpp `
//       src/kmeans/sequential/sequential.cpp src/common/input.cpp `
//       -o $env:TEMP\test_sequential_kmeans.exe
//   & "$env:TEMP\test_sequential_kmeans.exe"

#include "group89/core.hpp"
#include "group89/parallel.hpp"
#include "group89/sequential.hpp"

#include <cmath>
#include <cstddef>
#include <cstdint>
#include <exception>
#include <iostream>
#include <limits>
#include <memory>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace group89 {

// Minimal test-only PointStorage::value() stub so this harness links without
// POSIX-only src/kmeans/parallel/storage.cpp. Supports:
//   - dtype == "nan_test": injects quiet_NaN() to test non-finite storage rejection.
//   - layout == "soa", dtype == "u8": decodes column-major uint8 buffer.
//   - default ("aos", "u8"): decodes row-major uint8 buffer.
struct StreamFile {};

double PointStorage::value(std::size_t i, std::size_t j) const {
    if (dtype == "nan_test") {
        return std::numeric_limits<double>::quiet_NaN();
    }
    if (!u8) {
        return std::numeric_limits<double>::quiet_NaN();
    }
    if (layout == "soa") {
        const std::size_t stride = physical_rows ? physical_rows : rows;
        return static_cast<double>(u8[j * stride + i]);
    }
    return static_cast<double>(u8[i * dimensions + j]);
}

}  // namespace group89

namespace {

using namespace group89;

int g_tests_run = 0;
int g_tests_failed = 0;

void fail_check(const char* expr, int line, const std::string& msg = "") {
    std::ostringstream oss;
    oss << "CHECK FAILED at line " << line << ": " << expr;
    if (!msg.empty()) {
        oss << " (" << msg << ")";
    }
    throw std::runtime_error(oss.str());
}

#define CHECK(cond)                                              \
    do {                                                         \
        if (!(cond)) {                                           \
            fail_check(#cond, __LINE__);                         \
        }                                                        \
    } while (false)

#define CHECK_NEAR(actual, expected, tol)                                                \
    do {                                                                                 \
        const double a_val = (actual);                                                   \
        const double e_val = (expected);                                                 \
        if (!std::isfinite(a_val) || std::fabs(a_val - e_val) > (tol)) {                 \
            std::ostringstream oss;                                                      \
            oss << "actual=" << a_val << ", expected=" << e_val << ", tol=" << (tol);    \
            fail_check(#actual " ~= " #expected, __LINE__, oss.str());                   \
        }                                                                                \
    } while (false)

template <typename Fn>
void check_throws_invalid_arg(Fn&& fn, const char* label, int line) {
    try {
        fn();
    } catch (const std::invalid_argument&) {
        return;
    } catch (const std::exception& ex) {
        fail_check(label, line, std::string("expected std::invalid_argument, got: ") + ex.what());
    }
    fail_check(label, line, "expected std::invalid_argument, but no exception was thrown");
}

#define CHECK_INVALID_ARG(expr) check_throws_invalid_arg([&]() { (void)(expr); }, #expr, __LINE__)

template <typename Fn>
void check_throws_runtime_error(Fn&& fn, const char* label, int line) {
    try {
        fn();
    } catch (const std::runtime_error&) {
        return;
    } catch (const std::exception& ex) {
        fail_check(label, line, std::string("expected std::runtime_error, got: ") + ex.what());
    }
    fail_check(label, line, "expected std::runtime_error, but no exception was thrown");
}

#define CHECK_RUNTIME_ERROR(expr) check_throws_runtime_error([&]() { (void)(expr); }, #expr, __LINE__)

KMeansOptions make_default_options(std::size_t k) {
    KMeansOptions opt{};
    opt.variant = "seq";
    opt.threads = 1;
    opt.k = k;
    opt.init = "random";
    opt.seed = 42;
    opt.max_iter = 100;
    opt.tol = 1e-6;
    opt.emit_solution = true;
    opt.fixed_iterations = false;
    return opt;
}

void check_timing_valid(const KMeansTiming& t) {
    CHECK(std::isfinite(t.init_ms) && t.init_ms >= 0.0);
    CHECK(std::isfinite(t.assignment_ms) && t.assignment_ms >= 0.0);
    CHECK(std::isfinite(t.accumulation_ms) && t.accumulation_ms == 0.0);
    CHECK(std::isfinite(t.merge_update_ms) && t.merge_update_ms >= 0.0);
    CHECK(std::isfinite(t.iteration_wall_ms) && t.iteration_wall_ms >= 0.0);
    CHECK(std::isfinite(t.final_assignment_ms) && t.final_assignment_ms >= 0.0);
    CHECK(std::isfinite(t.compute_ms) && t.compute_ms >= 0.0);
}

// 1. Hand-verifiable known clusters (including multi-iteration convergence & emit_solution=false).
void test_known_clusters() {
    // Cluster 0 around (1, 1): (0,0), (2,0), (0,2), (2,2) -> mean (1,1), SSE = 4 * 2 = 8
    // Cluster 1 around (11, 11): (10,10), (12,10), (10,12), (12,12) -> mean (11,11), SSE = 8
    // Total SSE = 16.
    KMeansInput input{};
    input.n = 8;
    input.d = 2;
    input.points = {
        0.0, 0.0,  2.0, 0.0,  0.0, 2.0,  2.0, 2.0,
        10.0, 10.0, 12.0, 10.0, 10.0, 12.0, 12.0, 12.0
    };
    input.initial_centers = {0.0, 0.0, 10.0, 10.0};

    auto opt = make_default_options(2);
    opt.tol = 1e-9;

    const auto res = run_sequential_kmeans(input, opt);
    CHECK(res.has_value());
    CHECK(res->threads_actual == 1);
    CHECK(res->converged);
    // Iter 1: centers move (0,0)->(1,1) and (10,10)->(11,11), shift = sqrt(2) > 1e-9.
    // Iter 2: centers stay (1,1) and (11,11), shift = 0 <= 1e-9 -> stop.
    CHECK(res->iterations == 2);
    CHECK_NEAR(res->inertia, 16.0, 1e-12);
    CHECK(res->inertia_trace.has_value());
    CHECK(res->inertia_trace->size() == 2);
    CHECK_NEAR((*res->inertia_trace)[0], 16.0, 1e-12);
    CHECK_NEAR((*res->inertia_trace)[1], 16.0, 1e-12);
    check_timing_valid(res->timing);

    CHECK(res->solution.has_value());
    const std::vector<std::size_t> expected_labels = {0, 0, 0, 0, 1, 1, 1, 1};
    CHECK(res->solution->labels == expected_labels);
    CHECK(res->solution->centroids.size() == 4);
    CHECK_NEAR(res->solution->centroids[0], 1.0, 1e-12);
    CHECK_NEAR(res->solution->centroids[1], 1.0, 1e-12);
    CHECK_NEAR(res->solution->centroids[2], 11.0, 1e-12);
    CHECK_NEAR(res->solution->centroids[3], 11.0, 1e-12);

    // emit_solution = false must omit solution while keeping inertia identical.
    opt.emit_solution = false;
    const auto res_no_sol = run_sequential_kmeans(input, opt);
    CHECK(res_no_sol.has_value());
    CHECK(!res_no_sol->solution.has_value());
    CHECK_NEAR(res_no_sol->inertia, 16.0, 1e-12);
}

// 2. K = 1: single cluster equals exact global mean.
void test_k_equals_1() {
    KMeansInput input{};
    input.n = 4;
    input.d = 3;
    input.points = {
        1.0, 2.0, 3.0,
        3.0, 4.0, 5.0,
        5.0, 6.0, 7.0,
        7.0, 8.0, 9.0
    };
    // Mean = (4, 5, 6). Squared dists: 3*(9+1+1+9) = 60.
    input.initial_centers = {0.0, 0.0, 0.0};

    auto opt = make_default_options(1);
    opt.tol = 1e-12;
    const auto res = run_sequential_kmeans(input, opt);
    CHECK(res.has_value());
    CHECK(res->converged);
    CHECK(res->iterations == 2);
    CHECK_NEAR(res->inertia, 60.0, 1e-12);
    CHECK(res->solution.has_value());
    for (std::size_t label : res->solution->labels) {
        CHECK(label == 0);
    }
    CHECK_NEAR(res->solution->centroids[0], 4.0, 1e-12);
    CHECK_NEAR(res->solution->centroids[1], 5.0, 1e-12);
    CHECK_NEAR(res->solution->centroids[2], 6.0, 1e-12);
}

// 3. K = N: distinct points with fixed centers and with random init.
void test_k_equals_n() {
    KMeansInput input{};
    input.n = 4;
    input.d = 2;
    input.points = {
        0.0, 0.0,
        5.0, 0.0,
        0.0, 5.0,
        5.0, 5.0
    };

    // Fixed centers == points -> 1 iter, inertia == 0.
    input.initial_centers = input.points;
    auto opt = make_default_options(4);
    opt.tol = 0.0;
    const auto res_fixed = run_sequential_kmeans(input, opt);
    CHECK(res_fixed.has_value());
    CHECK(res_fixed->converged);
    CHECK(res_fixed->iterations == 1);
    CHECK_NEAR(res_fixed->inertia, 0.0, 1e-12);
    CHECK(res_fixed->solution.has_value());
    CHECK(res_fixed->solution->labels == (std::vector<std::size_t>{0, 1, 2, 3}));

    // Random init without replacement for K == N -> every point picked once, inertia == 0.
    input.initial_centers.clear();
    opt.seed = 999;
    const auto res_rand = run_sequential_kmeans(input, opt);
    CHECK(res_rand.has_value());
    CHECK(res_rand->converged);
    CHECK(res_rand->iterations == 1);
    CHECK_NEAR(res_rand->inertia, 0.0, 1e-12);
    CHECK(res_rand->solution.has_value());
    std::set<std::size_t> unique_labels(res_rand->solution->labels.begin(),
                                        res_rand->solution->labels.end());
    CHECK(unique_labels.size() == 4);
}

// 4. Empty cluster policy (v1.2 §2): retain previous centroid unchanged (shift = 0).
void test_empty_cluster_retention() {
    KMeansInput input{};
    input.n = 3;
    input.d = 2;
    input.points = {0.0, 0.0, 3.0, 0.0, 0.0, 3.0};
    // Center 1 at (100, 100) attracts 0 points; center 0 moves to (1, 1).
    // SSE to (1,1): (1+1) + (4+1) + (1+4) = 12.
    input.initial_centers = {0.0, 0.0, 100.0, 100.0};

    auto opt = make_default_options(2);
    opt.tol = 1e-12;
    const auto res = run_sequential_kmeans(input, opt);
    CHECK(res.has_value());
    CHECK(res->converged);
    CHECK_NEAR(res->inertia, 12.0, 1e-12);
    CHECK(res->solution.has_value());
    CHECK(res->solution->labels == (std::vector<std::size_t>{0, 0, 0}));
    CHECK_NEAR(res->solution->centroids[0], 1.0, 1e-12);
    CHECK_NEAR(res->solution->centroids[1], 1.0, 1e-12);
    // Empty cluster 1 must stay at (100.0, 100.0).
    CHECK_NEAR(res->solution->centroids[2], 100.0, 1e-12);
    CHECK_NEAR(res->solution->centroids[3], 100.0, 1e-12);
}

// 5. Tie-breaking (v1.2 §1): lowest cluster index wins exact distance ties.
void test_tie_breaking_lowest_index() {
    // Point 0 at (0, 0) is equidistant (dist^2 = 1) to centers (-1,0) and (1,0),
    // and farther (dist^2 = 100) from (10, 0).
    // Put center 0 far at (10,0), center 1 at (-1,0), center 2 at (1,0):
    // Point (0,0) ties between cluster 1 and cluster 2 -> must pick cluster 1.
    KMeansInput input{};
    input.n = 3;
    input.d = 2;
    input.points = {
        10.0, 0.0,  // assigned to cluster 0
        0.0, 0.0,   // exact tie between cluster 1 (-1,0) and cluster 2 (1,0) -> cluster 1
        2.0, 0.0    // closest to cluster 2 (1,0)
    };
    input.initial_centers = {10.0, 0.0, -1.0, 0.0, 1.0, 0.0};

    auto opt = make_default_options(3);
    opt.max_iter = 1;
    const auto res = run_sequential_kmeans(input, opt);
    CHECK(res.has_value());
    CHECK(res->solution.has_value());
    // After iter 1: cluster 0=(10,0), cluster 1=(0,0), cluster 2=(2,0).
    // Final assignment: (10,0)->0, (0,0)->1, (2,0)->2, inertia = 0.
    CHECK(res->solution->labels == (std::vector<std::size_t>{0, 1, 2}));
    CHECK_NEAR(res->inertia, 0.0, 1e-12);

    // Direct 3-way tie at final_assignment: all centers equal at (0,0) except shifted by 0.
    KMeansInput tie_input{};
    tie_input.n = 3;
    tie_input.d = 1;
    tie_input.points = {0.0, 0.0, 0.0};
    tie_input.initial_centers = {1.0, -1.0, 1.0};
    auto opt2 = make_default_options(3);
    opt2.max_iter = 1;
    const auto res2 = run_sequential_kmeans(tie_input, opt2);
    CHECK(res2.has_value());
    CHECK(res2->solution.has_value());
    // All 3 points tie between c0=1, c1=-1, c2=1 -> lowest index 0 wins,
    // so c0 updates to 0.0 while c1=-1, c2=1 stay empty; final labels all 0, inertia=0.
    CHECK(res2->solution->labels == (std::vector<std::size_t>{0, 0, 0}));
    CHECK_NEAR(res2->solution->centroids[0], 0.0, 1e-12);
    CHECK_NEAR(res2->solution->centroids[1], -1.0, 1e-12);
    CHECK_NEAR(res2->solution->centroids[2], 1.0, 1e-12);
    CHECK_NEAR(res2->inertia, 0.0, 1e-12);
}

// 6. Duplicate points: no crash/NaN, inertia == 0, converged.
void test_duplicate_points() {
    KMeansInput input{};
    input.n = 6;
    input.d = 2;
    input.points = {
        3.5, -2.5,  3.5, -2.5,  3.5, -2.5,
        3.5, -2.5,  3.5, -2.5,  3.5, -2.5
    };

    auto opt = make_default_options(3);
    opt.tol = 0.0;
    opt.seed = 7;
    const auto res = run_sequential_kmeans(input, opt);
    CHECK(res.has_value());
    CHECK(res->converged);
    CHECK(res->iterations == 1);
    CHECK_NEAR(res->inertia, 0.0, 1e-12);
    CHECK(res->solution.has_value());
    // All 3 random centers are (3.5, -2.5) -> tie-break picks cluster 0 for all points.
    CHECK(res->solution->labels == (std::vector<std::size_t>{0, 0, 0, 0, 0, 0}));
}

// 7. fixed_iterations, max_iter cap, and tol = 0.
void test_fixed_iterations_and_tol_zero() {
    KMeansInput input{};
    input.n = 4;
    input.d = 1;
    input.points = {0.0, 2.0, 10.0, 12.0};
    // Start already at exact means (1.0, 11.0) -> shift = 0 on iter 1.
    input.initial_centers = {1.0, 11.0};

    // tol = 0, fixed_iterations = false -> stops at iter 1, converged = true.
    auto opt = make_default_options(2);
    opt.tol = 0.0;
    opt.max_iter = 5;
    opt.fixed_iterations = false;
    const auto res_early = run_sequential_kmeans(input, opt);
    CHECK(res_early.has_value());
    CHECK(res_early->converged);
    CHECK(res_early->iterations == 1);
    CHECK(res_early->inertia_trace.has_value());
    CHECK(res_early->inertia_trace->size() == 1);
    CHECK_NEAR(res_early->inertia, 4.0, 1e-12);

    // tol = 0, fixed_iterations = true -> runs all 5 updates, converged = true on last iter.
    opt.fixed_iterations = true;
    const auto res_fixed = run_sequential_kmeans(input, opt);
    CHECK(res_fixed.has_value());
    CHECK(res_fixed->converged);
    CHECK(res_fixed->iterations == 5);
    CHECK(res_fixed->inertia_trace.has_value());
    CHECK(res_fixed->inertia_trace->size() == 5);
    CHECK_NEAR(res_fixed->inertia, 4.0, 1e-12);

    // Non-converged at max_iter = 1 (initial centers shifted from means), final_assignment
    // must still use the updated centers.
    input.initial_centers = {0.0, 10.0};
    opt.fixed_iterations = false;
    opt.max_iter = 1;
    opt.tol = 1e-9;
    const auto res_cap = run_sequential_kmeans(input, opt);
    CHECK(res_cap.has_value());
    CHECK(!res_cap->converged);
    CHECK(res_cap->iterations == 1);
    CHECK(res_cap->inertia_trace->size() == 1);
    CHECK_NEAR(res_cap->inertia, 4.0, 1e-12);
    CHECK_NEAR(res_cap->solution->centroids[0], 1.0, 1e-12);
    CHECK_NEAR(res_cap->solution->centroids[1], 11.0, 1e-12);
}

// 8. init_random_centers: sampling without replacement, determinism, seed sensitivity,
//    and initial_centers priority over options.init.
void test_init_random_centers() {
    KMeansInput input{};
    input.n = 50;
    input.d = 2;
    input.points.resize(input.n * input.d);
    for (std::size_t i = 0; i < input.n; ++i) {
        input.points[i * 2] = static_cast<double>(i);
        input.points[i * 2 + 1] = static_cast<double>(i * 10);
    }

    // Check K = 1, K = 8, K = N = 50 for distinctness and valid source coordinates.
    for (const std::size_t k : {std::size_t{1}, std::size_t{8}, std::size_t{50}}) {
        const auto c1 = init_random_centers(input, k, 12345ULL);
        const auto c2 = init_random_centers(input, k, 12345ULL);
        CHECK(c1.size() == k * input.d);
        CHECK(c1 == c2);  // Deterministic for same seed.

        std::set<std::size_t> seen_indices;
        for (std::size_t c = 0; c < k; ++c) {
            const double x = c1[c * 2];
            const double y = c1[c * 2 + 1];
            const auto idx = static_cast<std::size_t>(std::llround(x));
            CHECK(idx < input.n);
            CHECK_NEAR(x, static_cast<double>(idx), 0.0);
            CHECK_NEAR(y, static_cast<double>(idx * 10), 0.0);
            CHECK(seen_indices.insert(idx).second);  // Strictly without replacement.
        }
        CHECK(seen_indices.size() == k);
    }

    // Different seeds should produce different center sequences for N=50, K=8.
    const auto c_a = init_random_centers(input, 8, 1ULL);
    const auto c_b = init_random_centers(input, 8, 2ULL);
    CHECK(c_a != c_b);

    // Priority of initial_centers even when options.init == "kmeans++".
    KMeansInput prio_input{};
    prio_input.n = 4;
    prio_input.d = 1;
    prio_input.points = {0.0, 2.0, 10.0, 12.0};
    prio_input.initial_centers = {1.0, 11.0};
    auto opt = make_default_options(2);
    opt.init = "kmeans++";
    opt.seed = 777;
    const auto res_prio = run_sequential_kmeans(prio_input, opt);
    CHECK(res_prio.has_value());
    CHECK_NEAR(res_prio->inertia, 4.0, 1e-12);
}

// 9. PointStorage u8 (contiguous_u8 fast path AND non-contiguous SoA path) + NaN storage error.
void test_u8_storage() {
    const std::size_t n = 6;
    const std::size_t d = 2;
    const std::vector<std::uint8_t> aos_u8 = {
        10, 10,  12, 10,  11, 12,
        200, 200, 202, 200, 201, 202
    };

    // Baseline using input.points (double).
    KMeansInput ref_input{};
    ref_input.n = n;
    ref_input.d = d;
    ref_input.points.reserve(n * d);
    for (std::uint8_t b : aos_u8) {
        ref_input.points.push_back(static_cast<double>(b));
    }
    ref_input.initial_centers = {10.0, 10.0, 200.0, 200.0};

    auto opt = make_default_options(2);
    opt.tol = 1e-12;
    const auto ref_res = run_sequential_kmeans(ref_input, opt);
    CHECK(ref_res.has_value());

    // A) Contiguous u8 AoS view (fast path).
    KMeansInput u8_input{};
    u8_input.n = n;
    u8_input.d = d;
    u8_input.initial_centers = ref_input.initial_centers;
    u8_input.storage = std::make_shared<PointStorage>();
    u8_input.storage->u8 = aos_u8.data();
    u8_input.storage->rows = n;
    u8_input.storage->dimensions = d;
    u8_input.storage->physical_rows = n;
    u8_input.storage->dtype = "u8";
    u8_input.storage->layout = "aos";
    u8_input.storage->contiguous_u8 = true;

    for (std::size_t i = 0; i < n; ++i) {
        for (std::size_t j = 0; j < d; ++j) {
            CHECK_NEAR(point_at(u8_input, i, j), point_at(ref_input, i, j), 0.0);
        }
    }
    const auto u8_res = run_sequential_kmeans(u8_input, opt);
    CHECK(u8_res.has_value());
    CHECK(u8_res->iterations == ref_res->iterations);
    CHECK(u8_res->converged == ref_res->converged);
    CHECK_NEAR(u8_res->inertia, ref_res->inertia, 0.0);
    CHECK(u8_res->solution->labels == ref_res->solution->labels);
    CHECK(u8_res->solution->centroids == ref_res->solution->centroids);

    // Random init on contiguous_u8 must match input.points bit-for-bit for same seed.
    CHECK(init_random_centers(u8_input, 2, 42ULL) == init_random_centers(ref_input, 2, 42ULL));

    // B) Non-contiguous SoA u8 view (calls PointStorage::value()).
    std::vector<std::uint8_t> soa_u8(n * d);
    for (std::size_t i = 0; i < n; ++i) {
        for (std::size_t j = 0; j < d; ++j) {
            soa_u8[j * n + i] = aos_u8[i * d + j];
        }
    }
    KMeansInput soa_input{};
    soa_input.n = n;
    soa_input.d = d;
    soa_input.initial_centers = ref_input.initial_centers;
    soa_input.storage = std::make_shared<PointStorage>();
    soa_input.storage->u8 = soa_u8.data();
    soa_input.storage->rows = n;
    soa_input.storage->dimensions = d;
    soa_input.storage->physical_rows = n;
    soa_input.storage->dtype = "u8";
    soa_input.storage->layout = "soa";
    soa_input.storage->contiguous_u8 = false;

    const auto soa_res = run_sequential_kmeans(soa_input, opt);
    CHECK(soa_res.has_value());
    CHECK_NEAR(soa_res->inertia, ref_res->inertia, 0.0);
    CHECK(soa_res->solution->labels == ref_res->solution->labels);
    CHECK(soa_res->solution->centroids == ref_res->solution->centroids);
    CHECK(init_random_centers(soa_input, 2, 42ULL) == init_random_centers(ref_input, 2, 42ULL));

    // C) Non-finite value returned by storage->value() must throw std::invalid_argument.
    KMeansInput nan_storage_input = soa_input;
    nan_storage_input.storage = std::make_shared<PointStorage>(*soa_input.storage);
    nan_storage_input.storage->dtype = "nan_test";
    CHECK_INVALID_ARG(init_random_centers(nan_storage_input, 2, 42ULL));
    CHECK_INVALID_ARG(run_sequential_kmeans(nan_storage_input, opt));
}

// Test the initializer separately: Lloyd can mask bad initial centers.
void test_pp_centers() {
    KMeansInput x{4, 2, {0,0, 1,0, 10,10, 11,10}, {}};
    CHECK_INVALID_ARG(init_kmeans_pp_centers(x, 0, 42));
    CHECK_INVALID_ARG(init_kmeans_pp_centers(x, 5, 42));
    for (std::size_t k : {1u, 2u, 4u}) {
        auto c = init_kmeans_pp_centers(x, k, 42);
        CHECK(c == init_kmeans_pp_centers(x, k, 42));
        CHECK(c.size() == k * x.d);
        std::set<std::vector<double>> rows{{0,0},{1,0},{10,10},{11,10}};
        for (std::size_t j = 0; j < c.size(); j += 2) {
            CHECK(rows.erase(std::vector<double>{c[j], c[j+1]}) == 1);
        }
        auto opt = make_default_options(k);
        opt.init = "kmeans++";
        auto result = run_sequential_kmeans(x, opt);
        CHECK(result && result->solution && result->converged);
        CHECK(result->solution->centroids.size() == 2*k);
        if (k == x.n) CHECK(result->inertia == 0);
        if (k == 1) CHECK(result->solution->centroids == std::vector<double>({5.5,5}));
    }
    for (double bad : {std::numeric_limits<double>::infinity(),
                       std::numeric_limits<double>::quiet_NaN()}) {
        x.points.back() = bad;
        CHECK_INVALID_ARG(init_kmeans_pp_centers(x, 2, 42));
    }
}

void test_pp_zero_weight() {
    KMeansInput x{4, 1, {3,3,9,9}, {}};
    auto c = init_kmeans_pp_centers(x, 4, 89);
    CHECK(c.size() == 4 && c[0] != c[1]);
    CHECK(std::multiset<double>(c.begin(), c.end()) == std::multiset<double>({3,3,9,9}));
    x.points.assign(4, 7);
    auto opt = make_default_options(3);
    opt.init = "kmeans++";
    CHECK(init_kmeans_pp_centers(x, 3, opt.seed) == std::vector<double>(3, 7));
    auto r = run_sequential_kmeans(x, opt);
    CHECK(r && r->solution && r->inertia == 0 && r->converged);
    CHECK(r->solution->labels == std::vector<std::size_t>(4, 0));
    CHECK(r->solution->centroids == std::vector<double>(3, 7));
}

void test_pp_override_and_stop() {
    KMeansInput x{4, 1, {0,2,10,12}, {0,10,99}};
    auto opt = make_default_options(3);
    opt.init = "kmeans++";
    opt.max_iter = 1;
    auto r = run_sequential_kmeans(x, opt);
    CHECK(r && r->solution && !r->converged && r->iterations == 1);
    CHECK(r->solution->centroids == std::vector<double>({1,11,99}));
    CHECK(r->solution->labels == std::vector<std::size_t>({0,0,1,1}));
    CHECK(r->inertia == 4);
    opt.seed = 99;
    opt.tol = 1;
    opt.max_iter = 10;
    auto stopped = run_sequential_kmeans(x, opt);
    CHECK(stopped && stopped->solution && stopped->converged && stopped->iterations == 1);
    CHECK(stopped->solution->centroids == r->solution->centroids);
}

void test_pp_end_to_end() {
    KMeansInput input{};
    input.n = 4;
    input.d = 2;
    input.points = {0.0, 0.0, 1.0, 0.0, 10.0, 10.0, 11.0, 10.0};

    auto opt = make_default_options(2);
    opt.init = "kmeans++";
    const auto res = run_sequential_kmeans(input, opt);
    CHECK(res && res->solution && res->converged);
    CHECK_NEAR(res->inertia, 1.0, 1e-12);
    const auto& labels = res->solution->labels;
    CHECK(labels.size() == 4 && labels[0] == labels[1] && labels[2] == labels[3]);
    CHECK(labels[0] != labels[2]);
    input.initial_centers = init_kmeans_pp_centers(input, 2, opt.seed);
    auto replay = run_sequential_kmeans(input, opt);
    CHECK(replay && replay->solution && replay->solution->labels == labels);
    CHECK(replay->solution->centroids == res->solution->centroids);
    CHECK(replay->iterations == res->iterations && replay->inertia == res->inertia);
}

// H-05 edge 1: u8 AoS (contiguous_u8), SoA (storage.value()), and nan_test directly through K-means++.
void test_pp_u8_storage_and_nan() {
    const std::size_t n = 6;
    const std::size_t d = 2;
    const std::vector<std::uint8_t> aos_u8 = {
        10, 10,  12, 10,  11, 12,
        200, 200, 202, 200, 201, 202
    };

    KMeansInput ref_input{};
    ref_input.n = n;
    ref_input.d = d;
    ref_input.points.reserve(n * d);
    for (std::uint8_t b : aos_u8) {
        ref_input.points.push_back(static_cast<double>(b));
    }

    auto opt = make_default_options(2);
    opt.init = "kmeans++";
    opt.seed = 42ULL;
    opt.tol = 1e-12;
    const auto ref_centers = init_kmeans_pp_centers(ref_input, 2, opt.seed);
    const auto ref_res = run_sequential_kmeans(ref_input, opt);
    CHECK(ref_res && ref_res->solution && ref_res->converged);

    // Contiguous u8 AoS fast path.
    KMeansInput aos_input{};
    aos_input.n = n;
    aos_input.d = d;
    aos_input.storage = std::make_shared<PointStorage>();
    aos_input.storage->u8 = aos_u8.data();
    aos_input.storage->rows = n;
    aos_input.storage->dimensions = d;
    aos_input.storage->physical_rows = n;
    aos_input.storage->dtype = "u8";
    aos_input.storage->layout = "aos";
    aos_input.storage->contiguous_u8 = true;

    CHECK(init_kmeans_pp_centers(aos_input, 2, opt.seed) == ref_centers);
    const auto aos_res = run_sequential_kmeans(aos_input, opt);
    CHECK(aos_res && aos_res->solution);
    CHECK(aos_res->iterations == ref_res->iterations);
    CHECK(aos_res->converged == ref_res->converged);
    CHECK_NEAR(aos_res->inertia, ref_res->inertia, 0.0);
    CHECK(aos_res->solution->labels == ref_res->solution->labels);
    CHECK(aos_res->solution->centroids == ref_res->solution->centroids);

    // Non-contiguous u8 SoA path via PointStorage::value().
    std::vector<std::uint8_t> soa_u8(n * d);
    for (std::size_t i = 0; i < n; ++i) {
        for (std::size_t j = 0; j < d; ++j) {
            soa_u8[j * n + i] = aos_u8[i * d + j];
        }
    }
    KMeansInput soa_input{};
    soa_input.n = n;
    soa_input.d = d;
    soa_input.storage = std::make_shared<PointStorage>();
    soa_input.storage->u8 = soa_u8.data();
    soa_input.storage->rows = n;
    soa_input.storage->dimensions = d;
    soa_input.storage->physical_rows = n;
    soa_input.storage->dtype = "u8";
    soa_input.storage->layout = "soa";
    soa_input.storage->contiguous_u8 = false;

    CHECK(init_kmeans_pp_centers(soa_input, 2, opt.seed) == ref_centers);
    const auto soa_res = run_sequential_kmeans(soa_input, opt);
    CHECK(soa_res && soa_res->solution);
    CHECK(soa_res->iterations == ref_res->iterations);
    CHECK(soa_res->converged == ref_res->converged);
    CHECK_NEAR(soa_res->inertia, ref_res->inertia, 0.0);
    CHECK(soa_res->solution->labels == ref_res->solution->labels);
    CHECK(soa_res->solution->centroids == ref_res->solution->centroids);

    // Non-finite storage value must throw std::invalid_argument for both K=1 and K=2.
    KMeansInput nan_input = soa_input;
    nan_input.storage = std::make_shared<PointStorage>(*soa_input.storage);
    nan_input.storage->dtype = "nan_test";
    CHECK_INVALID_ARG(init_kmeans_pp_centers(nan_input, 1, opt.seed));
    CHECK_INVALID_ARG(init_kmeans_pp_centers(nan_input, 2, opt.seed));
    CHECK_INVALID_ARG(run_sequential_kmeans(nan_input, opt));
}

// H-05 edge 2: arithmetic +inf overflow in d2 and sum_dist_sq throws std::runtime_error.
void test_pp_overflow_runtime_error() {
    // d2 overflow: (-1e200 - 1e200)^2 = +inf regardless of which point is picked first.
    {
        KMeansInput x{};
        x.n = 2;
        x.d = 1;
        x.points = {-1.0e200, 1.0e200};
        CHECK_RUNTIME_ERROR(init_kmeans_pp_centers(x, 2, 42ULL));

        auto opt = make_default_options(2);
        opt.init = "kmeans++";
        CHECK_RUNTIME_ERROR(run_sequential_kmeans(x, opt));
    }

    // sum_dist_sq overflow with strictly finite individual d2:
    // Every pair differs by at most 1e154 (d2 <= 1e308 < DBL_MAX), yet whichever
    // point is chosen first leaves 3 points at distance 1e154 -> sum = 3e308 = +inf.
    {
        KMeansInput x{};
        x.n = 6;
        x.d = 1;
        x.points = {0.0, 0.0, 0.0, 1.0e154, 1.0e154, 1.0e154};
        bool caught_sum_msg = false;
        try {
            (void)init_kmeans_pp_centers(x, 2, 42ULL);
        } catch (const std::runtime_error& ex) {
            caught_sum_msg = (std::string(ex.what()).find("distance sum") != std::string::npos);
        }
        CHECK(caught_sum_msg);
    }
}

// H-05 edge 3: squared-distance underflow to 0 and tiny positive weights without NaN/crash.
void test_pp_underflow_and_tiny_weights() {
    // Underflow: (3e-200)^2 underflows to 0.0 in IEEE-754 double -> safe degenerate exit.
    {
        KMeansInput x{};
        x.n = 4;
        x.d = 1;
        x.points = {0.0, 1.0e-200, 2.0e-200, 3.0e-200};
        const auto c1 = init_kmeans_pp_centers(x, 4, 17ULL);
        const auto c2 = init_kmeans_pp_centers(x, 4, 17ULL);
        CHECK(c1 == c2);
        CHECK(c1.size() == 4);
        CHECK(std::multiset<double>(c1.begin(), c1.end()) ==
              std::multiset<double>(x.points.begin(), x.points.end()));
        for (double v : c1) {
            CHECK(std::isfinite(v));
        }
    }

    // Tiny positive normal weights: (1e-150)^2 = 1e-300 > 0 -> roulette wheel stays finite.
    {
        KMeansInput x{};
        x.n = 4;
        x.d = 1;
        x.points = {0.0, 1.0e-150, 2.0e-150, 1.0e-149};
        const auto c1 = init_kmeans_pp_centers(x, 4, 29ULL);
        const auto c2 = init_kmeans_pp_centers(x, 4, 29ULL);
        CHECK(c1 == c2);
        CHECK(c1.size() == 4);
        CHECK(std::multiset<double>(c1.begin(), c1.end()) ==
              std::multiset<double>(x.points.begin(), x.points.end()));
        for (double v : c1) {
            CHECK(std::isfinite(v));
        }
    }
}

// H-05 edge 4: statistical orientation check that 2nd center selection favors D(x)^2.
void test_pp_d2_probability_bias() {
    KMeansInput x{};
    x.n = 3;
    x.d = 1;
    x.points = {0.0, 0.1, 100.0};

    int first_counts[3] = {0, 0, 0};
    int non_far_first = 0;
    int far_second = 0;
    for (std::uint64_t seed = 1; seed <= 300; ++seed) {
        const auto c = init_kmeans_pp_centers(x, 2, seed);
        CHECK(c.size() == 2 && c[0] != c[1]);
        if (c[0] == 0.0) {
            ++first_counts[0];
        } else if (c[0] == 0.1) {
            ++first_counts[1];
        } else if (c[0] == 100.0) {
            ++first_counts[2];
        } else {
            fail_check("unexpected first center coordinate", __LINE__);
        }
        if (c[0] != 100.0) {
            ++non_far_first;
            if (c[1] == 100.0) {
                ++far_second;
            }
        }
    }
    // First center must sample all 3 points (uniform).
    CHECK(first_counts[0] > 0 && first_counts[1] > 0 && first_counts[2] > 0);
    // Given first != 100.0, P(second == 100.0) ~ 0.999999 under D(x)^2 vs 0.5 under uniform.
    CHECK(non_far_first >= 100);
    CHECK(far_second >= non_far_first - 2);
}

// H-05 edge 5: direct invalid-argument checks on init_kmeans_pp_centers.
void test_pp_invalid_arguments() {
    KMeansInput valid{};
    valid.n = 4;
    valid.d = 2;
    valid.points = {0.0, 0.0, 1.0, 0.0, 10.0, 10.0, 11.0, 10.0};

    // Dimensions: n=0, d=0, k=0, k>n.
    {
        auto in = valid; in.n = 0; in.points.clear();
        CHECK_INVALID_ARG(init_kmeans_pp_centers(in, 1, 0));
    }
    {
        auto in = valid; in.d = 0; in.points.clear();
        CHECK_INVALID_ARG(init_kmeans_pp_centers(in, 1, 0));
    }
    CHECK_INVALID_ARG(init_kmeans_pp_centers(valid, 0, 0));
    CHECK_INVALID_ARG(init_kmeans_pp_centers(valid, 5, 0));

    // size_t overflow on N*D and K*D.
    {
        KMeansInput ov{};
        ov.n = std::numeric_limits<std::size_t>::max() / 2;
        ov.d = 2;
        CHECK_INVALID_ARG(init_kmeans_pp_centers(ov, 1, 0));
        CHECK_INVALID_ARG(init_kmeans_pp_centers(ov, ov.n, 0));
    }

    // points shape mismatch.
    {
        auto in = valid; in.points.pop_back();
        CHECK_INVALID_ARG(init_kmeans_pp_centers(in, 2, 0));
    }
    {
        auto in = valid; in.points.push_back(0.0);
        CHECK_INVALID_ARG(init_kmeans_pp_centers(in, 2, 0));
    }

    // Storage view invariants.
    const std::vector<std::uint8_t> raw_u8(8, 1);
    {
        KMeansInput in{};
        in.n = 4; in.d = 2;
        in.storage = std::make_shared<PointStorage>();
        in.storage->rows = 4; in.storage->dimensions = 2;
        CHECK_INVALID_ARG(init_kmeans_pp_centers(in, 2, 0));
    }
    {
        KMeansInput in{};
        in.n = 4; in.d = 2;
        in.storage = std::make_shared<PointStorage>();
        in.storage->rows = 4; in.storage->dimensions = 2;
        in.storage->u8 = nullptr;
        in.storage->contiguous_u8 = true;
        in.storage->stream = std::make_shared<StreamFile>();
        CHECK_INVALID_ARG(init_kmeans_pp_centers(in, 2, 0));
    }
    {
        KMeansInput in{};
        in.n = 4; in.d = 2;
        in.storage = std::make_shared<PointStorage>();
        in.storage->u8 = raw_u8.data();
        in.storage->rows = 3; in.storage->dimensions = 2;
        CHECK_INVALID_ARG(init_kmeans_pp_centers(in, 2, 0));
    }
    {
        KMeansInput in{};
        in.n = 4; in.d = 2;
        in.storage = std::make_shared<PointStorage>();
        in.storage->u8 = raw_u8.data();
        in.storage->rows = 4; in.storage->dimensions = 3;
        CHECK_INVALID_ARG(init_kmeans_pp_centers(in, 2, 0));
    }
    {
        KMeansInput in = valid;
        in.storage = std::make_shared<PointStorage>();
        in.storage->u8 = raw_u8.data();
        in.storage->rows = 4; in.storage->dimensions = 2;
        CHECK_INVALID_ARG(init_kmeans_pp_centers(in, 2, 0));
    }
}

// H-05 edge 6: multi-cluster convergence monotonicity and deterministic replay with K-means++.
void test_pp_multicluster_convergence_replay() {
    KMeansInput input{};
    input.n = 16;
    input.d = 2;
    input.points = {
        0.0, 0.0,    2.0, 0.0,    0.0, 2.0,    2.0, 2.0,
        20.0, 0.0,   22.0, 0.0,   20.0, 2.0,   22.0, 2.0,
        0.0, 20.0,   2.0, 20.0,   0.0, 22.0,   2.0, 22.0,
        20.0, 20.0,  22.0, 20.0,  20.0, 22.0,  22.0, 22.0
    };

    auto opt = make_default_options(4);
    opt.init = "kmeans++";
    opt.seed = 42ULL;
    opt.max_iter = 50;
    opt.tol = 1e-12;

    const auto res = run_sequential_kmeans(input, opt);
    CHECK(res && res->solution && res->converged);
    CHECK(res->iterations >= 1 && res->iterations <= opt.max_iter);
    CHECK(res->inertia_trace.has_value());
    CHECK(res->inertia_trace->size() == static_cast<std::size_t>(res->iterations));
    check_timing_valid(res->timing);

    const auto& trace = *res->inertia_trace;
    for (std::size_t t = 0; t < trace.size(); ++t) {
        CHECK(std::isfinite(trace[t]) && trace[t] >= 0.0);
        if (t > 0) {
            CHECK(trace[t] <= trace[t - 1] + 1e-10);
        }
    }
    CHECK(std::isfinite(res->inertia) && res->inertia >= 0.0);
    CHECK(res->inertia <= trace.back() + 1e-10);

    // Replay with explicit centers exported by init_kmeans_pp_centers must match identically.
    input.initial_centers = init_kmeans_pp_centers(input, 4, opt.seed);
    const auto replay = run_sequential_kmeans(input, opt);
    CHECK(replay && replay->solution);
    CHECK(replay->iterations == res->iterations);
    CHECK(replay->converged == res->converged);
    CHECK(replay->inertia == res->inertia);
    CHECK(replay->inertia_trace == res->inertia_trace);
    CHECK(replay->solution->labels == res->solution->labels);
    CHECK(replay->solution->centroids == res->solution->centroids);
}

// 11. All std::invalid_argument error cases per docs/DESIGN.md v1.2.
void test_invalid_arguments() {
    KMeansInput valid{};
    valid.n = 4;
    valid.d = 2;
    valid.points = {0.0, 0.0, 1.0, 0.0, 10.0, 10.0, 11.0, 10.0};
    const auto valid_opt = make_default_options(2);

    // Dimensions: n=0, d=0, k=0, k>n.
    {
        auto in = valid; in.n = 0; in.points.clear();
        CHECK_INVALID_ARG(run_sequential_kmeans(in, valid_opt));
        CHECK_INVALID_ARG(init_random_centers(in, 1, 0));
    }
    {
        auto in = valid; in.d = 0; in.points.clear();
        CHECK_INVALID_ARG(run_sequential_kmeans(in, valid_opt));
        CHECK_INVALID_ARG(init_random_centers(in, 1, 0));
    }
    {
        auto opt = valid_opt; opt.k = 0;
        CHECK_INVALID_ARG(run_sequential_kmeans(valid, opt));
        CHECK_INVALID_ARG(init_random_centers(valid, 0, 0));
    }
    {
        auto opt = valid_opt; opt.k = 5;
        CHECK_INVALID_ARG(run_sequential_kmeans(valid, opt));
        CHECK_INVALID_ARG(init_random_centers(valid, 5, 0));
    }

    // Variant, threads, max_iter, tol.
    {
        auto opt = valid_opt; opt.variant = "local";
        CHECK_INVALID_ARG(run_sequential_kmeans(valid, opt));
    }
    {
        auto opt = valid_opt; opt.variant = "";
        CHECK_INVALID_ARG(run_sequential_kmeans(valid, opt));
    }
    for (int bad_threads : {0, -1, 2, 4}) {
        auto opt = valid_opt; opt.threads = bad_threads;
        CHECK_INVALID_ARG(run_sequential_kmeans(valid, opt));
    }
    for (int bad_iter : {0, -1, -100}) {
        auto opt = valid_opt; opt.max_iter = bad_iter;
        CHECK_INVALID_ARG(run_sequential_kmeans(valid, opt));
    }
    for (double bad_tol : {-1e-6, -1.0, std::numeric_limits<double>::quiet_NaN(),
                           std::numeric_limits<double>::infinity(),
                           -std::numeric_limits<double>::infinity()}) {
        auto opt = valid_opt; opt.tol = bad_tol;
        CHECK_INVALID_ARG(run_sequential_kmeans(valid, opt));
    }

    // size_t overflow on N*D and K*D.
    {
        KMeansInput ov{};
        ov.n = std::numeric_limits<std::size_t>::max() / 2;
        ov.d = 2;
        auto opt = valid_opt;
        opt.k = 1;
        CHECK_INVALID_ARG(run_sequential_kmeans(ov, opt));
        CHECK_INVALID_ARG(init_random_centers(ov, 1, 0));
        opt.k = ov.n;
        CHECK_INVALID_ARG(run_sequential_kmeans(ov, opt));
    }

    // points shape mismatch and non-finite points.
    {
        auto in = valid; in.points.pop_back();
        CHECK_INVALID_ARG(run_sequential_kmeans(in, valid_opt));
        CHECK_INVALID_ARG(init_random_centers(in, 2, 0));
    }
    {
        auto in = valid; in.points.push_back(0.0);
        CHECK_INVALID_ARG(run_sequential_kmeans(in, valid_opt));
    }
    for (double bad_val : {std::numeric_limits<double>::quiet_NaN(),
                           std::numeric_limits<double>::infinity(),
                           -std::numeric_limits<double>::infinity()}) {
        auto in = valid; in.points[3] = bad_val;
        CHECK_INVALID_ARG(run_sequential_kmeans(in, valid_opt));
        CHECK_INVALID_ARG(init_random_centers(in, 2, 0));
    }

    // initial_centers shape mismatch and non-finite values.
    {
        auto in = valid; in.initial_centers = {0.0, 0.0, 1.0};
        CHECK_INVALID_ARG(run_sequential_kmeans(in, valid_opt));
    }
    {
        auto in = valid; in.initial_centers = {0.0, 0.0, 1.0, std::numeric_limits<double>::quiet_NaN()};
        CHECK_INVALID_ARG(run_sequential_kmeans(in, valid_opt));
    }
    {
        auto in = valid; in.initial_centers = {0.0, std::numeric_limits<double>::infinity(), 1.0, 1.0};
        CHECK_INVALID_ARG(run_sequential_kmeans(in, valid_opt));
    }

    // Unsupported initializer when initial_centers is empty.
    {
        auto opt = valid_opt; opt.init = "forgy";
        CHECK_INVALID_ARG(run_sequential_kmeans(valid, opt));
    }

    // Storage view invariants.
    const std::vector<std::uint8_t> raw_u8(8, 1);
    {
        // Both u8 and stream null.
        KMeansInput in{};
        in.n = 4; in.d = 2;
        in.storage = std::make_shared<PointStorage>();
        in.storage->rows = 4; in.storage->dimensions = 2;
        CHECK_INVALID_ARG(run_sequential_kmeans(in, valid_opt));
    }
    {
        // contiguous_u8 == true while u8 == nullptr (stream non-null).
        KMeansInput in{};
        in.n = 4; in.d = 2;
        in.storage = std::make_shared<PointStorage>();
        in.storage->rows = 4; in.storage->dimensions = 2;
        in.storage->u8 = nullptr;
        in.storage->contiguous_u8 = true;
        in.storage->stream = std::make_shared<StreamFile>();
        CHECK_INVALID_ARG(run_sequential_kmeans(in, valid_opt));
    }
    {
        // rows mismatch.
        KMeansInput in{};
        in.n = 4; in.d = 2;
        in.storage = std::make_shared<PointStorage>();
        in.storage->u8 = raw_u8.data();
        in.storage->rows = 3; in.storage->dimensions = 2;
        CHECK_INVALID_ARG(run_sequential_kmeans(in, valid_opt));
    }
    {
        // dimensions mismatch.
        KMeansInput in{};
        in.n = 4; in.d = 2;
        in.storage = std::make_shared<PointStorage>();
        in.storage->u8 = raw_u8.data();
        in.storage->rows = 4; in.storage->dimensions = 3;
        CHECK_INVALID_ARG(run_sequential_kmeans(in, valid_opt));
    }
    {
        // Both storage and points populated.
        KMeansInput in = valid;
        in.storage = std::make_shared<PointStorage>();
        in.storage->u8 = raw_u8.data();
        in.storage->rows = 4; in.storage->dimensions = 2;
        CHECK_INVALID_ARG(run_sequential_kmeans(in, valid_opt));
    }
}

void run_test(const char* name, void (*fn)()) {
    ++g_tests_run;
    try {
        fn();
        std::cout << "[PASS] " << name << '\n';
    } catch (const std::exception& ex) {
        ++g_tests_failed;
        std::cerr << "[FAIL] " << name << ": " << ex.what() << '\n';
    }
}

}  // namespace

int main() {
    run_test("known_clusters", test_known_clusters);
    run_test("k_equals_1", test_k_equals_1);
    run_test("k_equals_n", test_k_equals_n);
    run_test("empty_cluster_retention", test_empty_cluster_retention);
    run_test("tie_breaking_lowest_index", test_tie_breaking_lowest_index);
    run_test("duplicate_points", test_duplicate_points);
    run_test("fixed_iterations_and_tol_zero", test_fixed_iterations_and_tol_zero);
    run_test("init_random_centers", test_init_random_centers);
    run_test("u8_storage", test_u8_storage);
    run_test("pp_centers", test_pp_centers);
    run_test("pp_zero_weight", test_pp_zero_weight);
    run_test("pp_override_and_stop", test_pp_override_and_stop);
    run_test("pp_end_to_end", test_pp_end_to_end);
    run_test("pp_u8_storage_and_nan", test_pp_u8_storage_and_nan);
    run_test("pp_overflow_runtime_error", test_pp_overflow_runtime_error);
    run_test("pp_underflow_and_tiny_weights", test_pp_underflow_and_tiny_weights);
    run_test("pp_d2_probability_bias", test_pp_d2_probability_bias);
    run_test("pp_invalid_arguments", test_pp_invalid_arguments);
    run_test("pp_multicluster_convergence_replay", test_pp_multicluster_convergence_replay);
    run_test("invalid_arguments", test_invalid_arguments);

    std::cout << "Summary: " << (g_tests_run - g_tests_failed) << '/' << g_tests_run << " passed.\n";
    return g_tests_failed == 0 ? 0 : 1;
}
