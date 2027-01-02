#include "search.h"

#include <pdq/cpp/common/pdqhamming.h>
#include <vpdq/cpp/hashing/vpdqHashType.h>

#include <algorithm>
#include <cstring>
#include <stdexcept>

namespace hvdaccelerators
{

static constexpr std::size_t words_per_frame = facebook::vpdq::hashing::VpdqHash::bytesPerPdqHash / sizeof(std::uint64_t);

/// @brief Add the frames of a hash to the end of words.
///
/// @throws std::invalid_argument if the length isn't a multiple of the PDQ hash size.
static void append(std::string_view hash, std::vector<std::uint64_t>& words)
{
    if ((hash.size() % facebook::vpdq::hashing::VpdqHash::bytesPerPdqHash) != 0U) {
        throw std::invalid_argument("Hash bytes are incorrect length.");
    }
    if (hash.empty()) {
        return;
    }
    auto const old_size = words.size();
    words.resize(old_size + hash.size() / sizeof(std::uint64_t));
    std::memcpy(words.data() + old_size, hash.data(), hash.size());
}

void VpdqSearcher::add(std::string_view hash)
{
    append(hash, m_words);
    m_offsets.push_back(m_words.size());
}

std::size_t VpdqSearcher::size() const
{
    return m_offsets.size() - 1;
}

std::vector<VpdqSearcher::Match> VpdqSearcher::search(std::string_view hash, int distance_tolerance, int min_similarity) const
{
    using facebook::pdq::hashing::hammingDistance64;

    std::vector<std::uint64_t> query{};
    append(hash, query);

    std::vector<Match> matches{};
    // For every frame in the target if any frame in the query matches it.
    std::vector<char> target_matched{};

    for (std::size_t index = 0U; index < size(); ++index) {
        auto const* const target      = m_words.data() + m_offsets[index];
        std::size_t const target_size = m_offsets[index + 1] - m_offsets[index];
        std::size_t query_matches     = 0U;
        target_matched.clear();

        for (std::size_t i = 0U; i < query.size(); i += words_per_frame) {
            auto const* const a = query.data() + i;
            bool matched        = false;
            for (std::size_t j = 0U; j < target_size; j += words_per_frame) {
                auto const* const b = target + j;
                // The distance can only increase so if half of the hash is already too different then the rest doesn't
                // need to be checked. This is true for nearly all frames.
                int distance = hammingDistance64(a[0], b[0]) + hammingDistance64(a[1], b[1]);
                if (distance >= distance_tolerance) {
                    continue;
                }
                distance += hammingDistance64(a[2], b[2]) + hammingDistance64(a[3], b[3]);
                if (distance >= distance_tolerance) {
                    continue;
                }
                matched = true;
                target_matched.resize(target_size / words_per_frame);
                target_matched[j / words_per_frame] = 1;
            }
            query_matches += matched ? 1U : 0U;
        }

        int similarity = 0;
        if (query_matches > 0) {
            auto const target_matches = static_cast<std::size_t>(std::count(target_matched.begin(), target_matched.end(), 1));
            similarity                = static_cast<int>(
                std::max(query_matches * 100U / (query.size() / words_per_frame), target_matches * 100U / (target_size / words_per_frame)));
        }
        if (similarity >= min_similarity) {
            matches.emplace_back(index, similarity);
        }
    }
    return matches;
}

} // namespace hvdaccelerators
