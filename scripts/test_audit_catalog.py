import csv
import io
import unittest

from audit_catalog import audit, load_sources, normalize, read_csv, values


class CatalogAuditTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runtime, cls.csv, cls.catalog, cls.recipes = load_sources()

    def test_seed_files_and_seasons(self):
        result = audit(self.runtime, self.csv, self.catalog, self.recipes)
        self.assertTrue(all(result['seedsMatch'].values()))
        self.assertEqual(result['sqlDifferences'], [])
        self.assertEqual(result['differences'], [])
        self.assertEqual(result['missing'], [])

    def test_missing_id_is_not_a_price(self):
        lines = self.csv.splitlines()
        missing = lines[1].split(',')[1]
        text = '\n'.join([lines[0], *lines[2:], lines[1].replace(missing, 'EXTRA_ID', 1)])
        report = audit(self.runtime, text, self.catalog, self.recipes)
        by_id = {r['id']: r for r in report['missing']}
        self.assertFalse(by_id[missing]['csv'])
        self.assertFalse(by_id['EXTRA_ID']['ts'])
        self.assertFalse(by_id['EXTRA_ID']['sql'])
        self.assertFalse(any(r['id'] in (missing, 'EXTRA_ID') for r in report['differences']))

    def test_rejects_duplicate_ids_and_short_rows(self):
        for extra in (self.csv.splitlines()[1], 'Crop_Common,CROP_BAD'):
            with self.assertRaises(ValueError):
                read_csv(self.csv + '\n' + extra)

    def test_detects_stale_recipe(self):
        runtime = dict(self.runtime, recipeCsv=self.runtime['recipeCsv'].replace('CROP_01,3', 'CROP_01,4', 1))
        report = audit(runtime, self.csv, self.catalog, self.recipes)
        self.assertEqual(report['differences'][0]['field'], 'recipe.CROP_01')

    def test_energy_and_region(self):
        self.assertEqual(normalize('region', 'North_Recipe'), 'NORTH')
        self.assertEqual(normalize('region', 'All_Cross'), 'ALL')
        self.assertEqual(normalize('staminaDelta', '+18 Energy / +50 Độ No Thợ'), 18)
        self.assertEqual(normalize('staminaDelta', '-2 Energy (Khi chặt)'), -2)
        for raw in ('-25% Tốc độ', '-5 đến -15 Energy', '750 Gems + 1200 Energy'):
            self.assertIsNone(normalize('staminaDelta', raw))
        with self.assertRaises(ValueError):
            normalize('baseSellGold', '')

    def test_sql_literals(self):
        rows = values("('X', 'L''eau, (mới)', NULL), ('Y', 'NULL', -3)", ['id', 'label', 'x'], 'test')
        self.assertEqual(list(rows), [{'id': 'X', 'label': "L'eau, (mới)", 'x': None},
                                      {'id': 'Y', 'label': 'NULL', 'x': -3}])

    def test_detects_changes_in_each_seed_table(self):
        catalog = self.catalog.replace("'CROP_01', 'CROP'", "'CROP_01', 'OTHER'", 1)
        recipes = self.recipes.replace("'PROD_01', 'MAC_02'", "'PROD_01', 'MAC_01'", 1)
        recipes = recipes.replace("'PROD_01', 'CROP_01', 3", "'PROD_01', 'CROP_01', 4", 1)
        report = audit(self.runtime, self.csv, catalog, recipes)
        self.assertEqual([(r['id'], r['field'], r['sql']) for r in report['sqlDifferences']], [
            ('CROP_01', 'category', 'OTHER'), ('PROD_01', 'machine_id', 'MAC_01'),
            (('PROD_01', 'CROP_01'), 'qty', 4),
        ])

    def test_prices_text_and_seed_defaults_are_separate(self):
        # Synthetic deltas keep the test useful after PO-approved corrections.
        rows = read_csv(self.csv)
        rows['CROP_01'].update(Base_Sell_Gold='9099', Notes='Mô tả kiểm thử')
        rows['BM_HOME_01'].update(Max_Market_Gold_2x='650')
        rows['NEW_EXP_01'].update(Energy_Restore_Or_Cost='-5 đến -15 Energy')
        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=list(rows['CROP_01']))
        writer.writeheader()
        writer.writerows(rows.values())
        rows = audit(self.runtime, stream.getvalue(), self.catalog, self.recipes)['differences']
        lookup = {(r['id'], r['field']): r for r in rows}
        self.assertEqual(lookup['CROP_01', 'baseSellGold']['group'], 'direct')
        cap = lookup['BM_HOME_01', 'maxMarketGold']
        self.assertEqual((cap['group'], cap['csv'], cap['ts'], cap['sql']), ('cap', '650', None, 1300))
        self.assertNotIn(('BM_HOME_01', 'yieldCount'), lookup)
        self.assertEqual(lookup['NEW_EXP_01', 'staminaDelta']['group'], 'unparsed')
        self.assertEqual(lookup['CROP_01', 'description']['group'], 'text')


if __name__ == '__main__':
    unittest.main()
