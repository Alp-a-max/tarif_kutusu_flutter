import json,unittest
from migrate_android import convert,parse_xml
class MigrationTests(unittest.TestCase):
    def test_all_original_namespaces(self):
        data=convert({'achievements':parse_xml('<map><set name="favorites"><string>sebze</string></set><set name="badges"><string>first-favorite</string></set></map>'),'local_profile':parse_xml('<map><string name="display_name">Özgür</string><string name="signature">Tomato</string></map>'),'cooking_preferences':parse_xml('<map><boolean name="large_step_text" value="true"/></map>'),'cooking_progress':{'sebze':json.dumps({'step':2,'servings':6,'grams':{'Eggplant':800}})}})
        self.assertEqual(data['name'],'Özgür');self.assertTrue(data['largeText']);self.assertEqual(data['favorites'],['sebze']);self.assertEqual(data['seal'],'Tomato');self.assertEqual(data['sessions']['sebze']['grams'],{'Eggplant':800})
    def test_bounds_and_corrupt_sessions(self):
        data=convert({'cooking_progress':{'broken':'invalid','ok':json.dumps({'step':-1,'servings':100,'grams':{'Oil':-2,'Tomato':5010,'Onion':100}})}})
        self.assertNotIn('broken',data['sessions']);self.assertEqual(data['sessions']['ok'],{'step':0,'servings':24,'grams':{'Onion':100}});self.assertEqual(data['name'],'Aşçı')
    def test_xml_export_round_trip(self):
        import xml.etree.ElementTree as ET
        data=convert({'local_profile':{'display_name':'Aşçı & <Deniz>'}});root=ET.Element('map');ET.SubElement(root,'string',name='flutter.tarifkutusu.v1').text=json.dumps(data,ensure_ascii=False)
        self.assertEqual(json.loads(parse_xml(ET.tostring(root))['flutter.tarifkutusu.v1']),data)
if __name__=='__main__':unittest.main()
