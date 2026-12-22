#pragma once

// H-02 (TV2) — Step 1 scaffold per docs/DESIGN.md v1.2.
// Sequential K-means coordinator, random initializer, and dual-source point accessor.

#include "group89/core.hpp"

#include <cstddef>
#include <cstdint>
#include <optional>
#include <vector>

namespace group89 {

double point_at(const KMeansInput& input, std::size_t i, std::size_t j);

std::vector<double> init_random_centers(const KMeansInput& input,
                                        std::size_t k,
                                        std::uint64_t seed);

std::optional<KMeansResult> run_sequential_kmeans(const KMeansInput& input,
                                                  const KMeansOptions& options);

}  // namespace group89
