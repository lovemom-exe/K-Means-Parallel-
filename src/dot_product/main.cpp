#include "group89/core.hpp"
#include "group89/input.hpp"

#include <iostream>
#include <sstream>

int main(int argc, char** argv) {
    using namespace group89;
    const auto start = Clock::now();
    if (argc == 2 && std::string(argv[1]) == "--help") {
        std::cout << "dot_product --left PATH --right PATH --format csv|f64le --n N "
                     "--variant seq|critical|atomic|reduction --threads P\n";
        return 0;
    }
    try {
        const auto args = parse_arguments(argc, argv,
            {"--left", "--right", "--format", "--n", "--variant", "--threads"});
        const auto n = parse_integer<std::size_t>(required(args, "--n"));
        const auto format = required(args, "--format");
        const DotOptions options{required(args, "--variant"),
                                 parse_integer<int>(required(args, "--threads"))};
        const auto& variant = options.variant;
        if (n == 0 || options.threads < 1 || (variant == "seq" && options.threads != 1) ||
            (variant != "seq" && variant != "critical" && variant != "atomic" && variant != "reduction")) {
            throw std::invalid_argument("invalid n, threads or variant");
        }
        const auto load_start = Clock::now();
        const DotInput input{read_matrix(required(args, "--left"), format, n, 1),
                             read_matrix(required(args, "--right"), format, n, 1)};
        const auto load_end = Clock::now();
        const auto result = run_dot_product(input, options);
        const auto end = Clock::now();
        if (!result) {
            std::cout << R"({"schema_version":1,"algorithm":"dot_product","status":"NOT_IMPLEMENTED"})" << '\n';
            return 78;
        }
        std::ostringstream json;
        json << R"({"schema_version":1,"algorithm":"dot_product","status":"OK","variant":")"
             << variant << R"(","N":)" << n << R"(,"threads_requested":)" << options.threads
             << R"(,"threads_actual":)" << result->threads_actual << R"(,"result":)";
        write_number(json, result->result);
        json << R"(,"timing_ms":{"load":)";
        write_number(json, elapsed_ms(load_start, load_end));
        json << R"(,"compute":)";
        write_number(json, result->compute_ms);
        json << R"(,"total":)";
        write_number(json, elapsed_ms(start, end));
        std::cout << json.str() << "}}\n";
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        std::cout << R"({"schema_version":1,"algorithm":"dot_product","status":"ERROR"})" << '\n';
        return 2;
    }
}
