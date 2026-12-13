#include "group89/core.hpp"
#include "group89/parallel.hpp"

namespace group89 {

// Dispatch only: sequential/official initializers remain teammate-owned; parallel scope amended 12/12.
std::optional<KMeansResult> run_kmeans(const KMeansInput& input, const KMeansOptions& options) {
    if (parallel_variant(options.variant)) return run_parallel_kmeans(input, options);
    return std::nullopt; // Sequential and official initializers remain teammate-owned.
}

}  // namespace group89
