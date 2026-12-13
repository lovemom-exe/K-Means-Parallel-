#include "group89/core.hpp"
#include "group89/input.hpp"
#include "group89/parallel.hpp"

#include <algorithm>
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
    if (argc == 2 && std::string(argv[1]) == "--capabilities") {
        std::cout << "{\"array_reduction\":" << std::boolalpha << bool(GROUP89_HAVE_ARRAY_REDUCTION) << "}\n";
        return 0;
    }
    if (argc == 2 && std::string(argv[1]) == "--help") {
        std::cout << "kmeans --input PATH --format csv|f64le|u8bin|raw --n N --d D --k K "
                     "--variant seq|assignment|critical|atomic|lock|local|array_reduction|fused_reduction|persistent|cache_aware|simd|blocked|hybrid|std_thread|tasks --threads P --init random|kmeans++ "
                     "--seed SEED --max-iter I --tol T [--initial-centers PATH] [--centers-format csv|f64le] [--emit-solution yes|no] [--storage-dtype u8|u16|f16|f32|f64 --layout aos|soa|aosoa --backend memory|mmap|stream]\n";
        return 0;
    }
    try {
        const auto args = parse_arguments(argc, argv, {"--input", "--format", "--n", "--d",
            "--k", "--variant", "--threads", "--init", "--seed", "--max-iter", "--tol", "--initial-centers",
            "--emit-solution", "--centers-format", "--storage-dtype", "--layout", "--backend", "--storage-rows", "--fixed-iterations"});
        const auto emit = args.count("--emit-solution") ? required(args, "--emit-solution") : "no";
        if (emit != "yes" && emit != "no") {
            throw std::invalid_argument("--emit-solution must be yes or no");
        }
        const auto n = parse_integer<std::size_t>(required(args, "--n"));
        const auto d = parse_integer<std::size_t>(required(args, "--d"));
        const auto format = required(args, "--format");
        if (format!="raw" && (args.count("--backend") || args.count("--layout") ||
                args.count("--storage-dtype") || args.count("--storage-rows")))
            throw std::invalid_argument("storage options require --format raw");
        KMeansOptions options{required(args, "--variant"),
            parse_integer<int>(required(args, "--threads")),
            parse_integer<std::size_t>(required(args, "--k")), required(args, "--init"),
            parse_integer<std::uint64_t>(required(args, "--seed")),
            args.count("--max-iter") ? parse_integer<int>(required(args, "--max-iter")) : 100,
            args.count("--tol") ? parse_real(required(args, "--tol")) : 1e-4, emit == "yes"};
        if (args.count("--fixed-iterations")) {
            const auto mode=required(args,"--fixed-iterations");
            if(mode!="yes" && mode!="no") throw std::invalid_argument("invalid fixed-iterations flag");
            options.fixed_iterations=mode=="yes";
        }
        const auto& variant = options.variant;
        if (d == 0 || options.k == 0 || options.k > n || options.threads < 1 ||
            (variant == "seq" && options.threads != 1) || (variant != "seq" && !parallel_variant(variant)) ||
            (options.init != "random" && options.init != "kmeans++") ||
            options.max_iter < 1 || options.tol < 0) {
            throw std::invalid_argument("invalid shape, variant, threads, initializer, max-iter or tol");
        }
        if (parallel_variant(variant) && format!="raw") guard_parallel_memory(n,d,options.k,options.threads,format=="u8bin"?1:8);
        const auto load_start = Clock::now();
        KMeansInput input{n, d, {}, {}};
        if (format == "u8bin") input.storage = std::make_shared<PointStorage>(map_u8bin(required(args,"--input"),n,d));
        else if (format == "raw") {
            const auto rows=args.count("--storage-rows") ? parse_integer<std::size_t>(required(args,"--storage-rows")) : n;
            const auto dtype=required(args,"--storage-dtype");
            const auto backend=required(args,"--backend");
            const std::size_t width=dtype=="u8"?1 : dtype=="u16" || dtype=="f16"?2 : dtype=="f32"?4 : dtype=="f64"?8:0;
            const auto resident=backend=="stream" ? std::min<std::size_t>(rows,1024)*(std::size_t(options.threads)+1) : rows;
            guard_parallel_memory(n,d,options.k,options.threads,width,resident);
            input.storage=std::make_shared<PointStorage>(map_raw(required(args,"--input"),n,d,rows,
                required(args,"--storage-dtype"),required(args,"--layout"),required(args,"--backend")));
        }
        else input.points = read_matrix(required(args,"--input"),format,n,d);
        if (args.count("--initial-centers")) {
            input.initial_centers = read_matrix(required(args, "--initial-centers"), args.count("--centers-format") ? required(args,"--centers-format") : format, options.k, d);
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
        json << R"(,"fixed_iterations":)" << std::boolalpha << options.fixed_iterations
             << R"(,"iterations":)" << result->iterations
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
            std::pair{"final_assignment", time.final_assignment_ms},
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
