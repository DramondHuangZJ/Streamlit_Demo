"""Exercise the actual deployed Streamlit session protocol, without browser automation."""
import argparse,hashlib,json,time,requests,websocket
from datetime import datetime,timezone
from streamlit.elements.lib.image_utils import _ensure_image_size_and_format,_validate_image_format_string
from streamlit.elements.lib.layout_utils import LayoutConfig
from pathlib import Path
from urllib.parse import urljoin
from streamlit.proto.BackMsg_pb2 import BackMsg
from streamlit.proto.ForwardMsg_pb2 import ForwardMsg

ROOT=Path(__file__).resolve().parents[1]
BASE='https://phd-board-game-pilot.streamlit.app/'
class Client:
 def __init__(self):
  self.http=requests.Session();r=self.http.get(BASE,timeout=30);r.raise_for_status()
  cookie=self.http.prepare_request(requests.Request('GET',BASE)).headers.get('Cookie','')
  self.ws=websocket.create_connection(BASE.replace('https:','wss:')+'~/+/_stcore/stream',cookie=cookie,origin=BASE.rstrip('/'),subprotocols=['streamlit'],timeout=35)
  self.query='';self.script='';self.elements=[]
 def run(self,widgets=()):
  b=BackMsg();b.rerun_script.query_string=self.query;b.rerun_script.page_script_hash=self.script
  for ident,typ,val in widgets:
   w=b.rerun_script.widget_states.widgets.add();w.id=ident;setattr(w,typ,val)
  self.ws.send_binary(b.SerializeToString());elements=[]
  deadline=time.monotonic()+60
  for _ in range(800):
   if time.monotonic()>deadline:raise RuntimeError('Live script exceeded the 60-second verification deadline')
   raw=self.ws.recv()
   if not raw:raise RuntimeError('Server closed the live session')
   f=ForwardMsg();f.ParseFromString(raw);kind=f.WhichOneof('type')
   if kind=='new_session':self.script=f.new_session.page_script_hash
   elif kind=='page_info_changed':self.query=f.page_info_changed.query_string
   elif kind=='delta' and f.delta.HasField('new_element'):
    e=f.delta.new_element
    if e.HasField('exception'):raise RuntimeError('Live application exception: '+str(e.exception))
    elements.append(e)
   elif kind=='script_finished':
    if f.script_finished==ForwardMsg.FINISHED_WITH_COMPILE_ERROR:raise RuntimeError('Live compile error')
    if f.script_finished==ForwardMsg.FINISHED_EARLY_FOR_RERUN:
     elements=[];continue
    self.elements=elements;return elements
  raise RuntimeError('Session did not finish rendering')
 def button(self):
  return [e.button for e in self.elements if e.HasField('button') and e.button.type=='primary'][-1]
 def click(self):
  b=self.button();self.run([(b.id,'trigger_value',True)])
 def click_label(self,label):
  b=next(e.button for e in self.elements if e.HasField('button') and e.button.label==label)
  assert not b.disabled
  self.run([(b.id,'trigger_value',True)])
 def page(self):
  return next((e.progress.text for e in self.elements if e.HasField('progress')),'')
 def text(self):
  return '\n'.join(e.heading.body if e.HasField('heading') else e.markdown.body if e.HasField('markdown') else e.alert.body if e.HasField('alert') else '' for e in self.elements)
 def close(self):self.ws.close()

