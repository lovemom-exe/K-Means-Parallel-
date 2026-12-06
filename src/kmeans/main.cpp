#include "group89/core.hpp"
#include "group89/input.hpp"

#include <iostream>
#include <sstream>

namespace {

void write_solution(std::ostream& output, const group89::KMeansSolution& solution,
                    std::size_t n, std::size_t d, std::size_t k) {
    if (solution.labels.size() != n || solution.centroids.size() != k * d) {
        throw std::invalid_argument("invalid result array shapes");
    }
    output << R"(,"labels":[)";
    const char* separator = "";
    for (const auto label : solution.labels) {
        if (label >= k) {
            throw std::invalid_argument("label outside [0,K)");
        }
        output << separator << label;
        separator = ",";
    }
    output << R"(],"centroids":[)";
    separator = "";
    for (const auto coordinate : solution.centroids) {
        output << separator;
        group89::write_number(output, coordinate);
        separator = ",";
    }
    output << ']';
}

}  // namespace

int main(int argc, char** argv) {
    using namespace group89;
    const auto start = Clock::now();
    if (argc == 2 && std::string(argv[1]) == "--help") {
        std::cout << "kmeans --input PATH --format csv|f64le --n N --d D --k K "
                     "--variant seq|assignment|atomic|local --threads P --init random|kmeans++ "
                     "--seed SEED --max-iter I --tol T [--initial-centers PATH] [--emit-solution yes|no]\n";
        return 0;
    }
    try {
        const auto args = parse_arguments(argc, argv, {"--input", "--format", "--n", "--d",
            "--k", "--variant", "--threads", "--init", "--seed", "--max-iter", "--tol", "--initial-centers",
            "--emit-solution"});
        const auto emit = args.count("--emit-solution") ? required(args, "--emit-solution") : "no";
        if (emit != "yes" && emit != "no") {
            throw std::invalid_argument("--emit-solution must be yes or no");
        }
        const auto n = parse_integer<std::size_t>(required(args, "--n"));
        const auto d = parse_integer<std::size_t>(required(args, "--d"));
        const auto format = required(args, "--format");
        const KMeansOptions options{required(args, "--variant"),
            parse_integer<int>(required(args, "--threads")),
            parse_integer<std::size_t>(required(args, "--k")), required(args, "--init"),
            parse_integer<std::uint64_t>(required(args, "--seed")),
            parse_integer<int>(required(args, "--max-iter")), parse_real(required(args, "--tol")), emit == "yes"};
        const auto& variant = options.variant;
        if (d == 0 || options.k == 0 || options.k > n || options.threads < 1 ||
            (variant == "seq" && options.threads != 1) || (variant != "seq" &&
            variant != "assignment" && variant != "atomic" && variant != "local") ||
            (options.init != "random" && options.init != "kmeans++") ||
            options.max_iter < 1 || options.tol < 0) {
            throw std::invalid_argument("invalid shape, variant, threads, initializer, max-iter or tol");
        }
        const auto load_start = Clock::now();
        KMeansInput input{n, d, read_matrix(required(args, "--input"), format, n, d), {}};
        if (args.count("--initial-centers")) {
            input.initial_centers = read_matrix(required(args, "--initial-centers"), format, options.k, d);
        }
        const auto load_end = Clock::now();
        const auto result = run_kmeans(input, options);
        const auto end = Clock::now();
        if (!result) {
            std::cout << R"({"schema_version":1,"algorithm":"kmeans","status":"NOT_IMPLEMENTED"})" << '\n';
            return 78;
        }
        std::ostringstream json;
        json << R"({"schema_version":1,"algorithm":"kmeans","status":"OK","variant":")"
             << variant << R"(","N":)" << n << R"(,"D":)" << d << R"(,"K":)" << options.k
             << R"(,"init":")" << options.init << R"(","seed":)" << options.seed
             << R"(,"threads_requested":)" << options.threads
             << R"(,"threads_actual":)" << result->threads_actual
             << R"(,"max_iter":)" << options.max_iter << R"(,"tol":)";
        write_number(json, options.tol);
        json << R"(,"iterations":)" << result->iterations
             << R"(,"converged":)" << std::boolalpha << result->converged << R"(,"inertia":)";
        write_number(json, result->inertia);
        if (result->inertia_trace) {
            json << R"(,"inertia_trace":[)";
            const char* separator = "";
            for (const double entry : *result->inertia_trace) {
                json << separator;
                write_number(json, entry);
                separator = ",";
            }
            json << ']';
        }
        if (options.emit_solution) {
            if (!result->solution) {
                throw std::invalid_argument("solution requested but missing from core output");
            }
            write_solution(json, *result->solution, n, d, options.k);
        }
        json << R"(,"timing_ms":{"load":)";
        write_number(json, elapsed_ms(load_start, load_end));
        const auto& time = result->timing;
        for (const auto& item : {
            std::pair{"init", time.init_ms}, std::pair{"assignment", time.assignment_ms},
            std::pair{"accumulation", time.accumulation_ms}, std::pair{"merge_update", time.merge_update_ms},
            std::pair{"iteration_wall", time.iteration_wall_ms}, std::pair{"compute", time.compute_ms},
            std::pair{"total", elapsed_ms(start, end)}
        }) {
            json << ",\"" << item.first << "\":";
            write_number(json, item.second);
        }
        std::cout << json.str() << "}}\n";
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        std::cout << R"({"schema_version":1,"algorithm":"kmeans","status":"ERROR"})" << '\n';
        return 2;
    }
}
