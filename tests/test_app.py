from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from pilot.storage import Store,ORDERS
from pilot.content import GAMES
APP=Path(__file__).resolve().parents[1]/'app.py'

@pytest.mark.parametrize('order,language',[(ORDERS[0],'English'),(ORDERS[1],'简体中文')])
def test_complete_bilingual_sessions_and_reruns(tmp_path,monkeypatch,order,language):
    monkeypatch.setenv('PILOT_QUICK_REVIEW','false')
    db=tmp_path/'app.sqlite3';monkeypatch.setenv('PILOT_DB_PATH',str(db));monkeypatch.setenv('PILOT_MODE','preview');monkeypatch.setenv('PILOT_TEST_ORDER',','.join(order))
    a=AppTest.from_file(str(APP)).run()
    a.radio[0].set_value(language).run();a.button[0].click().run()
    assert not a.exception
    store=Store(db);pid=a.session_state['participant_id'];token=a.session_state['resume_token']
    a.run();assert a.session_state['participant_id']==pid
    assert (store.participant(pid)['first_game'],store.participant(pid)['second_game'])==order
    visited=[]
    for _ in range(20):
        assert not a.exception
        p=store.participant(pid);stage=store.stage(p);visited.append(stage)
        if stage=='complete':break
        kind,_,gid=stage.partition(':')
        if kind in ('trial','quiz'):
            qs=GAMES[gid]['trials' if kind=='trial' else 'quiz']
            # First try a missing required response, which must not advance.
            a.button[0].click().run();assert store.stage(store.participant(pid))==stage
            for q in qs: a.radio(key=q['code']).set_value(q['answer'])
        a.button[0].click().run()
    assert visited[-1]=='complete'
    assert store.participant(pid)['status']=='completed'
    assert len(store.rows('comprehension_responses',True))==10
    assert all(r['correct']==1 for r in store.rows('comprehension_responses',True))
    # A new Streamlit session resumes from the opaque capability after browser refresh.
    b=AppTest.from_file(str(APP));b.query_params['resume']=token;b.run()
    assert not b.exception and b.session_state['participant_id']==pid
    assert 'complete'==store.stage(store.participant(pid))

def test_missing_asset_has_readable_fallback(tmp_path,monkeypatch):
    monkeypatch.setenv('PILOT_DB_PATH',str(tmp_path/'missing.sqlite3'));monkeypatch.setenv('PILOT_TEST_ORDER',','.join(ORDERS[0]))
    is_file=Path.is_file
    monkeypatch.setattr(Path,'is_file',lambda path: False if path.name=='dragon_castle_product_v1.png' else is_file(path))
    a=AppTest.from_file(str(APP)).run();a.radio[0].set_value('English').run();a.button[0].click().run()
    assert not a.exception and any('Illustration unavailable' in x.value for x in a.info)

def test_admin_is_protected(tmp_path,monkeypatch):
    monkeypatch.setenv('PILOT_DB_PATH',str(tmp_path/'admin.sqlite3'));monkeypatch.setenv('PILOT_ADMIN_PASSWORD','test-only-password')
    a=AppTest.from_file(str(APP));a.query_params['researcher']='1';a.run()
    assert not a.exception and not a.metric
    a.text_input[0].set_value('wrong');a.button[0].click().run()
    assert a.error and not a.metric
    a.text_input[0].set_value('test-only-password');a.button[0].click().run()
    assert not a.exception and a.metric

@pytest.mark.parametrize('order,language',[(ORDERS[0],'English'),(ORDERS[1],'简体中文')])
def test_quick_review_all_questions_blank_reaches_debrief(tmp_path,monkeypatch,order,language):
    db=tmp_path/'review.sqlite3'
    monkeypatch.setenv('PILOT_DB_PATH',str(db));monkeypatch.setenv('PILOT_MODE','preview')
    monkeypatch.setenv('PILOT_TEST_ORDER',','.join(order))
    monkeypatch.delenv('PILOT_QUICK_REVIEW',raising=False)  # on by default in preview
    a=AppTest.from_file(str(APP)).run();a.radio[0].set_value(language).run();a.button[0].click().run()
    store=Store(db);pid=a.session_state['participant_id'];visited=[]
    for _ in range(15):
        assert not a.exception
        stage=store.stage(store.participant(pid));visited.append(stage)
        if stage=='complete':break
        if stage=='learn:azul':
            assert len(a.get('imgs')) >= 5
            assert any('1 ·' in h.value for h in a.subheader)
        a.button[0].click().run()
    assert visited[-1]=='complete' and 'filler' not in visited
    assert store.participant(pid)['status']=='completed'
    assert not store.rows('trial_responses',True) and not store.rows('comprehension_responses',True)
    assert len([e for e in store.rows('events',True) if e['event_type']=='quick_review_skipped'])==4
    assert all(r['quiz_accuracy'] is None for r in store.rows('game_sessions',True))

