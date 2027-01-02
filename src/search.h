#ifndef HVDACCELERATORS_SEARCH_H
#define HVDACCELERATORS_SEARCH_H

#include <cstddef>
#include <cstdint>
#include <string_view>
#include <utility>
#include <vector>

namespace hvdaccelerators
{

/// @brief Searches a VPDQ hashes for the hashes that are similar to another VPDQ hash.
class VpdqSearcher
{
public:
    /// Index of the hash in the collection and the similarity from [0, 100].
    using Match = std::pair<std::size_t, int>;

    /// @brief Add a hash to the end of the collection.
    ///
    /// @throws std::invalid_argument if the length isn't a multiple of the PDQ hash size. Empty hashes are allowed.
    void add(std::string_view hash);

    /// @brief The number of hashes in the collection.
    std::size_t size() const;

    /// @brief Get every hash with at least the provided min similarity.
    ///
    /// @throws std::invalid_argument if the length isn't a multiple of the PDQ hash size.
    std::vector<Match> search(std::string_view hash, int distance_tolerance, int min_similarity) const;

private:
    /// The frames.
    std::vector<std::uint64_t> m_words{};
    /// Hash i is the words from m_offsets[i] to m_offsets[i + 1].
    std::vector<std::size_t> m_offsets{ 0 };
};

} // namespace hvdaccelerators

#endif // HVDACCELERATORS_SEARCH_H
