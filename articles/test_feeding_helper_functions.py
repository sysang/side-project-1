from .feeding_helper_functions import (
    rank_keywords,
    summarize_keyword_point,
    accumulate_similar_keywords,
    find_best_predicate,
    find_best_keyword,
    find_entity_by_reoccurrence,
  )


def test_summarize_keyword_point():
  keywords = {
      'algorithm1': {'k1': 1, 'k2': 1, 'k3': 1},
      'algorithm2': {'k1': 1, 'k2': 1, 'k4': 1},
      'algorithm3': {'k1': 1, 'k4': 1, 'k5': 1},
    }

  expected = {
      'k1': 3,
      'k2': 2,
      'k3': 1,
      'k4': 2,
      'k5': 1,
    }

  actual = summarize_keyword_point(keywords)

  assert actual == expected

def test_accumulate_similar_keywords():

  # pairs of same case in test data will have high similarity
  def mock_compute_similarity_using_spacy_algo(phrase1, phrase2):
    table = {
          'case1_i_received__case1_j': 0.9,
          'case2_i__case2_j_received': 0.9,
          'case3_i_received__case3_j': 0.9,
          'case3_i_received__case3_k': 0.9,
          'case4_i__case4_j_received': 0.9,
          'case4_k__case4_j_received': 0.9,
          'case5_i_mid__case5_j': 0.9,
          'case5_i_mid__case5_k_received': 0.9,
          'case6_i__case6_j_mid': 0.9,
          'case6_j_mid__case6_k_received': 0.9,
        }

    for k, v in table.items():
      if k.find(phrase1) != -1 and k.find(phrase2) != -1:
        return 0.9

    return 0.5

  # longer phrase will be received
  keywords = {
      # case 1: j gives point to i
      'case1_i_received': 1,
      'case1_j': 1,
      # case 2: i gives point to j
      'case2_i': 1,
      'case2_j_received': 1,
      # case 3: j, k give point to i
      'case3_i_received': 1,
      'case3_j': 1,
      'case3_k': 1,
      # case 4: i, k give point to j
      'case4_i': 1,
      'case4_j_received': 1,
      'case4_k': 1,
      # case 5: j gives point to i, i gives collected point to k
      'case5_i_mid': 1,
      'case5_j': 1,
      'case5_k_received': 1,
      # case 6: i gives point to j, j gives collected point to k
      'case6_i': 1,
      'case6_j_mid': 1,
      'case6_k_received': 1,
    }

  expected = {
        'case1_i_received': 2,
        'case2_j_received': 2,
        'case3_i_received': 3,
        'case4_j_received': 3,
        'case5_k_received': 3,
        'case6_k_received': 3
      }

  actual = accumulate_similar_keywords(
        _keywords=keywords,
        _similar_threshold=0.75,
        compute_similarity_fn=mock_compute_similarity_using_spacy_algo,
      )

  assert actual == expected

def test_find_best_keyword():
  keywords = {
        'k1': 1,
        'k2': 2,
        'k3': 1.5,
      }

  expected_keyword = 'k2'
  expected_score = 2

  actual_keyword, actual_score = find_best_keyword(keywords)

  assert actual_keyword == expected_keyword
  assert actual_score == actual_score

def test_find_best_predicate():
  keywords = {
        'k1': 1,
        'k2': 2,
        'k3': 1.5,
        'k4': 1,
      }

  best_keyword = 'k2'

  expected_predicate = 'k3'
  expected_score = 1.5

  actual_keyword, actual_score = find_best_predicate(keywords, best_keyword)

def test_rank_keywords():
  keywords = [
              ('k1', 0.15),
              ('k2', 0.35),
              ('k3', 0.25),
              ('k4', 0.25),
              ]

  base_point = 10

  expected = {
        'k1': 1.5,
        'k2': 3.5,
        'k3': 2.5,
        'k4': 2.5,
      }

  actual = rank_keywords(keywords, base_point)

  assert actual == expected

def test_find_entity_by_reoccurrence():

  # pairs of same case in test data will have high similarity
  def mock_compute_similarity_using_spacy_algo(phrase1, phrase2):
    table = {
          'case1_i__case1_j_giving': 0.9,
          'case2_i_giving__case2_j': 0.9,
          'case3_i__case3_j_giving': 0.9,
          'case3_i__case3_k_giving': 0.9,
          'case4_i_giving__case4_j': 0.9,
          'case4_j__case4_k_giving': 0.9,
          'case5_i_mid__case5_j_giving': 0.9,
          'case5_i_mid__case5_k': 0.9,
          'case6_i_giving__case6_j_mid': 0.9,
          'case6_j_mid__case6_k': 0.9,
          'case7_i_giving__case7_j_rec': 0.9,
          'case7_i_giving__case7_k_delaying_giving': 0.9,
          'case7_j_rec__case7_k_delaying_giving': 0.9,
          'case8_i_giving__case8_k_mid': 0.9,
          'case8_j__case8_k_mid': 0.9,
        }

    for k, v in table.items():
      if k.find(phrase1) != -1 and k.find(phrase2) != -1:
        return 0.9

    return 0.5

  # shorter phrase will be received
  noun_phrases = [
        # case 1: j gives point to i
        'case1_i',
        'case1_j_giving',
        # case 2: i gives point to j
        'case2_i_giving',
        'case2_j',
        # case 3: j, k give point to i
        'case3_i',
        'case3_j_giving',
        'case3_k_giving',
        # case 4: i, k give point to j
        'case4_i_giving',
        'case4_j',
        'case4_k_giving',
        # case 5: j gives point to i, i gives collected point to k
        'case5_i_mid',
        'case5_j_giving',
        'case5_k',
        # case 6: i gives point to j, j gives collected point to k
        'case6_i_giving',
        'case6_j_mid',
        'case6_k',
        # case 7: i gives point to j, k tends to give collected point to k but does not, k finally gives to j
        'case7_i_giving',
        'case7_j_rec',
        'case7_k_delaying_giving',
        # case 8: i gives point to k, j receives point from k
        'case8_i_giving',
        'case8_j',
        'case8_k_mid',
      ]

  expected_distribution = {
        'case1_i': 2,
        'case2_j': 2,
        'case3_i': 3,
        'case4_j': 3,
        'case5_k': 3,
        'case5_k': 3,
        'case6_k': 3,
        'case7_j_rec': 3,
        'case8_j': 3,
      }

  _, actual_distribution = find_entity_by_reoccurrence(
        _noun_phrases=noun_phrases,
        _similar_threshold=0.75,
        compute_similarity_fn=mock_compute_similarity_using_spacy_algo,
      )

  assert actual_distribution == expected_distribution
