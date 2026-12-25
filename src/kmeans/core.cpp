#include "group89/core.hpp"
#include "group89/parallel.hpp"
#include "group89/sequential.hpp"

namespace group89 {

std::optional<KMeansResult> run_kmeans(const KMeansInput& input, const KMeansOptions& options) {
    if (options.variant == "seq") return run_sequential_kmeans(input, options);
    if (parallel_variant(options.variant)) return run_parallel_kmeans(input, options);
    return std::nullopt;
}

}  // namespace group89
