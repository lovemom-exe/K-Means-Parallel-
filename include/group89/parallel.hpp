#pragma once
#include "group89/core.hpp"
#include <memory>

namespace group89 {
// Read-only storage view. The shared owner keeps mappings alive across API calls.
struct StreamFile;
struct PointStorage {
    std::shared_ptr<void> owner;
    const std::uint8_t* u8 = nullptr;
    std::size_t rows = 0, dimensions = 0;
    std::size_t physical_rows = 0;
    std::string dtype = "u8", layout = "aos";
    bool contiguous_u8 = true;
    std::shared_ptr<StreamFile> stream{};
    double value(std::size_t i,std::size_t j) const;

};
PointStorage map_u8bin(const std::string& path, std::size_t n, std::size_t d);
void guard_parallel_memory(std::size_t n,std::size_t d,std::size_t k,int threads,std::size_t bytes_per_coordinate,std::size_t resident_rows=0);
PointStorage map_raw(const std::string& path,std::size_t n,std::size_t d,
                     std::size_t rows,const std::string& dtype,const std::string& layout,
                     const std::string& backend);
bool parallel_variant(const std::string& name);
std::optional<KMeansResult> run_parallel_kmeans(const KMeansInput&, const KMeansOptions&);
}
