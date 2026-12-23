// Link the production backends directly. This does not test CLI dispatch.
#include "group89/parallel.hpp"
#include "group89/sequential.hpp"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <stdexcept>

using namespace group89;

static void check(bool ok, const std::string& field) {
    if (!ok) throw std::runtime_error(field);
}

static void close(double a, double b, const std::string& field) {
    check(std::isfinite(a) && std::isfinite(b) &&
          std::abs(a-b) <= 1e-10 + 1e-9 * std::abs(b), field);
}

static void compare(const KMeansInput& input, KMeansOptions options, bool known) {
    const auto ref = run_sequential_kmeans(input, options);
    check(ref && ref->threads_actual == 1 && ref->solution, "seq missing");
    const auto& expected = *ref->solution;
    if (known) {
        check(expected.labels == std::vector<std::size_t>{0,0,1,1}, "fixture labels");
        check(expected.centroids == std::vector<double>{0,1,10,11}, "fixture means");
        check(ref->iterations == 2 && ref->converged && ref->inertia == 4, "fixture SSE/stop");
    }
    for (const std::string name : {"assignment", "critical", "atomic", "lock", "local",
            "array_reduction", "fused_reduction", "persistent", "cache_aware", "simd",
            "blocked", "hybrid", "std_thread", "tasks"}) {
        if (!GROUP89_HAVE_ARRAY_REDUCTION && name == "array_reduction") {
            std::cout << "SKIP array_reduction: compiler probe\n";
            continue;
        }
        options.variant = name;
        options.threads = 4;
        auto r = run_parallel_kmeans(input, options);
        check(r && r->solution && r->threads_actual == options.threads, name + " threads/result");
        check(r->iterations == ref->iterations && r->converged == ref->converged, name + " stop");
        check(r->solution->labels == expected.labels, name + " labels");
        check(r->solution->centroids.size() == expected.centroids.size(), name + " shape");
        for (std::size_t j=0; j<expected.centroids.size(); ++j)
            close(r->solution->centroids[j], expected.centroids[j], name + " centroid");
        close(r->inertia, ref->inertia, name + " SSE");
        std::cout << "PASS " << name << " N=" << input.n << " threads=" << r->threads_actual
                  << " iterations=" << r->iterations << " converged=" << r->converged
                  << " SSE=" << r->inertia << '\n';
    }
}

int main() try {
    KMeansOptions opt{"seq",1,2,"random",89,100,1e-6,true};
    compare({4,2,{0,0,0,2,10,10,10,12},{0,0,10,10}},opt,true);
    KMeansInput x{1025,3,{}, {}};
    for (std::size_t i=0; i<x.n; ++i) {
        const double a = (i%2)*100.0;
        x.points.insert(x.points.end(), {a + (i%13)*0.1, a + (i%5)*0.25, a});
    }
    for (const std::string init : {"random", "kmeans++"}) {
        opt.init = init;
        opt.fixed_iterations = init == "random";
        opt.max_iter = opt.fixed_iterations ? 3 : 100;
        x.initial_centers.clear();
        x.initial_centers = opt.fixed_iterations ? init_random_centers(x,2,opt.seed)
                                                : init_kmeans_pp_centers(x,2,opt.seed);
        compare(x,opt,false);
    }
} catch (const std::exception& ex) {
    std::cerr << ex.what() << '\n';
    return 1;
}