@pytest.mark.parametrize('language,lang,heading',[
    ('English','en','Meet your full player board'),
    ('简体中文','zh','先认识完整玩家板'),
])
def test_azul_full_board_and_definitions_follow_language(tmp_path,monkeypatch,language,lang,heading):
    import streamlit as st
    seen=[];original_image=st.image
    def capture_image(image,*args,**kwargs):
        seen.append(str(image))
        return original_image(image,*args,**kwargs)
    monkeypatch.setattr(st,'image',capture_image)
    monkeypatch.setenv('PILOT_DB_PATH',str(tmp_path/'board.sqlite3'))
    monkeypatch.setenv('PILOT_MODE','preview')
    monkeypatch.setenv('PILOT_TEST_ORDER','azul,dragon_castle')
    a=AppTest.from_file(str(APP)).run();a.radio[0].set_value(language).run()
    a.button[0].click().run();seen.clear();a.button[0].click().run()
    assert not a.exception
    assert any(h.value==heading for h in a.subheader)
    assert any(p.endswith(f'azul_board_overview_{lang}_v1.png') for p in seen)
    other='zh' if lang=='en' else 'en'
    assert not any(p.endswith(f'azul_board_overview_{other}_v1.png') for p in seen)
    expected=['A · Pattern lines','B · Wall','C · Floor line'] if lang=='en' else ['A · 图案行','B · 墙面','C · 地板行']
    for label in expected:assert any(h.value.startswith(label) for h in a.subheader)
    headings=[h.value for h in a.subheader]
    assert headings.index(heading)<next(i for i,h in enumerate(headings) if h.startswith('1 ·'))

def test_hot_update_reloads_cached_storage_before_callbacks(tmp_path,monkeypatch):
    import pilot.storage as storage
    from pilot.runtime import refresh_runtime
    refresh_runtime()
    exception_type=storage.StaleStep
    # Simulate the old imported module surviving while app.py has been updated.
    def legacy_advance(self,pid,expected,answers=None):
        raise AssertionError('Stale storage implementation was used')
    monkeypatch.setattr(storage.Store,'advance',legacy_advance)
    monkeypatch.setattr(storage,'_loaded_source_digest','previous-deployment')
    monkeypatch.setenv('PILOT_DB_PATH',str(tmp_path/'hot-update.sqlite3'))
    monkeypatch.setenv('PILOT_MODE','preview')
    monkeypatch.setenv('PILOT_QUICK_REVIEW','true')
    monkeypatch.setenv('PILOT_TEST_ORDER','azul,dragon_castle')
    a=AppTest.from_file(str(APP)).run();a.radio[0].set_value('English').run()
    a.button[0].click().run()
    for _ in range(4):  # product, lesson, blank trial and blank quiz callbacks
        a.button[0].click().run()
        assert not a.exception
    assert storage.StaleStep is exception_type
    store=storage.Store(tmp_path/'hot-update.sqlite3')
    assert store.stage(store.participant(a.session_state['participant_id']))=='handoff:azul'
    current_store_type=storage.Store
    refresh_runtime()
    assert storage.Store is current_store_type  # unchanged sources are not reloaded

