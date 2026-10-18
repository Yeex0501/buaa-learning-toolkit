"""Resolve evidence-scoped teaching requirements; never infer them from a course name."""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
from pathlib import Path

SOURCE_POLICIES = {'lecture-led', 'dual-source', 'courseware-led'}
CHECKS = {
    'quantitative': ['对象、假设、符号、单位和方向', '完整题面及子问、匹配原图和数据', '逐步推导代入、答案、量纲与边界', '课堂解法、作业与补充解答的来源区分'],
    'algorithm': ['输入输出及维度', '初始化、逐轮更新与终止条件', '课堂实例的每轮计算', '参数意义和结果解释范围'],
    'mechanism': ['参与者、场所、顺序、方向及因果', '调控、条件与例外', '结构功能对应', '原料、酶、产物及能量（适用时）'],
    'lab-procedure': ['目标、材料数据、环境版本和准备', '操作步骤、命令参数及输入输出路径', '预期现象、成功检查和排错', '安全、结束、保存提交以及缺参边界'],
    'engineering-system': ['需求指标与模块组成', '信息/能量流、接口和反馈', '设计约束与取舍', '集成、测试及实际完成状态'],
    'research-case': ['问题、设计、数据样本与对照', '方法、指标、条件和结果', '证据边界及教师评价', '研究结果与临床应用的区分'],
    'argument': ['概念背景、论点和论据', '推理、案例、比较与限制', '事实、观点及立场归属'],
    'discussion-assignment': ['问题原文和发言主体', '讨论内容与教师点评', '交付物、时间方式、评分和修改要求']
}

def requirements(profile):
    return {'common': ['完整语音与相关课件分别核对覆盖', '短句、书面表达和完整前因后果', '重点、不考、了解、拓展分别有证据', '原始页面或PPT流优先，板书用教师流', '当前字节全文审查，不以格式检查代替'],
            'modules': {m: CHECKS[m] for m in profile.get('modules', [])}}

def _validate(p):
    if p.get('source_policy') not in SOURCE_POLICIES:
        raise ValueError('Unknown source_policy')
    if not isinstance(p.get('modules'), list) or any(m not in CHECKS for m in p['modules']):
        raise ValueError('Unknown teaching module')

def resolve_profile(document, context):
    default = copy.deepcopy(document.get('default') or {'source_policy':'dual-source','modules':[]})
    _validate(default)
    result = {**default, 'status':'needs_confirmation', 'matched_scope_id':None,
              'context':copy.deepcopy(context), 'reasons':[], 'classification_basis':'agent_review_required'}
    for field in ('course_name','academic_term'):
        if context.get(field) and document.get(field) and context[field] != document[field]:
            result['reasons'].append(f'{field}_mismatch')
    if result['reasons']:
        result['requirements']=requirements(result)
        return result
    candidates=[]
    for scope in document.get('scopes', []):
        _validate(scope)
        match=scope.get('match', {})
        ids=[str(x) for x in match.get('lesson_ids', [])]
        teachers=scope.get('teacher_names', [])
        teacher=context.get('teacher','')
        if teachers and teacher and teacher not in teachers:
            continue
        if ids:
            if str(context.get('lesson_id','')) not in ids: continue
            score=3
        else:
            # Future ranges require a known teacher or a matching chapter, plus dates.
            chapter_ok=bool(match.get('chapters') and context.get('chapter') in match['chapters'])
            teacher_ok=bool(teachers and teacher in teachers)
            date=context.get('date','')
            if not (chapter_ok or teacher_ok) or not date or not match.get('date_from') or not match.get('date_to'): continue
            if not match['date_from'] <= date <= match['date_to']: continue
            if match.get('chapters') and not chapter_ok: continue
            score=2
        if scope.get('status')!='confirmed_for_scope' or not scope.get('evidence'):
            continue
        candidates.append((score,scope))
    if candidates:
        score=max(x[0] for x in candidates)
        selected=[s for rank,s in candidates if rank==score]
        if len(selected)==1:
            s=copy.deepcopy(selected[0])
            result.update(s, status='confirmed_for_scope', matched_scope_id=s['id'], classification_basis='evidence_scoped_configuration')
        else:
            result['reasons'].append('ambiguous_scopes')
    else:
        result['reasons'].append('new_or_changed_teacher_chapter_or_lesson')
    result['requirements']=requirements(result)
    return result

def load_profile(course_dir, context):
    path=Path(course_dir)/'teaching-profile.json'
    document=json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else {}
    result=resolve_profile(document,context)
    result['configuration']={'path':str(path),'exists':path.exists(),'sha256':hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None}
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--course-dir',required=True)
    for flag in ['lesson-id','teacher','chapter','date','academic-term']:
        parser.add_argument('--'+flag,default='')
    args=parser.parse_args()
    context={k:v for k,v in vars(args).items() if k!='course_dir'}
    context['course_name']=Path(args.course_dir).name
    print(json.dumps(load_profile(args.course_dir,context),ensure_ascii=False,indent=2))

if __name__=='__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    main()
