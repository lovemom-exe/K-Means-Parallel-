#pragma once

#include <charconv>
#include <chrono>
#include <cstddef>
#include <initializer_list>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

namespace group89 {
using Clock = std::chrono::steady_clock;
using Arguments = std::map<std::string, std::string>;

Arguments parse_arguments(int argc, char** argv, std::initializer_list<std::string> allowed);
const std::string& required(const Arguments& args, const std::string& key);
std::vector<double> read_matrix(const std::string& path, const std::string& format,
                                std::size_t rows, std::size_t cols);
double parse_real(const std::string& text);
double elapsed_ms(Clock::time_point start, Clock::time_point end);
void write_number(std::ostream& output, double value);

template <typename Int>
Int parse_integer(const std::string& text) {
    Int value{};
    const auto end = text.data() + text.size();
    const auto parsed = std::from_chars(text.data(), end, value);
    if (parsed.ec != std::errc{} || parsed.ptr != end) {
        throw std::invalid_argument("invalid integer: " + text);
    }
    return value;
}

}  // namespace group89
