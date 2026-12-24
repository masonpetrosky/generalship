"""The reader of Wikipedia's battle tables (generalship/wikitext.py), on small made-up tables."""

import unittest

from generalship import wikitext as wt


def table(**fields):
    names = {'a': 'combatant1', 'b': 'combatant2', 'led_a': 'commander1', 'led_b': 'commander2', 'size_a': 'strength1', 'size_b': 'strength2'}
    return wt.read_box('{{Infobox military conflict\n' + '\n'.join(f'| {names.get(k, k)} = {v}' for k, v in fields.items()) + '\n}}')


class PlainText(unittest.TestCase):
    def test_only_the_battle_table_is_cut_out(self):
        text = 'Before {{note|x}} {{Infobox military conflict\n| result = {{nowrap|Swedish victory}}\n}} After {{other}}'
        self.assertEqual(wt.cut_box(text), '{{Infobox military conflict\n| result = {{nowrap|Swedish victory}}\n}}')
        self.assertIsNone(wt.cut_box('{{Infobox person\n| name = Somebody\n}}'))

    def test_marks_inside_links_and_templates_do_not_split_a_field(self):
        box = table(led_a='[[Hannibal|Hannibal Barca]]<br>{{small|[[Maharbal|the horseman]]}}', result='Victory<ref>a | b = c</ref>')
        self.assertEqual(box['commander1'], '[[Hannibal|Hannibal Barca]]<br>{{small|[[Maharbal|the horseman]]}}')
        self.assertEqual(wt.plain(box['result']), 'Victory')

    def test_every_leader_has_an_entry_with_link_flag_and_fate(self):
        found = wt.entries(table(led_a='{{flagicon|Sweden}} [[Gustavus Adolphus|Gustav]]{{KIA}}\n* [[Johan Banér]]')['commander1'])
        self.assertEqual([(e['links'], e['flags'], e['fates']) for e in found], [([('Gustavus Adolphus', 'Gustav')], ['Sweden'], ['killed']), ([('Johan Banér', 'Johan Banér')], [], [])])

    def test_the_title_of_a_folded_list_names_the_nation(self):
        folded = '{{flagicon|France}} {{Collapsible list|title=[[Kingdom of France]]|[[County of Dreux]]|[[Duchy of Burgundy]]}}'
        self.assertEqual(wt.unfolded(folded).split('{{Coll')[0].split('}}')[-1].strip(), '[[Kingdom of France]]')
        self.assertEqual([e['links'][0][0] for e in wt.entries(wt.unfolded(folded)) if e['links']][:2], ['Kingdom of France', 'County of Dreux'])
        for untouched in ('[[Kingdom of France]]', '{{plainlist|\n* [[Kingdom of France]]\n}}', '{{flagicon|France|title=x}}', ''):
            self.assertEqual(wt.unfolded(untouched), untouched)

    def test_a_flag_on_its_own_line_belongs_to_the_next_line(self):
        self.assertEqual([e['flags'] for e in wt.entries('{{flagicon|Austria}}<br>[[Archduke Charles]]')], [['Austria']])


class Dates(unittest.TestCase):
    def test_years(self):
        for text, year in (('2 August 216 BC', -216), ('August 479BC', -479), ('9 AD', 9), ('10 October 732', 732), ('{{start date|1815|6|18|df=y}}', 1815), ('25 September 1396', 1396), ('c. 1274 BC', -1274),
                           ('31 December 406', 406), ('18–19 June 1815', 1815), ('260 or 259 BC', -260), ('unknown', None)):
            self.assertEqual(wt.read_year(wt.plain(text)), year, text)
        self.assertEqual(wt.read_year('', 'Battle of Nola (214 BC)'), -214)

    def test_the_letters_bc_inside_a_word_do_not_count(self):
        self.assertEqual(wt.read_year('5 May 1862, ABC Island'), 1862)

    def test_days_put_the_battles_of_a_year_in_order(self):
        self.assertLess(wt.read_day('16 June 1815'), wt.read_day('June 18, 1815'))
        self.assertLess(wt.read_day('spring 1645'), wt.read_day('24 October 1645'))
        self.assertEqual(wt.read_day('1645'), 0)
        self.assertEqual(wt.read_day('1862 9 17'), 917)  # {{start date|1862|9|17}}
        self.assertLess(wt.read_day('1862 06 25 – 1862 07 01'), wt.read_day('September 17, 1862'))


class Wars(unittest.TestCase):
    def test_the_war_is_named_not_the_campaign_or_a_single_fight(self):
        for text, year, war in (('the [[Siege of Toulon (1793)|siege]] and the [[War of the First Coalition]]', 1793, 'War of the First Coalition'), ('[[Second Punic War]]', -216, 'Second Punic War'),
                                ('[[Operation Overlord]] in the [[Western Front (World War II)|Western Front]]', 1944, 'World War II'), ('[[Western Front (World War I)|Western Front]] of [[World War I]]', 1916, 'World War I'),
                                ('[[Naval battles of the American Revolutionary War]]', 1781, 'American Revolutionary War'), ('[[List of wars|wars]]', 1500, ''), ('', 1500, '')):
            self.assertEqual(wt.read_war(table(partof=text), year), war, text)


