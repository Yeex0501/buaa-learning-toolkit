import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from resolve_teaching_profile import resolve_profile

class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.doc={'course_name':'Example','academic_term':'T1','default':{'source_policy':'dual-source','modules':[]},'scopes':[{'id':'bone','match':{'lesson_ids':['123']},'teacher_names':['A'],'source_policy':'lecture-led','modules':['mechanism','quantitative'],'evidence':[{'note_path':'evidence.md'}],'status':'confirmed_for_scope'}]}
    def test_exact_lesson(self):
        r=resolve_profile(self.doc,{'lesson_id':'123','teacher':'A'})
        self.assertEqual(r['source_policy'],'lecture-led')
        self.assertEqual(set(r['requirements']['modules']),{'mechanism','quantitative'})
    def test_new_lesson_needs_reading(self):
        self.assertEqual(resolve_profile(self.doc,{'lesson_id':'124','teacher':'A'})['status'],'needs_confirmation')
    def test_teacher_change(self):
        self.assertEqual(resolve_profile(self.doc,{'lesson_id':'123','teacher':'B'})['status'],'needs_confirmation')
    def test_term_mismatch(self):
        self.assertEqual(resolve_profile(self.doc,{'lesson_id':'123','academic_term':'T2'})['status'],'needs_confirmation')
    def test_ambiguous(self):
        self.doc['scopes'].append(copy.deepcopy(self.doc['scopes'][0]))
        self.assertIn('ambiguous_scopes',resolve_profile(self.doc,{'lesson_id':'123'})['reasons'])
    def test_no_evidence(self):
        self.doc['scopes'][0]['evidence']=[]
        self.assertEqual(resolve_profile(self.doc,{'lesson_id':'123'})['status'],'needs_confirmation')
    def test_bounded_teacher_chapter(self):
        self.doc['scopes'][0]['match']={'date_from':'2026-01-01','date_to':'2026-01-31','chapters':['bone']}
        self.assertEqual(resolve_profile(self.doc,{'date':'2026-01-02','teacher':'A','chapter':'bone'})['status'],'confirmed_for_scope')
        self.assertEqual(resolve_profile(self.doc,{'date':'2026-01-02','teacher':'A','chapter':'lab'})['status'],'needs_confirmation')
        self.assertEqual(resolve_profile(self.doc,{'date':'2026-02-02','teacher':'A','chapter':'bone'})['status'],'needs_confirmation')
    def test_broad_date_not_enough(self):
        s=self.doc['scopes'][0]; s['match']={'date_from':'2026-01-01','date_to':'2026-01-31'}; s['teacher_names']=[]
        self.assertEqual(resolve_profile(self.doc,{'date':'2026-01-02'})['status'],'needs_confirmation')
    def test_unknown_module(self):
        self.doc['scopes'][0]['modules']=['made-up']
        with self.assertRaises(ValueError): resolve_profile(self.doc,{'lesson_id':'123'})
    def test_input_preserved(self):
        old=copy.deepcopy(self.doc)
        resolve_profile(self.doc,{'lesson_id':'123'})
        self.assertEqual(old,self.doc)
    def test_requirements_do_not_share_mutable_module_lists(self):
        first=resolve_profile(self.doc,{'lesson_id':'123','teacher':'A'})
        original=list(first['requirements']['modules']['quantitative'])
        first['requirements']['modules']['quantitative'].clear()
        second=resolve_profile(self.doc,{'lesson_id':'123','teacher':'A'})
        self.assertEqual(second['requirements']['modules']['quantitative'],original)
    def test_lab_and_quantitative_modules_compose_per_scope(self):
        self.doc['scopes'][0]['modules']=['lab-procedure','quantitative']
        result=resolve_profile(self.doc,{'lesson_id':'123','teacher':'A'})
        self.assertEqual(set(result['requirements']['modules']),{'lab-procedure','quantitative'})
        self.assertEqual(result['status'],'confirmed_for_scope')
        self.assertEqual(resolve_profile(self.doc,{'lesson_id':'123','teacher':'B'})['status'],'needs_confirmation')

if __name__=='__main__': unittest.main()
