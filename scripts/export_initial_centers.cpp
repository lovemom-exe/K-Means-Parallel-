// Benchmark helper: export TV2's actual centers, never substitute a generator.
#include "group89/input.hpp"
#include "group89/parallel.hpp"
#include "group89/sequential.hpp"
#include <iostream>
#include <stdexcept>

int main(int argc, char** argv) try {
    using namespace group89;
    if (argc != 8) throw std::invalid_argument("input format N D K init seed");
    const std::string format = argv[2], init = argv[6];
    const auto n = std::stoull(argv[3]), d = std::stoull(argv[4]), k = std::stoull(argv[5]);
    const auto seed = std::stoull(argv[7]);
    if (init != "random" && init != "kmeans++") throw std::invalid_argument("invalid init");
    KMeansInput x{};
    x.n = n;
    x.d = d;
    if (format == "u8bin") x.storage = std::make_shared<PointStorage>(map_u8bin(argv[1], n, d));
    else x.points = read_matrix(argv[1], format, n, d);
    const auto c = init == "random" ? init_random_centers(x,k,seed) : init_kmeans_pp_centers(x,k,seed);
    for (std::size_t i=0; i<c.size(); ++i) {
        write_number(std::cout, c[i]);
        std::cout << ((i+1)%d ? ',' : '\n');
    }
    return std::cout ? 0 : 1;
} catch (const std::exception& ex) {
    std::cerr << ex.what() << '\n';
    return 2;
}