def verify():
 results=[]
 for lang in ['en','zh']:
  c=Client();c.run()
  assert ('test sessions only' in c.text() or '仅供测试' in c.text()), 'Refusing to exercise a collection app'
  radio=next(e.radio for e in c.elements if e.HasField('radio'))
  c.run([(radio.id,'string_value','English' if lang=='en' else '简体中文'),(c.button().id,'trigger_value',True)])
  visited=[];board_verified=False;dragon_verified=False;previous_checks=0
  for i in range(15):
   headings=[e.heading.body for e in c.elements if e.HasField('heading')]
   text=c.text();visited.append(headings)
   if ('Meet your full player board' if lang=='en' else '先认识完整玩家板') in text:
    expected=(ROOT/'assets'/f'azul_board_overview_{lang}_v1.png').read_bytes();expected_hash=hashlib.sha256(_ensure_image_size_and_format(expected,LayoutConfig(width='stretch'),_validate_image_format_string(expected,'auto'))).hexdigest()
    media=[]
    for e in c.elements:
     if e.HasField('imgs'):
      for im in e.imgs.imgs:
       url=urljoin(BASE+'~/+/',im.url.lstrip('/'))
       r=c.http.get(url,timeout=25);r.raise_for_status()
       assert r.headers.get('content-type','').startswith('image/'), 'Hosted image route did not return an image'
       media.append(hashlib.sha256(r.content).hexdigest())
    assert expected_hash in media, 'Wrong or missing language-specific full board'
    board_verified=True
   if ('Meet the castle and your realm' if lang=='en' else '先认识公共城堡与个人领地') in text:
    names=[f'dragon_board_overview_{lang}_v1.png','dragon_available_step_v1.png',
           'dragon_castle_trial_v1.png','dragon_actions_step_v1.png','dragon_placement_step_v1.png',
           'dragon_consolidate_step_v1.png','dragon_shrines_step_v1.png']
    expected_hashes=set()
    for name in names:
     data=(ROOT/'assets'/name).read_bytes()
     expected_hashes.add(hashlib.sha256(_ensure_image_size_and_format(data,LayoutConfig(width='stretch'),_validate_image_format_string(data,'auto'))).hexdigest())
    hosted_hashes=set()
    for e in c.elements:
     if e.HasField('imgs'):
      for im in e.imgs.imgs:
       r=c.http.get(urljoin(BASE+'~/+/',im.url.lstrip('/')),timeout=25);r.raise_for_status()
       assert r.headers.get('content-type','').startswith('image/'), 'Dragon media failed to load'
       hosted_hashes.add(hashlib.sha256(r.content).hexdigest())
    assert expected_hashes.issubset(hosted_hashes), 'Missing or outdated Dragon lesson illustrations'
    assert all(any(h.startswith(str(n)+' ·') for h in headings) for n in range(1,7))
    dragon_verified=True
   if ('Your website session is complete.' if lang=='en' else '您的网站体验已完成。') in text:
    assert board_verified and dragon_verified, 'Both updated illustrated lessons must be exercised'
    # Reconnect using the opaque capability without exposing it in logs/results.
    token_query=c.query;c.close();c=Client();c.query=token_query;c.run()
    assert ('Your website session is complete.' if lang=='en' else '您的网站体验已完成。') in c.text()
    c.click_label('Previous page' if lang=='en' else '上一页')
    c.click()
    assert ('Your website session is complete.' if lang=='en' else '您的网站体验已完成。') in c.text()
    previous_checks+=1
    assert previous_checks>=11, 'Deployment did not expose Previous on every participant page'
    results.append({'language':lang,'stages_visited':len(visited),'all_questions_blank':True,'completed':True,'resume_verified':True,'board_language_and_image_bytes_verified':True,'dragon_lesson_and_seven_images_verified':True,'previous_page_round_trips':previous_checks,'headings':visited})
    print(lang,'LIVE PASS: complete flow, previous-page navigation, blank answers, board media, resume',flush=True)
    break
   previous_label='Previous page' if lang=='en' else '上一页'
   previous=next((e.button for e in c.elements if e.HasField('button') and e.button.label==previous_label),None)
   if c.page():assert previous is not None, 'Previous button is missing from the deployed page'
   if previous is not None and not previous.disabled:
    current_page=c.page();current_action=c.button().label
    c.click_label(previous_label)
    assert c.page()!=current_page, 'Previous button did not change the viewed page'
    assert ('reviewing an earlier page' if lang=='en' else '正在回看先前页面') in c.text()
    if previous_checks%2:c.click_label('Return to current step' if lang=='en' else '返回当前步骤')
    else:c.click()
    assert c.page()==current_page and c.button().label==current_action, 'Return changed the active step'
    previous_checks+=1
   c.click()
  else:raise RuntimeError('Did not reach live debrief')
  c.close()
 return {'method':'deployed Streamlit WebSocket API and HTTP image fetch','app_url':BASE,
         'verified_at':datetime.now(timezone.utc).isoformat(),'sessions':results}

if __name__=='__main__':
 parser=argparse.ArgumentParser(description='Verify the deployed preview using real Streamlit sessions. Creates disposable test records, not real questionnaire responses.')
 parser.add_argument('--output',type=Path,help='Optional JSON evidence file; contains no cookies, participant IDs or resume tokens.')
 args=parser.parse_args()
 result=verify()
 if args.output:args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print('Both live language sessions passed.')
