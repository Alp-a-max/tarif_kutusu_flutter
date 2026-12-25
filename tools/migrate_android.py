#!/usr/bin/env python3
"""Read original debug app preferences; export or copy to the separate Flutter debug app.
Original app data is never written. Default: export only. --apply backs up target first.
"""
import argparse,json,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
ORIGINAL='com.example.tarifkutusu'
TARGET='com.example.tarif_kutusu_flutter'

def parse_xml(data):
    result={}
    for node in ET.fromstring(data):
        name=node.attrib.get('name')
        if node.tag=='set': result[name]=[n.text or '' for n in node]
        elif node.tag=='boolean': result[name]=node.attrib.get('value')=='true'
        else: result[name]=node.text or node.attrib.get('value','')
    return result

def convert(files):
    a=files.get('achievements',{});p=files.get('cooking_preferences',{});u=files.get('local_profile',{})
    sessions={}
    for rid,raw in files.get('cooking_progress',{}).items():
        try:
            j=json.loads(raw)
            sessions[rid]={'step':max(0,int(j.get('step',0))),'servings':max(1,min(24,int(j.get('servings',1)))),'grams':{k:int(v) for k,v in j.get('grams',{}).items() if 0<=int(v)<=5000}}
        except (ValueError,TypeError,AttributeError): continue
    return {'favorites':a.get('favorites',[]),'tried':a.get('tried',[]),'tasks':a.get('tasks',[]),'badges':a.get('badges',[]),'sessions':sessions,'edits':{},'pantry':[],'name':u.get('display_name','').strip() or 'Aşçı','seal':u.get('signature','Apron'),'vegetarian':p.get('vegetarian_only',False),'quick':p.get('quick_only',False),'largeText':p.get('large_step_text',False)}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--adb',default='adb');parser.add_argument('--serial');parser.add_argument('--output',type=Path,default=Path('legacy-export.json'));parser.add_argument('--apply',action='store_true')
    args=parser.parse_args();adb=[args.adb]+(['-s',args.serial] if args.serial else [])
    def run(*commands,input=None,check=True):return subprocess.run(adb+list(commands),input=input,capture_output=True,check=check).stdout
    files={}
    for name in ['achievements','cooking_preferences','cooking_progress','local_profile']:
        try: files[name]=parse_xml(run('shell','run-as',ORIGINAL,'cat',f'shared_prefs/{name}.xml'))
        except subprocess.CalledProcessError as exc:
            # Missing files mean the corresponding feature has never been saved.
            if b'No such file' not in exc.stderr: raise
    data=convert(files);args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2));args.output.chmod(0o600)
    print(f'Export saved: {args.output}. Original data unchanged.')
    if not args.apply:return
    run('shell','am','force-stop',TARGET)
    target='shared_prefs/FlutterSharedPreferences.xml'
    previous=run('shell','run-as',TARGET,'cat',target,check=False)
    if previous:
        backup=args.output.with_suffix('.target-backup.xml');backup.write_bytes(previous);backup.chmod(0o600)
        root=ET.fromstring(previous)
    else:root=ET.Element('map')
    for node in list(root):
        if node.attrib.get('name')=='flutter.tarifkutusu.v1':root.remove(node)
    ET.SubElement(root,'string',{'name':'flutter.tarifkutusu.v1'}).text=json.dumps(data,ensure_ascii=False)
    run('shell','run-as',TARGET,'mkdir','-p','shared_prefs')
    run('shell',f'run-as {TARGET} sh -c \'cat > {target}\'',input=ET.tostring(root,encoding='utf-8',xml_declaration=True))
    print('Copied to Flutter debug app; reopen it to load migrated records.')
if __name__=='__main__':main()
