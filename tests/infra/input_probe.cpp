#include "group89/input.hpp"

#include <iostream>

int main(int argc, char** argv) {
    if (argc != 5) {
        return 2;
    }
    try {
        using group89::parse_integer;
        for (const auto value : group89::read_matrix(
                 argv[1], argv[2], parse_integer<std::size_t>(argv[3]), parse_integer<std::size_t>(argv[4]))) {
            group89::write_number(std::cout, value);
            std::cout << '\n';
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 2;
    }
}
