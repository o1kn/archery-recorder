"""Replay of Paris 2024 men's individual recurve against the formulas in 03.

Source: Paris 2024 Results Book issued by Ianseo
(https://www.ianseo.net/TourData/2024/19201/BOOK.pdf): Qualification Round,
pages 19-20; Individual Matches Scorecards, matches 173 to 176, pages 34-35. The F-14 cases at
the end are constructed, because Paris 2024 ranked eliminated archers under
the older rule.
"""
from decimal import Decimal, ROUND_HALF_UP
import unittest

# rank, name, NOC, 70m-1, 70m-2, 10+X, X, score
QUALIFICATION = [
    (1, "KIM Woojin", "KOR", 343, 343, 43, 17, 686),
    (2, "KIM Je Deok", "KOR", 345, 337, 42, 13, 682),
    (3, "UNRUH Florian", "GER", 341, 340, 39, 15, 681),
    (4, "BOMMADEVARA Dhiraj", "IND", 335, 346, 39, 14, 681),
    (5, "LEE Wooseok", "KOR", 344, 337, 35, 19, 681),
    (6, "ADDIS Baptiste", "FRA", 338, 340, 36, 11, 678),
    (7, "ELLISON Brady", "USA", 336, 341, 34, 15, 677),
    (8, "GAZOZ Mete", "TUR", 336, 340, 37, 17, 676),
    (9, "CHIRAULT Thomas", "FRA", 340, 336, 34, 14, 676),
    (10, "TUMER Berkim", "TUR", 337, 339, 34, 7, 676),
    (11, "GRANDE Matias", "MEX", 336, 340, 33, 8, 676),
    (12, "WANG Yan", "CHN", 337, 338, 34, 12, 675),
    (13, "SADIKOV Amirkhon", "UZB", 339, 335, 32, 8, 674),
    (14, "RAI Tarundeep", "IND", 337, 337, 31, 9, 674),
    (15, "ARCILA ARANGO Santiago", "COL", 338, 335, 39, 8, 673),
    (16, "D'AMOUR Nicholas", "ISV", 339, 334, 36, 12, 673),
    (17, "D’ALMEIDA Marcus", "BRA", 336, 337, 28, 7, 673),
    (18, "OLARU Dan", "MDA", 338, 333, 36, 10, 671),
    (19, "VALLADONT Jean-Charles", "FRA", 333, 338, 32, 10, 671),
    (20, "NESPOLI Mauro", "ITA", 338, 332, 33, 11, 670),
    (21, "FRANCO Hugo", "CUB", 340, 329, 35, 14, 669),
    (22, "ZHANGBYRBAY Dauletkeldi", "KAZ", 326, 342, 34, 13, 668),
    (23, "WIJLER Steve", "NED", 333, 335, 32, 10, 668),
    (24, "TAI Yu-Hsuan", "TPE", 332, 333, 33, 11, 665),
    (25, "TANG Chih-Chun", "TPE", 335, 330, 29, 10, 665),
    (26, "KAO Wenchao", "CHN", 333, 332, 28, 7, 665),
    (27, "WISE Alex", "GBR", 335, 329, 29, 7, 664),
    (28, "DORJI Lam", "BHU", 327, 336, 33, 9, 663),
    (29, "ABDULLIN Ilfat", "KAZ", 329, 334, 31, 11, 663),
    (30, "NAKANISHI Junya", "JPN", 335, 328, 28, 10, 663),
    (31, "RAVNIKAR Ziga", "SLO", 332, 331, 28, 9, 663),
    (32, "LIN Zih-Siang", "TPE", 335, 327, 33, 13, 662),
    (33, "ACHA GONZÁLEZ Pablo", "ESP", 326, 336, 29, 17, 662),
    (34, "MUSOLESI Federico", "ITA", 336, 326, 29, 6, 662),
    (35, "FURUKAWA Takaharu", "JPN", 330, 329, 27, 7, 659),
    (36, "PETERS Eric", "CAN", 327, 332, 20, 7, 659),
    (37, "PAOLI Alessandro", "ITA", 335, 323, 31, 10, 658),
    (38, "LI Zhongyuan", "CHN", 330, 328, 30, 13, 658),
    (39, "JADHAV Pravin Ramesh", "IND", 328, 330, 25, 8, 658),
    (40, "PANGESTU Arif", "INA", 325, 331, 30, 7, 656),
    (41, "TEKONIEMI Antti", "FIN", 330, 326, 26, 10, 656),
    (42, "DROR Roy", "ISR", 325, 330, 29, 12, 655),
    (43, "ENRIQUEZ Jorge", "COL", 325, 330, 26, 13, 655),
    (44, "MARTINEZ WING Bruno", "MEX", 320, 333, 21, 5, 653),
    (45, "ISLAM Md Sagor", "BAN", 333, 319, 28, 10, 652),
    (46, "HALL Conor", "GBR", 320, 332, 24, 6, 652),
    (47, "LE Quoc Phong", "VIE", 318, 334, 23, 9, 652),
    (48, "USACH Mykhailo", "UKR", 318, 333, 22, 4, 651),
    (49, "SAITO Fumiya", "JPN", 318, 332, 28, 11, 650),
    (50, "KLEIN Pit", "LUX", 323, 327, 22, 5, 650),
    (51, "HALL Tom", "GBR", 326, 319, 19, 7, 645),
    (52, "JAJARABILLA Mario Damian", "ARG", 324, 319, 22, 12, 643),
    (53, "TICAS Oscar", "ESA", 323, 320, 21, 10, 643),
    (54, "BAATARKHUYAG Otgonbold", "MGL", 317, 326, 21, 4, 643),
    (55, "ROJAS Carlos", "MEX", 325, 318, 20, 6, 643),
    (56, "HERNANDEZ VERA Andrés", "COL", 316, 326, 16, 1, 642),
    (57, "GALLARDO FERRADA Andres Felipe", "CHI", 316, 325, 20, 5, 641),
    (58, "YILDIRMIS Abdullah", "TUR", 318, 322, 23, 9, 640),
    (59, "YEREMENKO Alexandr", "KAZ", 320, 320, 20, 2, 640),
    (60, "BOUKOUVALAS Peter", "AUS", 316, 322, 18, 8, 638),
    (61, "LI Adam", "CZE", 309, 318, 18, 6, 627),
    (62, "TOLBA Youssof", "EGY", 313, 311, 15, 5, 624),
    (63, "ROUX Wian", "RSA", 296, 305, 14, 5, 601),
    (64, "MADAYE Israel", "CHA", 295, 305, 15, 3, 600),
]

