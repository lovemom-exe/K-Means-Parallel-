#include "group89/input.hpp"

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <limits>
#include <sstream>

namespace group89 {

Arguments parse_arguments(int argc, char** argv, std::initializer_list<std::string> allowed) {
    Arguments args;
    if ((argc - 1) % 2 != 0) {
        throw std::invalid_argument("expected --option value pairs");
    }
    for (int i = 1; i < argc; i += 2) {
        const std::string key = argv[i];
        if (std::find(allowed.begin(), allowed.end(), key) == allowed.end()) {
            throw std::invalid_argument("unknown option: " + key);
        }
        if (!args.emplace(key, argv[i + 1]).second) {
            throw std::invalid_argument("duplicate option: " + key);
        }
    }
    return args;
}

const std::string& required(const Arguments& args, const std::string& key) {
    const auto it = args.find(key);
    if (it == args.end() || it->second.empty()) {
        throw std::invalid_argument("missing " + key);
    }
    return it->second;
}

double parse_real(const std::string& text) {
    double value{};
    const char* end = text.data() + text.size();
    const auto parsed = std::from_chars(text.data(), end, value);
    if (parsed.ec != std::errc{} || parsed.ptr != end || !std::isfinite(value)) {
        throw std::invalid_argument("expected a finite decimal number");
    }
    return value;
}

std::vector<double> read_matrix(const std::string& path, const std::string& format,
                                std::size_t rows, std::size_t cols) {
    static_assert(sizeof(double) == 8 && std::numeric_limits<double>::is_iec559);
    constexpr auto max_bytes = std::numeric_limits<std::streamsize>::max();
    if (rows == 0 || cols == 0 || rows > (max_bytes / sizeof(double)) / cols) {
        throw std::invalid_argument("invalid matrix dimensions");
    }
    const auto count = rows * cols;
    std::ifstream file(path, std::ios::binary);
    if (!file) {
        throw std::invalid_argument("cannot open " + path);
    }

    if (format == "f64le") {
        const auto bytes = static_cast<std::streamsize>(count * sizeof(double));
        file.seekg(0, std::ios::end);
        if (file.tellg() != bytes) {
            throw std::invalid_argument("unexpected binary size: " + path);
        }
        file.seekg(0);
        std::vector<double> values(count);
        if (!file.read(reinterpret_cast<char*>(values.data()), bytes) ||
            file.peek() != std::char_traits<char>::eof()) {
            throw std::invalid_argument("binary size changed while reading: " + path);
        }
        const std::uint16_t endian_check = 1;
        if (*reinterpret_cast<const unsigned char*>(&endian_check) != 1) {
            auto* first = reinterpret_cast<unsigned char*>(values.data());
            for (std::size_t i = 0; i < count; ++i) {
                std::reverse(first + i * 8, first + (i + 1) * 8);
            }
        }
        for (const double value : values) {
            if (!std::isfinite(value)) {
                throw std::invalid_argument("non-finite binary value: " + path);
            }
        }
        return values;
    }
    if (format != "csv") {
        throw std::invalid_argument("format must be csv or f64le");
    }

    std::vector<double> values;
    std::string line;
    for (std::size_t row = 0; row < rows; ++row) {
        if (!std::getline(file, line)) {
            throw std::invalid_argument("missing CSV row: " + path);
        }
        if (!line.empty() && line.back() == '\r') {
            line.pop_back();
        }
        std::istringstream fields(line);
        std::string field;
        for (std::size_t col = 0; col < cols; ++col) {
            if (!std::getline(fields, field, ',') || ((col + 1 == cols) != fields.eof())) {
                throw std::invalid_argument("unexpected CSV column count: " + path);
            }
            values.push_back(parse_real(field));
        }
    }
    if (std::getline(file, line) || !file.eof()) {
        throw std::invalid_argument("unexpected CSV row count: " + path);
    }
    return values;
}

double elapsed_ms(Clock::time_point start, Clock::time_point end) {
    return std::chrono::duration<double, std::milli>(end - start).count();
}

void write_number(std::ostream& output, double value) {
    if (!std::isfinite(value)) {
        throw std::invalid_argument("cannot serialize a non-finite result");
    }
    output << std::setprecision(std::numeric_limits<double>::max_digits10) << value;
}

}  // namespace group89