@pytest.mark.parametrize('language,lang',[('English','en'),('简体中文','zh')])
def test_previous_page_preserves_progress_saved_answers_and_drafts(tmp_path,monkeypatch,language,lang):
    db=tmp_path/'previous.sqlite3'
    monkeypatch.setenv('PILOT_DB_PATH',str(db));monkeypatch.setenv('PILOT_MODE','preview')
    monkeypatch.setenv('PILOT_QUICK_REVIEW','true');monkeypatch.setenv('PILOT_TEST_ORDER','azul,dragon_castle')
    a=AppTest.from_file(str(APP)).run();a.radio[0].set_value(language).run();a.button[0].click().run()
    store=Store(db);pid=a.session_state['participant_id']
    assert a.button(key='previous_page').disabled
    a.button[0].click().run()  # learn
    timings=store.rows('page_timings',True)
    a.button(key='previous_page').click().run()  # product review
    assert not a.exception and store.stage(store.participant(pid))=='learn:azul'
    assert a.button(key='previous_page').disabled
    a.button[0].click().run()  # return forward to learn, without saving another transition
    assert store.rows('page_timings',True)==timings
    a.button[0].click().run()  # trial
    q=GAMES['azul']['trials'][0]
    a.radio(key=q['code']).set_value(q['answer'])
    a.button(key='previous_page').click().run()  # submit draft, review learn
    assert not a.exception and store.stage(store.participant(pid))=='trial:azul'
    assert not store.rows('trial_responses',True)
    a.button(key='return_current').click().run()
    assert a.radio(key=q['code']).value==q['answer']
    for q in GAMES['azul']['trials']:a.radio(key=q['code']).set_value(q['answer'])
    a.button[0].click().run()  # quiz
    saved=store.rows('trial_responses',True);timings=store.rows('page_timings',True)
    a.button(key='previous_page').click().run()  # trial review
    assert not a.exception and all(r.disabled for r in a.radio)
    for q in GAMES['azul']['trials']:assert a.radio(key='review:'+q['code']).value==q['answer']
    a.button[0].click().run()  # current quiz
    assert store.rows('trial_responses',True)==saved and store.rows('page_timings',True)==timings
    a.button[0].click().run()  # blank quiz -> handoff
    a.button[0].click().run()  # handoff -> second product
    handoffs=store.rows('survey_handoffs',True)
    a.button(key='previous_page').click().run()  # completed handoff review
    assert not a.exception and store.rows('survey_handoffs',True)==handoffs
    a.button[0].click().run()  # return to current second product
    assert not a.exception and store.rows('survey_handoffs',True)==handoffs
    for _ in range(10):
        if store.stage(store.participant(pid))=='complete':break
        a.button[0].click().run();assert not a.exception
    assert store.participant(pid)['status']=='completed'
    completed=store.participant(pid);timings=store.rows('page_timings',True)
    a.button(key='previous_page').click().run()  # finish review
    a.button[0].click().run()  # debrief again, no resubmission
    assert not a.exception and store.participant(pid)==completed
    assert store.rows('page_timings',True)==timings

@pytest.mark.parametrize('language,lang,heading',[
    ('English','en','Meet the castle and your realm'),
    ('简体中文','zh','先认识公共城堡与个人领地'),
])
def test_dragon_illustrated_lesson_and_label_language(tmp_path,monkeypatch,language,lang,heading):
    import streamlit as st
    seen=[];original_image=st.image
    def capture_image(image,*args,**kwargs):
        seen.append(Path(str(image)).name)
        return original_image(image,*args,**kwargs)
    monkeypatch.setattr(st,'image',capture_image)
    monkeypatch.setenv('PILOT_DB_PATH',str(tmp_path/'dragon-lesson.sqlite3'))
    monkeypatch.setenv('PILOT_MODE','preview');monkeypatch.setenv('PILOT_TEST_ORDER','dragon_castle,azul')
    a=AppTest.from_file(str(APP)).run();a.radio[0].set_value(language).run();a.button[0].click().run()
    seen.clear();a.button[0].click().run()
    assert not a.exception
    headings=[h.value for h in a.subheader]
    assert heading in headings
    assert all(any(h.startswith(str(i)+' ·') for h in headings) for i in range(1,7))
    assert headings.index(heading)<next(i for i,h in enumerate(headings) if h.startswith('1 ·'))
    assert f'dragon_board_overview_{lang}_v1.png' in seen
    other='zh' if lang=='en' else 'en';assert f'dragon_board_overview_{other}_v1.png' not in seen
    expected={'dragon_available_step_v1.png','dragon_castle_trial_v1.png','dragon_actions_step_v1.png',
              'dragon_placement_step_v1.png','dragon_consolidate_step_v1.png','dragon_shrines_step_v1.png'}
    assert expected.issubset(seen)
    assert 'dragon_castle_scoring_v1.png' not in seen  # superseded standalone example is not duplicated
    assert any(('| 6 | 5 |' in m.value and '| 8 | 8 |' in m.value) for m in a.markdown)
    assert not a.button(key='previous_page').disabled