# match number: (side A, side B, A's sets, B's sets, shoot-off arrows,
#                closest side when the shoot-off arrows score the same, official set points)
MATCHES = {
    173: ('KIM Woojin', 'LEE Wooseok',
          ['10 9 9', '10 10 10', '9 X 10', 'X 9 X', '10 X 9'],
          ['10 10 9', '10 9 9', 'X 10 10', '10 9 X', 'X 8 9'], ('10', '9'), None, (6, 5)),
    174: ('UNRUH Florian', 'ELLISON Brady',
          ['9 9 9', 'X 9 9', 'X 9 10', '10 X 9', '9 10 8'],
          ['10 X 9', '10 9 9', 'X 10 X', '10 9 9', '10 10 9'], None, None, (3, 7)),
    175: ('LEE Wooseok', 'UNRUH Florian',
          ['10 9 X', '9 X 10', 'X 9 10'], ['9 X 8', '9 10 9', 'X 8 10'], None, None, (6, 0)),
    176: ('KIM Woojin', 'ELLISON Brady',
          ['9 8 10', 'X 8 10', '9 9 9', '9 10 X', 'X 10 10'],
          ['9 X 10', '9 8 7', 'X X 9', '9 8 X', 'X 10 10'], ('10', '10'), 'A', (6, 5)),
}


def arrow(value):
    return {'X': 10, 'M': 0}[value] if value in ('X', 'M') else int(value)


def end_total(end):
    return sum(arrow(v) for v in end.split())


def set_match(sets_a, sets_b, shoot_off=None, closest=None):
    """F-11, then F-13 for an individual at 5-5."""
    sp_a = sp_b = 0
    for a, b in zip(sets_a, sets_b, strict=True):
        if sp_a >= 6 or sp_b >= 6:
            raise AssertionError('a set was shot after the match was decided')
        ta, tb = end_total(a), end_total(b)
        sp_a += 2 if ta > tb else 1 if ta == tb else 0
        sp_b += 2 if tb > ta else 1 if ta == tb else 0
    if (sp_a, sp_b) == (5, 5):
        sa, sb = (arrow(v) for v in shoot_off)
        if sa != sb:
            return (6, 5) if sa > sb else (5, 6)
        if sa == 0 or closest not in ('A', 'B'):
            raise ValueError('tie not resolved; the sides shoot again')
        return (6, 5) if closest == 'A' else (5, 6)
    return sp_a, sp_b


def ranks(rows, key):
    """Rank by descending key; equal keys share a place."""
    return {row[1]: 1 + sum(key(other) > key(row) for other in rows) for row in rows}


def r3(value):
    return Decimal(value).quantize(Decimal('0.001'), rounding=ROUND_HALF_UP)