class Sizes(unittest.TestCase):
    def check(self, text, expected, year=1700, naval=False):
        self.assertEqual(wt.read_size(text, year, naval), expected, text)

    def test_plain_numbers_and_ranges(self):
        for text, men in (('30,000', 30000), ('30,000–40,000 men', 35000), ('37–40,000', 38500), ('~12,500', 12500), ('1.5 million', 1500000), ('8 thousand', 8000), ("'''Total: 25,000'''<br>20,000 infantry<br>5,000 cavalry", 25000)):
            self.check(text, (men, 'men', False))

    def test_horse_and_foot_are_added_up(self):
        self.check('40,000 infantry<br>10,000 cavalry', (50000, 'men', False))
        self.check('20,000 men<br>3,000 of them cavalry<br>40 guns', (20000, 'men', False))

    def test_several_nations_are_added_up(self):
        self.check('{{flagicon|UK}} 68,000<br>{{flagicon|Prussia}} 50,000', (118000, 'men', False))

    def test_guns_dates_and_years_are_not_men(self):
        self.check('60 guns', None)
        self.check('In 1757: 22,000 men and 60 guns', (22000, 'men', False), 1757)
        self.check('5 May: 9,000', (9000, 'men', False))

    def test_units_become_a_rough_guess(self):
        self.check('4 divisions', (48000, 'men', True), 1916)
        self.check('8 legions', (40000, 'men', True), -48)
        self.assertTrue(wt.read_size('12 battalions<br>8 squadrons', 1745)[2])

    def test_a_named_unit_is_not_a_number_of_units(self):
        self.check('800 men of the 36 Battalion', (800, 'men', False), 1916)

    def test_fleets_are_counted_in_ships(self):
        self.check('27 ships of the line<br>6 frigates', (27, 'ships', False), 1805, True)
        self.check('13 warships<br>133 transports', (13, 'ships', False), 1597, True)
        self.check('6 galleys, 4 galleons', (10, 'ships', False), 1590, True)

    def test_unknown_stays_unknown(self):
        self.check('Unknown', None)
        self.check('', None)


class Winners(unittest.TestCase):
    def winner(self, result, a, b, **more):
        return wt.read_winner(table(result=result, a=a, b=b, **more))

    def test_the_winner_is_matched_to_a_side(self):
        for result, a, b, side in (('Swedish victory', '[[Swedish Empire]]', '[[Tsardom of Russia]]', 1), ('Decisive Russian victory', '[[Swedish Empire]]', '[[Tsardom of Russia]]', 2),
                                   ('Decisive Carthaginian victory', '[[Ancient Carthage|Carthage]]', '[[Roman Republic]]', 1), ('Union victory', '{{flag|United States}}', '{{flag|Confederate States}}', 1),
                                   ('Confederate victory', '{{flag|United States}}', '{{flag|Confederate States}}', 2), ('Victory of the Teutonic Order', '[[Kingdom of Poland]]', '[[Teutonic Order]]', 2)):
            self.assertEqual(self.winner(result, a, b), side, result)

    def test_undecided(self):
        for result in ('Inconclusive', 'Indecisive', 'Stalemate', 'Draw'):
            self.assertEqual(self.winner(result, '[[Union (American Civil War)|United States]]', '[[Confederate States]]'), 0, result)

    def test_the_first_nation_of_a_side_counts_more_than_its_helpers(self):
        self.assertEqual(self.winner('English victory', '[[Kingdom of England]]', '[[Kingdom of Norway]]<br>[[Tostig Godwinson|English rebels]]'), 1)
        self.assertEqual(self.winner('French victory', '[[Kingdom of England]]<br>French rebels', '[[Kingdom of France]]'), 2)

    def test_a_side_named_after_its_enemy(self):
        self.assertEqual(self.winner('Anti-Gaddafi victory', '[[Libyan Jamahiriya|Gaddafi loyalists]]', '[[National Transitional Council|Anti-Gaddafi forces]]'), 2)
        self.assertEqual(self.winner('Anti-French victory', '[[Kingdom of France]]', '[[Kingdom of Naples]]'), 2)

    def test_two_parts_with_different_winners_are_undecided(self):
        sides = '[[Swedish Empire]]', '[[Tsardom of Russia]]'
        self.assertEqual(self.winner('First siege: Swedish victory<br>Second siege: Russian victory', *sides), 0)
        self.assertEqual(self.winner('First siege: Swedish victory<br>Second siege: Swedish victory', *sides), 1)
        self.assertEqual(self.winner('First day inconclusive<br>Russian victory', *sides), 2)

    def test_a_winner_that_fits_neither_side_stays_unclear(self):
        self.assertIsNone(self.winner('Swedish victory', '[[Kingdom of France]]', '[[Spanish Empire]]'))
        self.assertIsNone(self.winner('See aftermath', '[[Kingdom of France]]', '[[Spanish Empire]]'))


if __name__ == '__main__':
    unittest.main()