def final_places(entries, first=1):
    """F-14 within one losing stage. Each entry: (name, regulation arrows, shoot-off arrows or None)."""
    def key(entry):
        _, arrows, shoot_off = entry
        if not arrows:
            return (0, Decimal(-1), 0, Decimal(0))
        a = r3(Decimal(sum(arrows)) / len(arrows))
        if shoot_off is None:
            return (1, a, 0, Decimal(0))
        if not shoot_off:
            return (1, a, 1, Decimal(-1))
        return (1, a, 1, Decimal(sum(shoot_off)) / len(shoot_off))
    return {e[0]: first + sum(key(o) > key(e) for o in entries) for e in entries}


class QualificationReplay(unittest.TestCase):
    def test_totals_are_the_sum_of_the_two_distances(self):
        for rank, name, _, first, second, _, _, total in QUALIFICATION:
            self.assertEqual(first + second, total, name)

    def test_the_2024_tie_order_reproduces_the_official_ranking(self):
        official = {row[1]: row[0] for row in QUALIFICATION}
        self.assertEqual(ranks(QUALIFICATION, lambda r: (r[7], r[5], r[6])), official)

    def test_the_2026_tie_order_moves_24_archers(self):
        computed = ranks(QUALIFICATION, lambda r: (r[7], r[6], r[5]))
        moved = {name: (rank, computed[name]) for rank, name, *_ in QUALIFICATION if computed[name] != rank}
        self.assertEqual(len(moved), 24)
        self.assertEqual(moved['LEE Wooseok'], (5, 3))
        self.assertEqual(moved['UNRUH Florian'], (3, 4))
        self.assertEqual(moved['BOMMADEVARA Dhiraj'], (4, 5))
        self.assertEqual(moved['DORJI Lam'], (28, 30))


class MedalMatchReplay(unittest.TestCase):
    def test_set_points_match_the_scorecards(self):
        for number, (_, _, sets_a, sets_b, shoot_off, closest, official) in MATCHES.items():
            with self.subTest(match=number):
                self.assertEqual(set_match(sets_a, sets_b, shoot_off, closest), official)

    def test_the_gold_medal_shoot_off_is_decided_by_the_closest_arrow(self):
        _, _, sets_a, sets_b, shoot_off, _, _ = MATCHES[176]
        self.assertEqual(set_match(sets_a, sets_b, shoot_off, 'B'), (5, 6))

    def test_an_unresolved_shoot_off_names_no_winner(self):
        _, _, sets_a, sets_b, _, _, _ = MATCHES[176]
        for arrows, closest in ((('10', '10'), None), (('M', 'M'), 'A')):
            with self.assertRaises(ValueError):
                set_match(sets_a, sets_b, arrows, closest)

    def test_a_set_on_one_card_only_is_rejected(self):
        _, _, sets_a, sets_b, _, _, _ = MATCHES[175]
        with self.assertRaises(ValueError):
            set_match(sets_a + ['10 10 10'], sets_b)


class FinalRankingFixture(unittest.TestCase):
    """Constructed losers of a 1/8 elimination round (places 9-16) for Art. 12.6 (2026-08-15); not Paris data."""

    def test_average_then_shoot_off_then_shared_place(self):
        places = final_places([
            ('A', [10, 10, 9, 9, 10, 9, 10, 9, 9], None),          # 85/9 = 9.444
            ('B', [10, 9, 9, 10, 9, 10, 9, 10, 9], None),          # 85/9 = 9.444
            ('C', [10, 9, 9, 10, 9, 10, 9, 10, 9, 10, 9, 10, 10, 9, 7], [9]),  # 140/15 = 9.333
            ('D', [10, 10, 9, 9, 9, 10, 9, 10, 9, 9, 10, 9, 9, 10, 8], [8]),   # 140/15 = 9.333
            ('E', [9, 10, 9, 10, 9, 10, 9, 10, 9, 9, 10, 9, 9, 10, 8], None),  # 140/15 = 9.333
            ('F', [], None),
        ], first=9)
        self.assertEqual(places, {'A': 9, 'B': 9, 'C': 11, 'D': 12, 'E': 13, 'F': 14})

    def test_forfeited_shoot_off_follows_one_that_was_shot(self):
        places = final_places([('G', [9] * 15, []), ('H', [9] * 15, [7])])
        self.assertEqual(places, {'H': 1, 'G': 2})

    def test_average_is_rounded_half_up_to_three_places(self):
        self.assertEqual(r3(Decimal(9) + Decimal('0.0005')), Decimal('9.001'))
        self.assertEqual(r3(Decimal(56) / 6), Decimal('9.333'))


if __name__ == '__main__':
    unittest.main()
